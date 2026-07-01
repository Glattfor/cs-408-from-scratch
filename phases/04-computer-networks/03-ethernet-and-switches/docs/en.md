# Ethernet and Switches

> How Layer 2 turns a shared wire into a self-learning, frame-forwarding fabric.

**Type:** Build
**Languages:** Python
**Prerequisites:** Network Models, Physical and Data Link
**Time:** ~60 minutes

## Learning Objectives

- Contrast MAC addresses with network-layer addresses and explain why both are needed.
- Build and parse an Ethernet II frame from raw bytes.
- Simulate CSMA/CD collision detection and binary exponential backoff.
- Implement a learning switch that maps MAC addresses to ports and floods when it must.
- Distinguish collision domains, broadcast domains, and VLANs on exam diagrams.

## The Problem

Imagine a small local-area network.  Hosts are plugged into the same coaxial cable or hub.  Two hosts transmitting at the same time corrupt each other's signals, so the medium needs a sharing rule.  Once a frame survives that rule, it still needs a destination address that works inside the LAN, because not every host is the intended recipient.  Finally, when the network grows, hubs become wasteful: every frame is repeated everywhere.  Switches solve that by learning which MAC address lives on which port and forwarding frames only where they need to go.

## Concept

### MAC addresses

A **MAC address** is a 48-bit hardware address, usually written as six colon-separated or hyphen-separated hex octets (for example, `00:1A:2B:3C:4D:5E`).  It identifies a network interface within a LAN, not a host across the Internet.  The least-significant bit of the first octet is the **individual/group (I/G)** bit: `0` for unicast, `1` for multicast.  The second bit is the **universal/local (U/L)** bit: `0` for a burned-in address, `1` for a locally administered address.  The all-ones address `FF:FF:FF:FF:FF:FF` is the **broadcast** address.

### CSMA/CD

**Carrier Sense Multiple Access with Collision Detection** is the classic shared-Ethernet access protocol:

1. **Carrier sense:** listen before talking.  If the medium is busy, wait.
2. **Multiple access:** anyone can transmit when the medium is idle.
3. **Collision detection:** if two stations start at nearly the same time, they detect the collision, send a jam signal, stop, and retry later.

After a collision, Ethernet uses **binary exponential backoff**.  On the *n*-th attempt, a station picks a random delay in `[0, 2^min(n, 10) - 1]` slot times.  This makes repeated collisions unlikely while keeping latency bounded.

### Ethernet II frame

```mermaid
flowchart LR
    subgraph "Ethernet II frame (bytes)"
        direction LR
        DST["Destination MAC<br/>6"]
        SRC["Source MAC<br/>6"]
        TYPE["EtherType<br/>2"]
        PAYLOAD["Payload<br/>46-1500"]
        FCS["FCS<br/>4"]
    end
    DST --- SRC --- TYPE --- PAYLOAD --- FCS
```

- **Destination/Source MAC:** 6 bytes each.
- **EtherType:** 2 bytes.  Values ≥ `0x0600` identify the upper-layer protocol; `0x0800` is IPv4, `0x0806` is ARP.
- **Payload:** 46 to 1500 bytes.  Shorter payloads are padded to 46 bytes in real hardware.
- **Frame Check Sequence:** 4-byte CRC computed over everything except the preamble/SFD and the FCS itself.  The receiver recomputes it and discards frames whose FCS does not match.

### Switches

A switch operates at the data-link layer.  It maintains a **MAC address table** that maps each observed source address to the port on which it arrived.  When a frame arrives:

1. Learn the source MAC → input port.
2. Look up the destination MAC.
   - If unknown, **flood** the frame out every port except the incoming one.
   - If known, **forward** only to that port.
   - If the destination port equals the incoming port, **drop** the frame.

Broadcast and multicast frames are flooded.

