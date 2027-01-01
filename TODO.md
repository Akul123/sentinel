
# SentinelXDP — Project Roadmap

High-performance Linux network security platform.

- **Data plane:** C, eBPF, XDP
- **Control plane:** Rust, libbpf-rs
- **Target release:** v1.0

## v0.1 — Foundation

- [x] Define project architecture
- [x] Create Cargo workspace
- [x] Implement C eBPF program
- [x] Integrate libbpf-rs and libbpf-cargo
- [x] Implement Ethernet parsing
- [x] Implement VLAN parsing
- [x] Implement IPv4 parsing
- [x] Implement packet boundary checks
- [x] Implement per-CPU packet counters
- [x] Implement per-CPU byte counters
- [x] Implement source IPv4 filtering
- [x] Implement interactive Rust CLI
- [x] Implement dynamic rule management
- [x] Integrate standalone eBPF Makefile target
- [x] Verify eBPF compilation
- [x] Verify Rust compilation
- [x] Verify kernel verifier acceptance
- [x] Pass Rust unit tests
- [x] Pass network namespace integration tests
- [x] Generate Cargo.lock
- [x] Release v0.1

## v0.2 — Network Protocol Parsing

- [x] Refactor packet parser into separate modules
- [x] Implement IPv6 parsing
- [x] Implement IPv6 extension header handling
- [x] Implement Python test mechanism
- [ ] Implement TCP parsing
- [ ] Implement UDP parsing
- [ ] Implement ICMP/ICMPv6 parsing
- [ ] Handle fragmented packets
- [ ] Handle malformed packets
- [ ] Implement per-protocol statistics
- [ ] Add packet parser test vectors
- [ ] Add BPF_PROG_TEST_RUN tests
- [ ] Release v0.2

## v0.3 — Advanced Firewall Engine

- [ ] Define shared policy ABI
- [ ] Implement allowlists and denylists
- [ ] Implement CIDR filtering using LPM trie
- [ ] Implement destination IP filtering
- [ ] Implement source/destination port filtering
- [ ] Implement protocol-based filtering
- [ ] Implement rule priorities
- [ ] Implement default policy
- [ ] Implement per-rule statistics
- [ ] Implement atomic policy updates
- [ ] Implement policy configuration validation
- [ ] Release v0.3

## v0.4 — DDoS Protection

- [ ] Implement per-source traffic accounting
- [ ] Implement packet rate measurement
- [ ] Implement bandwidth measurement
- [ ] Implement token bucket rate limiting
- [ ] Implement per-IP rate limits
- [ ] Implement per-flow rate limits
- [ ] Implement TCP SYN monitoring
- [ ] Implement UDP flood detection
- [ ] Implement temporary blocking
- [ ] Implement automatic rule expiration
- [ ] Test false positives and resource limits
- [ ] Release v0.4

## v0.5 — Flow Tracking and Security Events

- [ ] Define five-tuple flow structures
- [ ] Implement flow tracking using LRU maps
- [ ] Implement flow expiration
- [ ] Implement TCP state observation
- [ ] Implement TC eBPF hooks
- [ ] Implement ingress and egress telemetry
- [ ] Implement BPF ring buffers
- [ ] Implement security event structures
- [ ] Implement event sampling
- [ ] Implement Rust event consumer
- [ ] Implement structured security logging
- [ ] Release v0.5

## v0.6 — Rust Management Daemon

- [ ] Create sentinel-core crate
- [ ] Create sentinel-daemon crate
- [ ] Refactor CLI to use sentinel-core
- [ ] Integrate Tokio asynchronous runtime
- [ ] Implement Unix domain socket communication
- [ ] Implement configuration using Serde and TOML
- [ ] Implement persistent firewall policies
- [ ] Implement graceful shutdown
- [ ] Implement configuration reload
- [ ] Implement REST API using Axum
- [ ] Implement API authentication
- [ ] Create systemd service
- [ ] Release v0.6

## v0.7 — Process-Aware Network Security

- [ ] Implement cgroup socket hooks
- [ ] Implement socket connection monitoring
- [ ] Implement process execution monitoring
- [ ] Collect PID and executable information
- [ ] Collect user and cgroup information
- [ ] Implement container identification
- [ ] Correlate network flows with processes
- [ ] Implement application-based policies
- [ ] Implement per-process network statistics
- [ ] Implement unauthorized connection alerts
- [ ] Validate process attribution limitations
- [ ] Release v0.7

