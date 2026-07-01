"""
Application Layer: DNS and HTTP — recursive DNS resolver, HTTP request/response
builder, tiny server, and HTTP cache.

Lesson docs: phases/04-computer-networks/08-application-layer-dns-http/docs/en.md
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# DNS simulation
# ---------------------------------------------------------------------------


@dataclass
class DNSRecord:
    """One DNS resource record."""

    name: str
    rtype: str
    rdata: str
    ttl: int = 3600


@dataclass
class DNSMessage:
    """A simplified DNS query/response message."""

    question_name: str
    question_type: str
    answers: list[DNSRecord] = field(default_factory=list)
    authorities: list[DNSRecord] = field(default_factory=list)
    additional: list[DNSRecord] = field(default_factory=list)
    rcode: str = "NOERROR"


class DNSResolverError(Exception):
    """Raised when a simulated DNS lookup fails."""


class NameServer:
    """An authoritative or delegating name server for one zone."""

    def __init__(self, zone: str, label: str) -> None:
        self.zone = zone.lower()
        self.label = label
        self.records: dict[tuple[str, str], list[DNSRecord]] = {}

    def add(self, record: DNSRecord) -> None:
        """Add a record to this server's database."""
        key = (record.name.lower(), record.rtype.upper())
        self.records.setdefault(key, []).append(record)

    def add_glue(self, ns_name: str, ip: str) -> None:
        """Add a glue A record for a child-zone name server."""
        self.add(DNSRecord(name=ns_name.lower(), rtype="A", rdata=ip))

    def _is_authoritative(self, qname: str) -> bool:
        qname = qname.lower()
        return self.zone == "." or qname == self.zone or qname.endswith("." + self.zone)

    def resolve(self, qname: str, qtype: str = "A") -> DNSMessage:
        """Answer a query or return a referral to a child zone."""
        qname = qname.lower()
        qtype = qtype.upper()

        if not self._is_authoritative(qname):
            return DNSMessage(qname, qtype, rcode="REFUSED")

        # Exact match.
        if (qname, qtype) in self.records:
            return DNSMessage(
                qname,
                qtype,
                answers=list(self.records[(qname, qtype)]),
            )

        # CNAME hint when an A record is requested.
        if qtype == "A" and (qname, "CNAME") in self.records:
            return DNSMessage(
                qname,
                qtype,
                answers=list(self.records[(qname, "CNAME")]),
            )

        # Longest-match referral to a child zone.
        referrals: list[DNSRecord] = []
        for (rname, rtype), recs in self.records.items():
            if rtype != "NS":
                continue
            if rname == self.zone:
                continue
            if qname == rname or qname.endswith("." + rname):
                referrals.extend(recs)

        if referrals:
            # Collect glue A records for the referred name servers.
            glue: list[DNSRecord] = []
            for ns in referrals:
                key = (ns.rdata.lower(), "A")
                if key in self.records:
                    glue.extend(self.records[key])
            return DNSMessage(
                qname,
                qtype,
                authorities=referrals,
                additional=glue,
            )

        return DNSMessage(qname, qtype, rcode="NXDOMAIN")


