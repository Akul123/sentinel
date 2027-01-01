# SentinelXDP

A small XDP firewall I built to learn eBPF properly. The packet path is C running
in the Linux XDP hook; the loader, rules and stats are Rust. It's aimed at people
learning XDP — the code is deliberately small enough to read in one sitting.

Current state: v0.1, source-IP blocking for IPv4 and IPv6, learning project,
not production.

## Getting started

You'll need a recent Clang with BPF support, libbpf headers, and stable Rust.

```sh
sudo apt update
sudo apt install build-essential clang llvm libelf-dev zlib1g-dev \
  libbpf-dev pkg-config iproute2 iputils-ping make

# install Rust from https://rustup.rs, then restart your shell
# sanity check: clang --print-targets should list bpf
```

Then:

```sh
make test          # Rust unit tests
make build         # builds the eBPF object and the CLI
make integration   # runs the Python netns test (needs root)
```

How the build fits together: `libbpf-cargo` compiles the C file and generates
typed skeleton bindings into Cargo's `OUT_DIR`; `libbpf-rs` opens the object and
attaches the program. No nightly Rust required. One rough edge: the include
path in `build.rs` is hardcoded for x86-64 Ubuntu — it'll need adjusting
elsewhere. Dependencies are pinned to the 0.24 libbpf family, and the first
build produces a `Cargo.lock` you should commit.

## Running it

On a throwaway interface (see `tests/netns.py` for one), start the CLI as root:

```sh
sudo target/release/sentinel-cli --interface YOUR_TEST_VETH
```

Commands:

- `stats` — four lines of packet/byte totals across CPUs
- `block <ipv4/ipv6 address>` — add an exact source IP to the hash map
- `unblock <ipv4/ipv6 address>` — remove it
- `list` — show blocked addresses
- `quit` — detach and exit (EOF also works)

The map is live, so `block`/`unblock` take effect immediately — no reload.
Counters are per-CPU to avoid cache-line contention, which means a `stats`
read isn't an atomic snapshot across CPUs. Also worth knowing: bytes are
XDP-visible frame lengths, not wire lengths.

The four categories are exclusive: `pass` is accepted IPv4, `drop` is blocked
IPv4, `malformed` is rejected headers (including more than two VLAN tags),
and `other` is accepted non-IPv4. Total traffic is their sum.

## How it's put together (reading order)

1. `sentinel-ebpf/sentinel.bpf.c` — start here. XDP runs on ingress, before the
   normal IP stack, so you're deciding `PASS` or `DROP` on raw bytes. The program
   checks bounds before reading Ethernet, up to two VLAN tags, and the IPv4 base
   header, then validates version, header length and declared total length.
   That's it — no transport payloads, no checksum validation.
2. `sentinel-common/src/lib.rs` — the shared wire format. The map key is four
   network-order bytes, not a host integer, and counters are two native-endian
   `u64`s in C order. Rust decodes explicitly so there are no unsafe casts or
   alignment assumptions. Unit tests cover the encoding and truncated values.
3. `sentinel-cli/build.rs` and `src/main.rs` — the userspace side. The generated
   skeleton gives typed handles to the program and maps; `MaybeUninit` holds the
   open object and lifetimes keep it alive. The link is RAII: when the process
   exits, the FD closes and the program detaches. Nothing is pinned.
4. `tests/netns.py` — two isolated namespaces (`netns_a`, `netns_b`) joined by a
   veth pair. The CLI runs on `netns_b` and `netns_a` pings it before and after
   `block`/`unblock`, covering IPv4, IPv6 and 802.1Q VLAN traffic. Needs root
   with network and BPF capabilities and a kernel/interface that supports
   native XDP BPF-link attachment — there's no generic fallback. The 802.1QinQ
   test is present but commented out: XDP doesn't see the outer tag on QinQ
   packets, so that one has to move to TC eBPF later.

## Limitations (please read before pointing it at anything real)

- ARP still passes through; filtering is IPv4/IPv6 source addresses only.
- The source IP can be spoofed — this is stateless source matching.
- IPv4 fragments are filtered by source, not reassembled.
- No CIDR ranges, no egress protection, no rate limiting.
- No persistence, no authentication.
- No stateful connection tracking.

## Where it's going

See `TODO.md`: IPv6 extension headers and transport protocols are next, then
CIDRs, rate limiting and the rest. Suggestions and issues are welcome.