```mermaid
flowchart TD
    A["Frame arrives on port P"]
    B["Record source MAC → P"]
    C{"Destination known?"}
    D["Flood to all ports except P"]
    E["Destination port == P?"]
    F["Drop"]
    G["Forward to destination port"]

    A --> B --> C
    C -- No --> D
    C -- Yes --> E
    E -- Yes --> F
    E -- No --> G
```

Each switch port creates a separate **collision domain**, but by default all ports remain in the same **broadcast domain**.  To split broadcast domains without adding physical hardware, switches support **Virtual LANs (VLANs)**.  An access port belongs to one VLAN; a trunk port carries frames for multiple VLANs, tagging them with an 802.1Q header that adds a 12-bit VLAN ID.

## Build It

Open `code/main.py`.  It contains four from-scratch pieces:

- `MacAddress`: parses string representations, validates the 48-bit range, and detects broadcast/multicast addresses.
- `EthernetFrame`: builds and parses Ethernet II frames, computing a CRC-32 Frame Check Sequence over the header and payload.
- `Switch`: a learning switch with a MAC address table, flood/forward/drop decisions, and a decision log.
- `csma_cd_demo`: a short simulation of stations contending for a shared bus with binary exponential backoff.

Key implementation details to study:

- **Address representation:** the class normalizes both `:` and `-` separators and stores the address as an integer, which makes hashing into the switch table trivial.
- **Frame integrity:** the FCS is computed with `zlib.crc32`.  The parser recomputes the CRC and raises on mismatch so corruption is detected.
- **Switch learning:** every incoming frame teaches the switch something; unknown unicast frames are flooded, not dropped.
- **Backoff:** after each collision the maximum contention window doubles, capped at `2^10` slots, matching classic Ethernet behavior.

## Use It

Run the demo:

```bash
cd phases/04-computer-networks/03-ethernet-and-switches/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Try extending the demo:

- Add a fourth host and send a multicast frame.  Verify it is flooded.
- Corrupt a frame's payload and confirm the parser rejects it.
- Simulate a VLAN by giving the switch per-port VLAN IDs and restricting flood/forward to ports in the same VLAN.

## Complexity Analysis

| Operation                         | Time   | Space | Notes |
|-----------------------------------|--------|-------|-------|
| MAC address parse / normalize     | O(1)   | O(1)  | Fixed 48-bit length. |
| Ethernet frame build / parse      | O(L)   | O(L)  | `L` is payload length; header size is constant. |
| Switch table lookup / learn       | O(1)   | O(H)  | `H` is number of distinct hosts; hash table. |
| Switch flood                      | O(P)   | O(1)  | `P` is number of ports. |
| CSMA/CD backoff decision          | O(1)   | O(1)  | Random draw from `[0, 2^k - 1]`. |

The switch reduces a LAN from one giant collision domain to per-port collision domains, but its table size grows with the number of active hosts.

## Exam Notes

- **MAC vs IP:** MAC addresses are flat, 48-bit, and LAN-scoped; IP addresses are hierarchical, 32-bit or 128-bit, and network-scoped.  ARP bridges the two.
- **Collision domain vs broadcast domain:** a hub repeats everything, so all connected ports share one collision domain and one broadcast domain.  A switch isolates collision domains (one per port) but not broadcast domains.  A router or VLAN boundaries split broadcast domains.
- **Switch forwarding behavior:** unknown unicast is flooded, broadcast/multicast is flooded, known unicast is forwarded to exactly one port.  The source address is always learned first.
- **Minimum frame size:** classic Ethernet requires 64 bytes from destination MAC through FCS, so the payload is padded to at least 46 bytes.  Undersized frames are called runts and are discarded.
- **CSMA/CD only matters on half-duplex shared media.** Full-duplex switched links with dedicated bandwidth do not use CSMA/CD.
- **VLAN tag:** the 802.1Q tag is 4 bytes inserted after the source MAC; the 12-bit VLAN ID supports IDs `1-4094` (0 and 4095 are reserved).