class RecursiveResolver:
    """A stub resolver that walks the DNS hierarchy from the root."""

    _MAX_HOPS = 10

    def __init__(self, root: NameServer) -> None:
        self.root = root
        self.servers: dict[str, NameServer] = {}
        self.cache: dict[tuple[str, str], tuple[list[DNSRecord], float]] = {}
        self.trace_log: list[str] = []

    def register_server(self, ip: str, server: NameServer) -> None:
        self.servers[ip] = server

    def _cache_put(self, qname: str, qtype: str, records: list[DNSRecord]) -> None:
        if not records:
            return
        ttl = min((r.ttl for r in records), default=3600)
        self.cache[(qname.lower(), qtype.upper())] = (records, time.time() + ttl)

    def _cache_get(self, qname: str, qtype: str) -> list[DNSRecord] | None:
        key = (qname.lower(), qtype.upper())
        entry = self.cache.get(key)
        if entry is None:
            return None
        records, expires = entry
        if time.time() > expires:
            del self.cache[key]
            return None
        return records

    def _pick_next_server(self, msg: DNSMessage) -> NameServer:
        if not msg.authorities:
            raise DNSResolverError("no referral")
        ns_name = msg.authorities[0].rdata
        ns_ip: str | None = None
        for glue in msg.additional:
            if glue.name == ns_name.lower() and glue.rtype == "A":
                ns_ip = glue.rdata
                break
        if ns_ip is None:
            # Resolve the name server's address through the hierarchy.
            resolved = self.resolve(ns_name, "A")
            ns_ip = resolved[0].rdata
        try:
            return self.servers[ns_ip]
        except KeyError as exc:
            raise DNSResolverError(f"unknown server {ns_ip}") from exc

    def resolve(self, qname: str, qtype: str = "A") -> list[DNSRecord]:
        """Recursively resolve a name, following referrals and CNAMEs."""
        qname = qname.lower()
        qtype = qtype.upper()

        cached = self._cache_get(qname, qtype)
        if cached is not None:
            self.trace_log.append(f"CACHE HIT for {qname} {qtype}")
            return cached

        server = self.root
        for hop in range(self._MAX_HOPS):
            self.trace_log.append(f"query {server.label}: {qname} {qtype}")
            msg = server.resolve(qname, qtype)

            if msg.rcode == "NXDOMAIN":
                raise DNSResolverError(f"NXDOMAIN: {qname}")
            if msg.rcode == "REFUSED":
                raise DNSResolverError(f"REFUSED by {server.label}")

            if msg.answers:
                # Chase a CNAME chain when the caller asked for an A record.
                if qtype == "A" and msg.answers[0].rtype == "CNAME":
                    canonical = msg.answers[0].rdata
                    self.trace_log.append(f"CNAME {qname} -> {canonical}")
                    rest = self.resolve(canonical, "A")
                    combined = msg.answers + rest
                    self._cache_put(qname, qtype, combined)
                    return combined

                self._cache_put(qname, qtype, msg.answers)
                return msg.answers

            if msg.authorities:
                server = self._pick_next_server(msg)
                continue

            raise DNSResolverError(f"no answer and no referral for {qname}")

        raise DNSResolverError("too many referral hops")


# ---------------------------------------------------------------------------
# HTTP simulation
# ---------------------------------------------------------------------------


class HTTPRequest:
    """A parsed HTTP/1.1 request."""

    def __init__(
        self,
        method: str,
        path: str,
        version: str = "HTTP/1.1",
        headers: dict[str, str] | None = None,
        body: bytes = b"",
    ) -> None:
        self.method = method.upper()
        self.path = path
        self.version = version
        self.headers: dict[str, str] = {k.lower(): v for k, v in (headers or {}).items()}
        self.body = body

    @classmethod
    def parse(cls, raw: bytes | str) -> HTTPRequest:
        """Parse a raw HTTP/1.1 request."""
        if isinstance(raw, bytes):
            text = raw.decode("ascii", errors="replace")
        else:
            text = raw

        text = text.replace("\r\n", "\n")
        parts = text.split("\n\n", 1)
        head = parts[0]
        body = parts[1].encode("utf-8") if len(parts) == 2 else b""

        lines = head.split("\n")
        request_line = lines[0].split()
        if len(request_line) != 3:
            raise ValueError("malformed request line")

        method, path, version = request_line
        headers: dict[str, str] = {}
        for line in lines[1:]:
            if ":" not in line:
                continue
            key, _, value = line.partition(":")
            headers[key.strip().lower()] = value.strip()

        return cls(method, path, version, headers, body)


