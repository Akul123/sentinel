use std::net::{Ipv4Addr, Ipv6Addr};

pub const LABELS: [&str; 4] = [
    "pass",
    "drop",
    "malformed",
    "other"
];

pub fn ipv4_key(ip: Ipv4Addr) -> [u8; 4] {
    ip.octets()
}

pub fn ipv6_key(ip: Ipv6Addr) -> [u8; 16] {
    ip.octets()
}

pub fn decode_counter(bytes: &[u8]) -> Option<(u64,u64)> {
    Some((u64::from_ne_bytes(bytes.get(..8)?.try_into().ok()?), u64::from_ne_bytes(bytes.get(8..16)?.try_into().ok()?)))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn key() { assert_eq!(ipv4_key("192.0.2.1".parse().unwrap()), [192,0,2,1]); }
    #[test] fn counter() { let mut b = 3u64.to_ne_bytes().to_vec(); b.extend(42u64.to_ne_bytes()); assert_eq!(decode_counter(&b),Some((3,42))); assert_eq!(decode_counter(&b[..15]),None); }
}
