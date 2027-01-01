#pragma once
#include "common.h"

static __always_inline int parse_ipv4(
    struct xdp_md *ctx,
    __u8 offset,
    struct bl_ipv4_type *blocked_ipv4,
    struct counters *counters) {
    unsigned char *p = (void *)(long)ctx->data;
    unsigned char *end = (void *)(long)ctx->data_end;
    __u64 bytes = end - p; // length of the packet

    p += offset; // position pointer to begining of the layer3 header

    if (p + ETH_MINIMUM_IPV4_HDR_LEN > end)
        return finish(MALFORMED, bytes, counters);

    const struct iphdr *ip_hdr = (const struct iphdr *)p;

    if (ip_hdr->version != 4)
        return finish(MALFORMED, bytes, counters);

    if (bpf_map_lookup_elem(blocked_ipv4, &ip_hdr->saddr))
        return finish(DROP, bytes, counters);

    return finish(PASS, bytes, counters);
};