@dataclass
class HTTPResponse:
    """A built HTTP/1.1 response."""

    status: int
    reason: str
    headers: dict[str, str] = field(default_factory=dict)
    body: bytes = b""

    def set_header(self, name: str, value: str) -> None:
        self.headers[name] = value

    def set_body(self, data: bytes | str, content_type: str = "text/html") -> None:
        if isinstance(data, str):
            self.body = data.encode("utf-8")
        else:
            self.body = data
        self.set_header("Content-Type", content_type)
        self.set_header("Content-Length", str(len(self.body)))

    def to_bytes(self) -> bytes:
        lines = [f"{self.version} {self.status} {self.reason}"]
        for name, value in self.headers.items():
            lines.append(f"{name}: {value}")
        lines.append("")
        return "\r\n".join(lines).encode("ascii") + self.body

    @classmethod
    def ok(cls, body: bytes | str = b"", content_type: str = "text/html") -> HTTPResponse:
        r = cls(200, "OK")
        r.set_body(body, content_type)
        return r

    @classmethod
    def created(cls, body: bytes | str = b"", content_type: str = "application/json") -> HTTPResponse:
        r = cls(201, "Created")
        r.set_body(body, content_type)
        return r

    @classmethod
    def no_content(cls) -> HTTPResponse:
        return cls(204, "No Content")

    @classmethod
    def moved_permanently(cls, location: str) -> HTTPResponse:
        r = cls(301, "Moved Permanently")
        r.set_header("Location", location)
        return r

    @classmethod
    def not_modified(cls) -> HTTPResponse:
        r = cls(304, "Not Modified")
        r.set_header("Content-Length", "0")
        return r

    @classmethod
    def bad_request(cls, message: str = "Bad Request") -> HTTPResponse:
        r = cls(400, "Bad Request")
        r.set_body(message, "text/plain")
        return r

    @classmethod
    def not_found(cls) -> HTTPResponse:
        r = cls(404, "Not Found")
        r.set_body("Not Found", "text/plain")
        return r

    @classmethod
    def method_not_allowed(cls, allow: str) -> HTTPResponse:
        r = cls(405, "Method Not Allowed")
        r.set_header("Allow", allow)
        r.set_body("Method Not Allowed", "text/plain")
        return r

    @classmethod
    def server_error(cls, message: str = "Internal Server Error") -> HTTPResponse:
        r = cls(500, "Internal Server Error")
        r.set_body(message, "text/plain")
        return r


def _etag(data: bytes) -> str:
    return f'"{hashlib.md5(data).hexdigest()[:16]}"'


class HTTPServer:
    """A minimal in-memory HTTP server for teaching request/response semantics."""

    def __init__(self) -> None:
        self.routes: list[tuple[str, str, Any]] = []
        self.items: list[dict[str, Any]] = []
        self.index_body = b"<h1>Welcome to example.com</h1>"
        self._register_default_routes()

    def register(self, method: str, path: str, handler: Any) -> None:
        self.routes.append((method.upper(), path, handler))

    def _allowed_methods(self, path: str) -> list[str]:
        return sorted({m for m, p, _ in self.routes if p == path})

    def dispatch(self, request: HTTPRequest) -> HTTPResponse:
        handlers = [(m, h) for m, p, h in self.routes if p == request.path]
        if not handlers:
            return HTTPResponse.not_found()

        for method, handler in handlers:
            if method == request.method:
                try:
                    return handler(request, self)
                except Exception as exc:
                    return HTTPResponse.server_error(str(exc))

        return HTTPResponse.method_not_allowed(", ".join(self._allowed_methods(request.path)))

    def _register_default_routes(self) -> None:
        self.register("GET", "/index.html", self._get_index)
        self.register("HEAD", "/index.html", self._get_index)
        self.register("GET", "/items", self._get_items)
        self.register("POST", "/items", self._create_item)
        self.register("PUT", "/items/0", self._update_item)
        self.register("DELETE", "/items/0", self._delete_item)

    def _get_index(self, request: HTTPRequest, _server: HTTPServer) -> HTTPResponse:
        etag = _etag(self.index_body)
        if request.headers.get("if-none-match") == etag:
            return HTTPResponse.not_modified()
        response = HTTPResponse.ok(self.index_body, "text/html")
        response.set_header("ETag", etag)
        response.set_header("Cache-Control", "max-age=60")
        response.set_header("Last-Modified", "Mon, 01 Jan 2024 00:00:00 GMT")
        return response

    def _get_items(self, _request: HTTPRequest, _server: HTTPServer) -> HTTPResponse:
        return HTTPResponse.ok(json.dumps(self.items).encode(), "application/json")

    def _create_item(self, request: HTTPRequest, _server: HTTPServer) -> HTTPResponse:
        name = request.body.decode("utf-8", errors="replace").strip() or "unnamed"
        item = {"id": len(self.items), "name": name}
        self.items.append(item)
        response = HTTPResponse.created(json.dumps(item).encode(), "application/json")
        response.set_header("Location", f"/items/{item['id']}")
        return response

    def _update_item(self, request: HTTPRequest, _server: HTTPServer) -> HTTPResponse:
        if not self.items:
            return HTTPResponse.not_found()
        new_name = request.body.decode("utf-8", errors="replace").strip()
        if not new_name:
            return HTTPResponse.bad_request("missing body")
        self.items[0]["name"] = new_name
        return HTTPResponse.ok(json.dumps(self.items[0]).encode(), "application/json")

    def _delete_item(self, _request: HTTPRequest, _server: HTTPServer) -> HTTPResponse:
        if not self.items:
            return HTTPResponse.not_found()
        self.items.pop(0)
        return HTTPResponse.no_content()