## v0.8 — Observability and Performance

- [ ] Implement Prometheus metrics exporter
- [ ] Create Grafana dashboard
- [ ] Implement packets-per-second metrics
- [ ] Implement bandwidth metrics
- [ ] Implement dropped packet metrics
- [ ] Implement flow statistics
- [ ] Measure CPU utilization
- [ ] Measure BPF map memory utilization
- [ ] Measure packet processing latency
- [ ] Benchmark against nftables
- [ ] Benchmark against xdp-filter
- [ ] Compare native and generic XDP
- [ ] Investigate AF_XDP
- [ ] Optimize BPF map lookups
- [ ] Document reproducible benchmark results
- [ ] Release v0.8

## v0.9 — Distributed Security Platform

- [ ] Create sentinel-controller crate
- [ ] Implement distributed agent registration
- [ ] Implement gRPC communication using Tonic
- [ ] Implement mutual TLS authentication
- [ ] Implement centralized policy management
- [ ] Implement node health monitoring
- [ ] Implement distributed telemetry collection
- [ ] Implement policy versioning
- [ ] Implement policy rollback
- [ ] Implement offline agent operation
- [ ] Implement audit logs
- [ ] Test multi-node deployment
- [ ] Release v0.9

## v1.0 — Production Engineering

- [ ] Implement GitHub Actions CI/CD
- [ ] Integrate Rust Clippy
- [ ] Integrate rustfmt
- [ ] Integrate C static analysis
- [ ] Implement protocol parser fuzz testing
- [ ] Implement Rust property-based testing
- [ ] Test multiple Linux kernel versions
- [ ] Test x86-64 architecture
- [ ] Test ARM64 architecture
- [ ] Support BTF and CO-RE where applicable
- [ ] Implement safe coexistence with other XDP programs
- [ ] Implement upgrade and recovery procedures
- [ ] Document system architecture
- [ ] Document threat model
- [ ] Document security limitations
- [ ] Document performance characteristics
- [ ] Create installation packages
- [ ] Create deployment guide
- [ ] Select open-source license
- [ ] Release v1.0

## Future Research

- [ ] Industrial protocol security
  - [ ] Modbus TCP
  - [ ] PROFINET
  - [ ] EtherNet/IP
  - [ ] OPC UA
  - [ ] MQTT
- [ ] SmartNIC hardware offloading
- [ ] AF_XDP userspace packet processing
- [ ] Kubernetes network security
- [ ] Threat intelligence integration
- [ ] Traffic anomaly detection
- [ ] Multi-tenant security policies
- [ ] High-availability controller
- [ ] Integration with Suricata and Zeek

## Engineering Principles

- C for eBPF programs.
- Rust for all userspace application components.
- Keep the kernel data plane minimal and efficient.
- Keep complex policy logic in userspace.
- Validate all packet boundaries before accessing memory.
- Minimize dynamic memory allocations.
- Prefer per-CPU data structures where appropriate.
- Test new features in isolated network namespaces.
- Benchmark before optimizing.
- Document architectural decisions.
- Never claim unverified performance or security guarantees.

## Definition of Done

A feature is complete when:

- [ ] Implementation is complete.
- [ ] Code review is complete.
- [ ] Relevant tests pass.
- [ ] Kernel verifier accepts the eBPF program.
- [ ] Documentation is updated.
- [ ] Security implications have been evaluated.
- [ ] Performance impact has been evaluated.

## Reference Projects

- https://github.com/xdp-project/xdp-tools
- https://github.com/libbpf/libbpf-rs
- https://github.com/libbpf/libbpf
- https://github.com/cilium/cilium
- https://github.com/cilium/tetragon
- https://github.com/gamemann/XDP-Firewall
- https://github.com/OISF/suricata
- https://github.com/zeek/zeek
- https://github.com/torvalds/linux

## Learning Resources

- https://docs.ebpf.io/
- https://docs.kernel.org/bpf/
- https://doc.rust-lang.org/book/
- https://doc.rust-lang.org/nomicon/
- https://tokio.rs/tokio/tutorial
- https://github.com/xdp-project/xdp-tutorial
