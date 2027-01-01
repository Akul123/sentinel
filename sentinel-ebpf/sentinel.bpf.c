#include <linux/bpf.h>
#include <linux/if_ether.h>
#include <bpf/bpf_helpers.h>
#include <bpf/bpf_endian.h>

#include "common.h"
#include "ipv4.h"
#include "ipv6.h"

struct counters counters SEC(".maps");
struct bl_ipv4_type blocked_ipv4 SEC(".maps");
struct bl_ipv6_type blocked_ipv6 SEC(".maps");

struct ethhdr* parse_l2(struct xdp_md *ctx) {
    unsigned char *p = (void *)(long)ctx->data;
    unsigned char *end = (void *)(long)ctx->data_end;
    __u64 bytes = end - p;

    return (struct ethhdr*)p;
}

SEC("xdp") int sentinel(struct xdp_md *ctx) {
    unsigned char *p = (void *)(long)ctx->data;
    unsigned char *end = (void *)(long)ctx->data_end;
    __u64 bytes = end - p;
    __u16 proto = 0; // Layer 3 protocol
    __u8 offset = 0;

    if (p + ETH_HLEN > end)
        return finish(MALFORMED, bytes, &counters);

    // get L2 information up to VLAN tag
    struct ethhdr* ethhdr = parse_l2(ctx);

    // drop packages containing vlan tag
    proto = bpf_ntohs(ethhdr->h_proto);

    //move offset on the end of the layer2 header
    offset = ETH_HLEN;

    bpf_printk("vlan line 41 proto=0x%x offset=%u", proto, offset);

    // Debug only: show raw L2 bytes 12..23 (two TPID/TCI pairs)
    // if (p + 24 <= end) {
    //     bpf_printk("L2 bytes12-17: tp1=0x%x tci1=0x%x next1=0x%x",
    //                p[12] << 8 | p[13],
    //                p[14] << 8 | p[15],
    //                p[16] << 8 | p[17]);
    //     bpf_printk("L2 bytes18-23: tp2=0x%x tci2=0x%x next2=0x%x",
    //                p[18] << 8 | p[19],
    //                p[20] << 8 | p[21],
    //                p[22] << 8 | p[23]);
    // } else {
    //     bpf_printk("L2 raw: frame shorter than 24 bytes (len=%llu)", bytes);
    // }

    // if VLAN tag follows ethernet header
    if (proto == ETH_P_8021Q ||
        proto == ETH_P_8021AD) {

        if (p + ETH_HLEN + sizeof(struct vlan_tag) > end)
            return finish(MALFORMED, bytes, &counters);

        // move to end of the ethernet header
        p += ETH_HLEN;
        struct vlan_tag *vt = (struct vlan_tag*)p;
        __u16 s_tci = bpf_ntohs(vt->tci);
        __u16 s_vid = s_tci & 0x0fff;

        offset += 4;
        p += 4;
        bpf_printk("vlan line 58 proto=0x%x offset=%u s_vid=%d next_proto = 0x%x\n", proto, offset, s_vid, bpf_ntohs(vt->next_proto));

        proto = bpf_ntohs(vt->next_proto);
        if (proto == ETH_P_8021Q ||
            proto == ETH_P_8021AD) {

            if(p + sizeof(struct vlan_tag) > end)
                return finish(MALFORMED, bytes, &counters);

            vt = (struct vlan_tag*)p;
            __u16 c_tci = bpf_ntohs(vt->tci);
            __u16 c_vid = c_tci & 0x0fff;
            offset += 4;
            p += 4;
            bpf_printk("vlan line 73 proto=0x%x offset=%u c_vid=%d \n", proto, offset, c_vid);
            proto = bpf_ntohs(vt->next_proto); // move to layer 3 protocol
        }
    }

    bpf_printk("vlan line 77 proto=0x%x offset=%u", proto, offset);

    // if there is a 3rd vlan drop the package
    if (proto == ETH_P_8021Q ||
        proto == ETH_P_8021AD) {
        return finish(MALFORMED, bytes, &counters);
    }

    // continue to layer 3
    if (proto == ETH_P_IP)
        return parse_ipv4(ctx, offset, &blocked_ipv4, &counters);

    if (proto == ETH_P_IPV6)
        return parse_ipv6(ctx, offset, &blocked_ipv6, &counters);

    return finish(PASS, bytes, &counters);
}

char LICENSE[] SEC("license") = "GPL";
