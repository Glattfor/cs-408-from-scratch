# Network Layer: IP

> The network layer tears down the illusion that every host is on the same wire by giving every interface a globally meaningful address and a packet format that routers can forward.

**Type:** Build
**Languages:** Python
**Prerequisites:** [Network Models](../../01-network-models/docs/en.md), [Physical and Data Link Layer](../../02-physical-and-data-link/docs/en.md), [Ethernet and Switches](../../03-ethernet-and-switches/docs/en.md)
**Time:** ~75 minutes

## Learning Objectives

- Convert IPv4 addresses between dotted-decimal and 32-bit integer forms from scratch.
- Parse and pack a simplified IPv4 header, including header-checksum recomputation.
- Calculate network, broadcast, host range, and host count from an IPv4 CIDR prefix.
- Allocate variable-length subnets and explain how CIDR conserves address space.
- Simulate ARP, DHCP, NAT, and ICMP at the level needed for 408-style reasoning.
- Spot common 408 traps in subnetting, NAT port translation, and IP header fields.

## The Problem

A switch forwards frames using MAC addresses, but that only works inside one broadcast domain.  When a packet must travel across multiple networks, the sender needs:

1. A logical address that is independent of the underlying hardware.
2. A packet format that routers can interpret and forward hop-by-hop.
3. A way to learn the hardware address of the next hop on the local link.
4. A way to obtain an address automatically rather than configuring every host by hand.
5. A way to share a single public address among many private hosts.
6. A way to report errors such as "destination unreachable" or "time exceeded."

The Internet Protocol (IP) and its supporting protocols solve these problems at the network layer.

## Concept

### IPv4 addressing

An IPv4 address is a 32-bit number, usually written as four decimal octets separated by dots, e.g. `192.168.1.10`.  The leftmost bits identify the network; the remaining bits identify the host.  A **CIDR prefix** such as `/24` says how many bits are the network portion.

```mermaid
flowchart LR
    subgraph "IPv4 address 192.168.1.10 / 24"
        N["Network bits\n192.168.1"]
        H["Host bits\n10"]
    end
```

Given an address and a prefix length:

- The **network address** is the address with all host bits set to 0.
- The **broadcast address** is the address with all host bits set to 1.
- The **usable host range** lies strictly between those two values.

### IPv4 packet header

A simplified view of the IPv4 header (fixed 20 bytes when no options are present):

```mermaid
block-beta
    columns 10
    V["Version\n4b"] I["IHL\n4b"] TOS["TOS\n8b"] LEN["Total Length\n16b"]
    ID["Identification\n16b"] FLG["Flags\n3b"] OFF["Fragment Offset\n13b"]
    TTL["TTL\n8b"] PROTO["Protocol\n8b"] CKS["Header Checksum\n16b"]
    SRC["Source IP\n32b"]
    DST["Destination IP\n32b"]
```

Key fields for 408:

- **Version:** `4` for IPv4, `6` for IPv6.
- **IHL:** header length in 32-bit words; minimum 5 (20 bytes).
- **TTL:** decremented by each router; dropped when it reaches 0 to prevent loops.
- **Protocol:** indicates the payload protocol, e.g. `6` for TCP, `17` for UDP, `1` for ICMP.
- **Header checksum:** computed only over the header, recomputed at every hop because TTL changes.

### ARP

Address Resolution Protocol (ARP) maps an IP address on the local link to a MAC address.  A host broadcasts an ARP request; the owner of the target IP replies with its MAC.  Learned mappings are cached in an **ARP table**.

### DHCP

Dynamic Host Configuration Protocol (DHCP) lets a host obtain an IP address lease automatically.  The classic exchange is DORA: Discover, Offer, Request, Acknowledge.  The server hands out addresses from a configured pool.

### NAT

Network Address Translation (NAT) rewrites IP addresses and transport-layer ports so many private hosts can share one public address.  A **NAT table** records inside `(ip, port)` to outside `(public_ip, public_port)` mappings.

### ICMP

Internet Control Message Protocol (ICMP) carries network-layer control and error messages.  Echo request and echo reply, used by `ping`, have type `8` and type `0` respectively.

## Build It

Open `code/main.py`.  It implements a miniature network layer from scratch using only the Python standard library:

- `IPv4Address`: dotted-decimal parsing, integer conversion, and validation.
- `IPv4Header`: pack and parse a 20-byte IPv4 header, plus header-checksum calculation.
- `IPv4Network`: CIDR subnet math, host-range calculation, and VLSM allocation.
- `ARPTable`: learn and resolve IP-to-MAC mappings.
- `DHCPServer`: allocate and release addresses from a lease pool.
- `NATTable`: inside-to-outside and outside-to-inside translation.
- `ICMPPacket`: echo request/reply simulation.

Study the checksum function carefully: it sums 16-bit words, folds overflow back in, and takes the one's complement.  This is the same algorithm the IP and ICMP checksums use.

## Use It

Run the demo:

```bash
cd phases/04-computer-networks/04-network-layer-ip/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try extending the code with a 408-style subnetting drill:

1. Given `172.16.0.0/16`, allocate subnets for four departments needing 120, 60, 30, and 14 hosts.
2. Verify that each subnet has enough usable addresses and that the allocations do not overlap.
3. For one subnet, compute the network address, broadcast address, first usable host, and last usable host.

## Complexity Analysis

| Operation | Time | Space |
|---|---|---|
| IPv4 address parse / to integer | O(1) | O(1) |
| IPv4 header pack / parse | O(1) | O(1) |
| Subnet calculation | O(1) | O(1) |
| ARP lookup | O(n) table scan | O(n) entries |
| DHCP lease allocation | O(n) worst case to find free lease | O(n) lease pool |
| NAT translation lookup | O(n) table scan | O(n) entries |

A production stack would use hash tables for ARP and NAT lookups, giving O(1) average time.  The Python implementations use linear scans to keep the data structures explicit.

## Exam Notes

- The IPv4 header checksum covers **only the header**, not the payload.  It is recomputed at every router because TTL changes.
- Usable hosts in a `/n` subnet are `2^(32-n) - 2` (subtract network and broadcast).  A `/31` has 0 usable hosts by that rule but is sometimes used for point-to-point links.
- In NAT, the transport-layer port is rewritten along with the IP address.  The outside world sees the public IP and a unique public port for each inside flow.
- ARP operates within a broadcast domain; routers do not forward ARP requests across subnets.
- DHCP uses UDP ports 67 (server) and 68 (client).  Remember DORA: Discover, Offer, Request, Acknowledge.
- ICMP is not a transport protocol; it is carried directly inside IP with protocol number 1.
- 408 subnetting questions often ask for the number of subnets or hosts after borrowing bits.  Borrowing `k` bits creates `2^k` subnets; each subnet loses `2` addresses for network and broadcast.
