#pragma once

#include "common.h"

static __always_inline int parse_ipv6(
    struct xdp_md *ctx,
    __u8 offset,
    struct bl_ipv6_type *blocked_ipv6,
    struct counters *counters) {
    unsigned char *p = (void *)(long)ctx->data;
    unsigned char *end = (void *)(long)ctx->data_end;
    __u64 bytes = end - p;

    p += offset; // position pointer to begining of the layer3 header

    if (p + ETH_IPV6_HDR_LEN > end)
        return finish(MALFORMED, bytes, counters);

    const struct ip6_hdr *ip6 = (const struct ip6_hdr *)p;

    if (bpf_map_lookup_elem(blocked_ipv6, &ip6->ip6_src))
        return finish(DROP, bytes, counters);

    return finish(PASS, bytes, counters);
};
