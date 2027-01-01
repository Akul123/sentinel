use anyhow::{Context, Result};
use clap::Parser;
use libbpf_rs::{skel::{OpenSkel, SkelBuilder}, MapCore, MapFlags};
use sentinel_common::{decode_counter, ipv4_key, ipv6_key, LABELS};
use std::{io::{self, BufRead, Write}, mem::MaybeUninit, net::{IpAddr, Ipv4Addr}};
mod bpf { include!(concat!(env!("OUT_DIR"), "/sentinel.skel.rs")); }
use bpf::*;

#[derive(Parser)]
struct Args {
    #[arg(long)] interface: String,
}

fn main() -> Result<()> {
    let args = Args::parse();
    // Read the interface index without a C FFI call.
    anyhow::ensure!(!args.interface.contains('/') && !args.interface.is_empty(), "invalid interface");

    let index: i32 = std::fs::read_to_string(format!("/sys/class/net/{}/ifindex", args.interface))?.trim().parse()?;
    let mut storage = MaybeUninit::uninit();
    let builder = SentinelSkelBuilder::default();
    let open = builder.open(&mut storage).context("open BPF skeleton")?;
    let skel = open.load().context("load BPF (check verifier output and privileges)")?;

    // BPF link owns attachment; dropping it detaches only our program.
    let link = skel.progs.sentinel.attach_xdp(index).context("attach XDP; use an isolated veth")?;

    println!("READY");
    io::stdout().flush()?;

    for line in io::stdin().lock().lines() {
        let line = line?;
        let parts: Vec<_> = line.split_whitespace().collect();

        if parts.as_slice() == ["quit"] {
            break;
        }

        let result: Result<()> = (|| {
            match parts.as_slice() {
                ["stats"] => {
                    for (i,label) in LABELS.iter().enumerate() {
                        let values = skel.maps.counters.lookup_percpu(&(i as u32).to_ne_bytes(), MapFlags::ANY)?
                                                                     .context("missing counter")?;
                        let (mut packets,mut bytes) = (0u128, 0u128);

                        for value in values {
                            let (p,b) = decode_counter(&value).context("bad counter ABI")?;
                            packets += p as u128;
                            bytes += b as u128;
                        }

                        println!("{label} packets={packets} bytes={bytes}");
                    }
                }

                ["block", ip] => {
                    let ip_addr = ip.parse::<IpAddr>()?;

                    match ip_addr {
                        IpAddr::V4(ip) => {
                            skel.maps.blocked_ipv4.update(&ipv4_key(ip), &[1], MapFlags::ANY)?;
                        }
                        IpAddr::V6(ip) => {
                            skel.maps.blocked_ipv6.update(&ipv6_key(ip), &[1], MapFlags::ANY)?;
                        }
                    }

                    println!("OK");
                }
                ["unblock", ip] => {
                    let ip_addr = ip.parse::<IpAddr>()?;

                    match ip_addr {
                        IpAddr::V4(ip) => {
                            skel.maps.blocked_ipv4.delete(&ipv4_key(ip))?;
                        }
                        IpAddr::V6(ip) => {
                            skel.maps.blocked_ipv6.delete(&ipv6_key(ip))?;
                        }
                    }

                    println!("OK"); }
                ["list"] => { for key in skel.maps.blocked_ipv4.keys() { if let Ok(o) = <[u8;4]>::try_from(key.as_slice()) { println!("{}", Ipv4Addr::from(o)); } } }
                _ => anyhow::bail!("commands: stats | block IP | unblock IP | list | quit"),
            } Ok(())
        })();

        if let Err(e) = result { println!("ERROR: {e:#}"); }

        io::stdout().flush()?;
    }

    drop(link); Ok(())
}
