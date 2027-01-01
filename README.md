# SentinelXDP v0.1 — C + Rust

Educational ingress IPv4 firewall. C runs in the Linux XDP hook; Rust owns the userspace loader, rules and statistics. No Go or C userspace application code (libbpf itself is a native C dependency). Shell is used only for test orchestration. This is a starter, not a production security boundary.

## Setup
Use a disposable Ubuntu 24.04 x86-64 VM with a recent kernel, root access and network access to crates.io. Do not attach to your SSH or production interface.

```sh
sudo apt update
sudo apt install build-essential clang llvm libelf-dev zlib1g-dev libbpf-dev pkg-config iproute2 iputils-ping make
```
Install stable Rust from https://rustup.rs/ and restart the shell. Ensure `clang` is the distribution compiler with BPF support (`clang --print-targets`).

```sh
make test
make build
make integration
```
The build script uses libbpf-cargo to compile the C source and generate Rust skeleton bindings in Cargo's OUT_DIR. libbpf-rs loads the object and attaches the program. The include path in build.rs targets x86-64 Ubuntu; adjust for other distributions/architectures. No nightly Rust is required. Dependencies are constrained to the 0.24 libbpf family; the first successful Cargo build generates Cargo.lock. Commit that lockfile for reproducibility.

## Architecture and learning path
1. Read sentinel-ebpf/sentinel.bpf.c. XDP runs before the normal IP stack on ingress. The program checks packet bounds before reading Ethernet, up to two VLAN tags, and the IPv4 base header. It checks version, header length and declared total length. It returns XDP_PASS or XDP_DROP. It does not inspect transport payloads or validate checksums.
2. Read sentinel-common/src/lib.rs. The map key is four network-order bytes, not a host-endian integer. Counter values are two native-endian u64 fields in C order. Rust decodes bytes explicitly, avoiding unsafe casts and alignment assumptions. Unit tests cover the encoding and truncated values.
3. Read sentinel-cli/build.rs and src/main.rs. Cargo workspaces share dependency resolution. The generated skeleton exposes typed program and map handles. MaybeUninit provides storage for the skeleton's open object; ownership and lifetimes keep it alive. Result and ? propagate failures; Context explains the failing operation. The link is an RAII resource: normal exit or process termination closes its FD and detaches the program. No persistent pinning is used.
4. Read tests/netns.sh. Two isolated namespaces connected by a veth pair emulate sender and receiver. The test checks pass, block, counters, unblock, and cleanup. It requires root with network and BPF capabilities. Native XDP BPF-link attachment must be supported by the test interface/kernel; there is no generic fallback in v0.1.

## CLI
On an isolated interface, run `sudo target/release/sentinel-cli --interface YOUR_TEST_VETH`. Commands:

- `stats`: four lines with packet and byte totals, aggregated across possible CPUs.
- `block 192.0.2.1`: insert an exact IPv4 source address into the hash map.
- `unblock 192.0.2.1`: delete the address.
- `list`: list blocked addresses.
- `quit`: exit and detach. EOF also exits.

The map is live: updates do not require reloading the program. Each CPU has its own counter slot, avoiding shared counter contention. Reads are not atomic snapshots across CPUs. Bytes are XDP-visible frame lengths, not wire lengths. The categories are exclusive: pass is accepted IPv4, drop is blocked IPv4, malformed is rejected headers (including more than two VLAN tags), other is accepted non-IPv4. Total traffic is the sum of all four. ARP and IPv6 pass, so this is not a comprehensive firewall. Source IP can be spoofed. IPv4 fragments are filtered by source but not reassembled. No stateful filtering, CIDR, egress protection, rate limiting, persistence, or authentication is implemented.

## Troubleshooting
- Missing asm/types.h: check the multiarch include path in build.rs.
- No BPF target: install distro clang and ensure it is first on PATH.
- Permission denied: use a VM with BPF and network privileges; root in a restricted container is insufficient.
- Attach fails: check driver XDP support and existing XDP programs. Do not force replacement.
- Verifier rejects program: inspect libbpf diagnostics and simplify pointer bounds checks; C source checks are not a substitute for kernel verification.

## Next steps
Add parser test vectors via BPF_PROG_TEST_RUN, IPv6 and CIDR policies, then rate limiting and ring-buffer telemetry. Benchmark only after correctness is verified. Learn Rust traits and error types by separating the CLI from a reusable control-plane library.

References: https://github.com/libbpf/libbpf-rs ; https://docs.kernel.org/bpf/ ; https://doc.rust-lang.org/book/ .