@dataclass
class _CacheEntry:
    response: HTTPResponse
    stored_at: float
    max_age: float | None
    etag: str | None
    last_modified: str | None


class HTTPCache:
    """A simple HTTP shared-cache simulator."""

    def __init__(self) -> None:
        self.store: dict[tuple[str, str], _CacheEntry] = {}

    @staticmethod
    def _key(method: str, url: str) -> tuple[str, str]:
        return (method.upper(), url)

    @staticmethod
    def _parse_max_age(cache_control: str) -> float | None:
        for directive in cache_control.split(","):
            directive = directive.strip()
            if directive.startswith("max-age="):
                try:
                    return float(directive.split("=", 1)[1])
                except ValueError:
                    return None
        return None

    def store_response(self, request: HTTPRequest, response: HTTPResponse) -> None:
        if request.method != "GET":
            return
        cache_control = response.headers.get("cache-control", "")
        if "no-store" in cache_control:
            return
        self.store[self._key(request.method, request.path)] = _CacheEntry(
            response=response,
            stored_at=time.time(),
            max_age=self._parse_max_age(cache_control),
            etag=response.headers.get("etag"),
            last_modified=response.headers.get("last-modified"),
        )

    def lookup(self, request: HTTPRequest, now: float | None = None) -> HTTPResponse | None:
        if request.method != "GET":
            return None
        entry = self.store.get(self._key(request.method, request.path))
        if entry is None:
            return None

        cc = entry.response.headers.get("cache-control", "")
        if "no-cache" in cc:
            return None

        if now is None:
            now = time.time()
        if entry.max_age is not None and now - entry.stored_at > entry.max_age:
            return None

        return entry.response

    def is_fresh(self, request: HTTPRequest, now: float | None = None) -> bool:
        return self.lookup(request, now) is not None


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------


def _build_dns_infrastructure() -> tuple[NameServer, RecursiveResolver]:
    root = NameServer(".", "root")
    root.add(DNSRecord(".", "NS", "a.root-servers.net"))
    root.add_glue("a.root-servers.net", "198.41.0.4")
    root.add(DNSRecord("com", "NS", "a.gtld-servers.net"))
    root.add_glue("a.gtld-servers.net", "192.5.6.30")

    com = NameServer("com", ".com TLD")
    com.add(DNSRecord("com", "NS", "a.gtld-servers.net"))
    com.add_glue("a.gtld-servers.net", "192.5.6.30")
    com.add(DNSRecord("example.com", "NS", "ns1.example.com"))
    com.add_glue("ns1.example.com", "192.0.2.1")

    example = NameServer("example.com", "example.com")
    example.add(DNSRecord("example.com", "A", "93.184.216.34"))
    example.add(DNSRecord("www.example.com", "CNAME", "example.com"))
    example.add(DNSRecord("ns1.example.com", "A", "192.0.2.1"))
    example.add(DNSRecord("mail.example.com", "A", "192.0.2.2"))
    example.add(DNSRecord("example.com", "MX", "10 mail.example.com"))

    resolver = RecursiveResolver(root)
    resolver.register_server("198.41.0.4", root)
    resolver.register_server("192.5.6.30", com)
    resolver.register_server("192.0.2.1", example)
    return root, resolver


