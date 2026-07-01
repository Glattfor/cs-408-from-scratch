"""Tests for the application-layer DNS and HTTP simulation."""

import time
import unittest

from main import (
    DNSRecord,
    DNSResolverError,
    HTTPCache,
    HTTPRequest,
    HTTPResponse,
    HTTPServer,
    NameServer,
    RecursiveResolver,
)


def _sample_resolver() -> RecursiveResolver:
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

    resolver = RecursiveResolver(root)
    resolver.register_server("198.41.0.4", root)
    resolver.register_server("192.5.6.30", com)
    resolver.register_server("192.0.2.1", example)
    return resolver


class TestDNSResolver(unittest.TestCase):
    def test_resolve_a_record(self) -> None:
        resolver = _sample_resolver()
        answer = resolver.resolve("example.com", "A")
        self.assertEqual(len(answer), 1)
        self.assertEqual(answer[0].rtype, "A")
        self.assertEqual(answer[0].rdata, "93.184.216.34")

    def test_cname_chasing(self) -> None:
        resolver = _sample_resolver()
        answer = resolver.resolve("www.example.com", "A")
        self.assertTrue(any(r.rtype == "CNAME" for r in answer))
        self.assertEqual(answer[-1].rtype, "A")
        self.assertEqual(answer[-1].rdata, "93.184.216.34")

    def test_nxdomain(self) -> None:
        resolver = _sample_resolver()
        with self.assertRaises(DNSResolverError):
            resolver.resolve("doesnotexist.example.com", "A")

    def test_resolver_caching(self) -> None:
        resolver = _sample_resolver()
        first = resolver.resolve("example.com", "A")
        resolver.trace_log.clear()
        second = resolver.resolve("example.com", "A")
        self.assertEqual(first[-1].rdata, second[-1].rdata)
        self.assertTrue(any("CACHE HIT" in step for step in resolver.trace_log))


class TestHTTPRequestParsing(unittest.TestCase):
    def test_parse_simple_get(self) -> None:
        raw = "GET /index.html HTTP/1.1\r\nHost: example.com\r\n\r\n"
        req = HTTPRequest.parse(raw)
        self.assertEqual(req.method, "GET")
        self.assertEqual(req.path, "/index.html")
        self.assertEqual(req.headers["host"], "example.com")
        self.assertEqual(req.body, b"")

    def test_parse_post_body(self) -> None:
        raw = (
            "POST /items HTTP/1.1\r\n"
            "Content-Length: 4\r\n"
            "\r\n"
            "book"
        )
        req = HTTPRequest.parse(raw)
        self.assertEqual(req.method, "POST")
        self.assertEqual(req.body, b"book")

    def test_parse_rejects_malformed_request_line(self) -> None:
        with self.assertRaises(ValueError):
            HTTPRequest.parse("GET /index.html\r\n\r\n")


class TestHTTPServer(unittest.TestCase):
    def test_get_index(self) -> None:
        server = HTTPServer()
        resp = server.dispatch(HTTPRequest("GET", "/index.html"))
        self.assertEqual(resp.status, 200)
        self.assertIn("etag", resp.headers)
        self.assertIn("cache-control", resp.headers)

    def test_conditional_get_returns_304(self) -> None:
        server = HTTPServer()
        first = server.dispatch(HTTPRequest("GET", "/index.html"))
        etag = first.headers["etag"]
        second = server.dispatch(
            HTTPRequest("GET", "/index.html", headers={"if-none-match": etag})
        )
        self.assertEqual(second.status, 304)

    def test_post_creates_resource(self) -> None:
        server = HTTPServer()
        resp = server.dispatch(HTTPRequest("POST", "/items", body=b"pen"))
        self.assertEqual(resp.status, 201)
        self.assertEqual(server.items[0]["name"], "pen")

    def test_get_items_list(self) -> None:
        server = HTTPServer()
        server.dispatch(HTTPRequest("POST", "/items", body=b"pen"))
        resp = server.dispatch(HTTPRequest("GET", "/items"))
        self.assertEqual(resp.status, 200)
        self.assertIn(b"pen", resp.body)

    def test_delete_removes_resource(self) -> None:
        server = HTTPServer()
        server.dispatch(HTTPRequest("POST", "/items", body=b"pen"))
        resp = server.dispatch(HTTPRequest("DELETE", "/items/0"))
        self.assertEqual(resp.status, 204)
        self.assertEqual(len(server.items), 0)

    def test_not_found(self) -> None:
        server = HTTPServer()
        resp = server.dispatch(HTTPRequest("GET", "/nowhere"))
        self.assertEqual(resp.status, 404)

    def test_method_not_allowed(self) -> None:
        server = HTTPServer()
        resp = server.dispatch(HTTPRequest("TRACE", "/index.html"))
        self.assertEqual(resp.status, 405)
        self.assertIn("GET", resp.headers.get("allow", ""))


class TestHTTPCache(unittest.TestCase):
    def test_fresh_cache_hit(self) -> None:
        cache = HTTPCache()
        req = HTTPRequest("GET", "/index.html")
        resp = HTTPResponse.ok(b"hello")
        resp.set_header("Cache-Control", "max-age=60")
        cache.store_response(req, resp)
        self.assertTrue(cache.is_fresh(req))
        cached = cache.lookup(req)
        self.assertIsNotNone(cached)
        self.assertEqual(cached.body, b"hello")

    def test_stale_cache_miss(self) -> None:
        cache = HTTPCache()
        req = HTTPRequest("GET", "/index.html")
        resp = HTTPResponse.ok(b"hello")
        resp.set_header("Cache-Control", "max-age=1")
        cache.store_response(req, resp)
        self.assertIsNone(cache.lookup(req, now=time.time() + 5))

    def test_non_get_not_cached(self) -> None:
        cache = HTTPCache()
        req = HTTPRequest("POST", "/items", body=b"x")
        resp = HTTPResponse.created(b"created")
        resp.set_header("Cache-Control", "max-age=60")
        cache.store_response(req, resp)
        self.assertIsNone(cache.lookup(req))

    def test_no_store_not_cached(self) -> None:
        cache = HTTPCache()
        req = HTTPRequest("GET", "/secret")
        resp = HTTPResponse.ok(b"secret")
        resp.set_header("Cache-Control", "no-store")
        cache.store_response(req, resp)
        self.assertIsNone(cache.lookup(req))


class TestHTTPResponse(unittest.TestCase):
    def test_to_bytes_format(self) -> None:
        resp = HTTPResponse.ok(b"hi", "text/plain")
        data = resp.to_bytes()
        head = data.split(b"\r\n\r\n", 1)[0]
        self.assertIn(b"HTTP/1.1 200 OK", head)
        self.assertIn(b"Content-Type: text/plain", head)

    def test_status_helpers(self) -> None:
        self.assertEqual(HTTPResponse.created().status, 201)
        self.assertEqual(HTTPResponse.no_content().status, 204)
        self.assertEqual(HTTPResponse.not_modified().status, 304)
        self.assertEqual(HTTPResponse.moved_permanently("/x").status, 301)
        self.assertEqual(HTTPResponse.bad_request().status, 400)
        self.assertEqual(HTTPResponse.not_found().status, 404)
        self.assertEqual(HTTPResponse.method_not_allowed("GET").status, 405)
        self.assertEqual(HTTPResponse.server_error().status, 500)


if __name__ == "__main__":
    unittest.main()
