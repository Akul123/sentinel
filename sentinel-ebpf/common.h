#pragma once

#include <linux/bpf.h>
#include <linux/if_ether.h>
#include <netinet/ip6.h>
#include <netinet/ip.h>
#include <bpf/bpf_helpers.h>

#define ETH_MINIMUM_IPV4_HDR_LEN    20
#define ETH_IPV6_HDR_LEN            40

enum outcome {
    PASS,
    DROP,
    MALFORMED,
    OTHER };

struct vlan_tag {
    __be16 tci;
    __be16 next_proto;
} __attribute__((packed));

struct pkt_info {

};

struct counter {
    __u64 packets;
    __u64 bytes;
};

struct counters {
    __uint(type, BPF_MAP_TYPE_PERCPU_ARRAY);
    __uint(max_entries, 4);
    __type(key, __u32);
    __type(value, struct counter);
};

struct bl_ipv4_type {
    __uint(type, BPF_MAP_TYPE_HASH);
    __uint(max_entries, 4096);
    __type(key, uint32_t);
    __type(value, __u8);
};

struct bl_ipv6_type{
    __uint(type, BPF_MAP_TYPE_HASH);
    __uint(max_entries, 4096);
    __type(key, struct in6_addr);
    __type(value, __u8);
};

static __always_inline int finish(__u32 outcome, __u64 bytes, struct counters *counters) {
    struct counter *c = bpf_map_lookup_elem(counters, &outcome);

    if (c) {
        c->packets++;
        c->bytes += bytes;
    }

    return outcome == DROP ||
            outcome == MALFORMED ? XDP_DROP : XDP_PASS;
};