def _demo_dns() -> None:
    print("=== DNS: recursive resolution of www.example.com ===")
    _, resolver = _build_dns_infrastructure()
    answer = resolver.resolve("www.example.com", "A")
    for step in resolver.trace_log:
        print(f"  {step}")
    print("  final records:")
    for rec in answer:
        print(f"    {rec.rtype} {rec.rdata} (TTL={rec.ttl})")

    print("\n=== DNS: cached lookup ===")
    resolver.trace_log.clear()
    cached = resolver.resolve("www.example.com", "A")
    for step in resolver.trace_log:
        print(f"  {step}")
    print(f"  cached A record: {cached[-1].rdata}")


def _demo_http() -> None:
    server = HTTPServer()
    cache = HTTPCache()

    print("\n=== HTTP: first GET /index.html ===")
    req1 = HTTPRequest("GET", "/index.html")
    resp1 = server.dispatch(req1)
    print(f"  status: {resp1.status} {resp1.reason}")
    print(f"  ETag: {resp1.headers.get('etag')}")
    cache.store_response(req1, resp1)

    print("\n=== HTTP: cached GET /index.html ===")
    req2 = HTTPRequest("GET", "/index.html")
    cached = cache.lookup(req2)
    if cached:
        print(f"  status: {cached.status} {cached.reason} (X-Cache: HIT)")
    else:
        print("  cache miss")

    print("\n=== HTTP: conditional GET /index.html ===")
    req3 = HTTPRequest(
        "GET",
        "/index.html",
        headers={"if-none-match": resp1.headers.get("etag", "")},
    )
    resp3 = server.dispatch(req3)
    print(f"  status: {resp3.status} {resp3.reason}")

    print("\n=== HTTP: POST /items ===")
    post = HTTPRequest("POST", "/items", body=b"notebook")
    resp_post = server.dispatch(post)
    print(f"  status: {resp_post.status} {resp_post.reason}")
    print(f"  Location: {resp_post.headers.get('location')}")

    print("\n=== HTTP: GET /items ===")
    resp_list = server.dispatch(HTTPRequest("GET", "/items"))
    print(f"  body: {resp_list.body.decode()}")

    print("\n=== HTTP: DELETE /items/0 ===")
    resp_del = server.dispatch(HTTPRequest("DELETE", "/items/0"))
    print(f"  status: {resp_del.status} {resp_del.reason}")

    print("\n=== HTTP: GET /missing ===")
    resp_404 = server.dispatch(HTTPRequest("GET", "/missing"))
    print(f"  status: {resp_404.status} {resp_404.reason}")

    print("\n=== HTTP: method not allowed ===")
    resp_405 = server.dispatch(HTTPRequest("TRACE", "/index.html"))
    print(f"  status: {resp_405.status} {resp_405.reason}")
    print(f"  Allow: {resp_405.headers.get('allow')}")


def _demo_overview() -> None:
    print("\n=== 408 protocol overview ===")
    overview = [
        ("DNS", "name resolution", "UDP/TCP", "53"),
        ("HTTP", "web documents", "TCP", "80/443"),
        ("SMTP", "send mail", "TCP", "25/587"),
        ("POP3", "retrieve mail", "TCP", "110/995"),
        ("IMAP", "sync mail folders", "TCP", "143/993"),
        ("FTP", "file transfer", "TCP", "21 control / 20 data"),
    ]
    for protocol, purpose, transport, port in overview:
        print(f"  {protocol:6} — {purpose:20} ({transport}, port {port})")


def main() -> None:
    _demo_dns()
    _demo_http()
    _demo_overview()


if __name__ == "__main__":
    main()
