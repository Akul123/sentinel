#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

# netns
a="sx-a-$$";
b="sx-b-$$";

# interfaces
va="sa_$$";
vb="sb_$$"

cleanup() {
    if [[ -n ${child:-} ]];
    then kill "$child" 2>/dev/null || true; wait "$child" 2>/dev/null || true;
    fi;

    ip netns del "$a" 2>/dev/null || true;
    ip netns del "$b" 2>/dev/null || true;
}

ping_ipv4_test() {
    ip netns exec "$a" ping -c 1 -W 1 192.0.2.2;
}

ping_ipv6_test() {
    ip netns exec "$a" ping -6 -c 1 -W 1 2001:0db8:0000:0000:0000:ff00:0042:8329;
}

command_ok() {
    printf '%s\n' "$1" >&"${FW[1]}";
    read -r -t 5 reply <&"${FW[0]}";
    printf 'reply: %s\n' "$reply"
    [[ $reply == OK ]];
}

trap cleanup EXIT
ip netns add "$a";
ip netns add "$b"
ip link add "$va" type veth peer name "$vb"
ip link set "$va" netns "$a";
ip link set "$vb" netns "$b"
ip -n "$a" addr add 192.0.2.1/24 dev "$va";
ip -n "$b" addr add 192.0.2.2/24 dev "$vb"
ip -n "$a" -6 addr add nodad 2001:0db8:0000:0000:0000:ff00:0042:8328/64 dev "$va"
ip -n "$b" -6 addr add nodad 2001:0db8:0000:0000:0000:ff00:0042:8329/64 dev "$vb"
ip -n "$a" link set "$va" up;
ip -n "$b" link set "$vb" up

coproc FW {
    exec ip netns exec "$b" "$PWD/target/release/sentinel-cli" --interface "$vb";
}

child=$FW_PID
read -r -t 15 ready <&"${FW[0]}"; [[ $ready == READY ]]

#ipv4
echo -------------------------------------------------------------
echo IPV4 TEST
echo -------------------------------------------------------------
ping_ipv4_test
command_ok 'block 192.0.2.1'

if ping_ipv4_test;
then echo 'FAIL: blocked traffic passed';
exit 1;
fi

printf 'stats\n' >&"${FW[1]}"
for label in pass drop malformed other; do
    read -r -t 5 line <&"${FW[0]}";
    [[ $line =~ ^$label\ packets=([0-9]+)\ bytes=([0-9]+)$ ]]
    if [[ $label == pass || $label == drop ]];
    then (( BASH_REMATCH[1] > 0 && BASH_REMATCH[2] > 0 ));
    fi
done

command_ok 'unblock 192.0.2.1';
ping_ipv4_test

# ipv6
echo -------------------------------------------------------------
echo IPV6 TEST
echo -------------------------------------------------------------
ping_ipv6_test
command_ok 'block 2001:0db8:0000:0000:0000:ff00:0042:8328'

if ping_ipv6_test;
then echo 'FAIL: blocked traffic passed';
exit 1;
fi

printf 'stats\n' >&"${FW[1]}"
for label in pass drop malformed other; do
    read -r -t 5 line <&"${FW[0]}";
    [[ $line =~ ^$label\ packets=([0-9]+)\ bytes=([0-9]+)$ ]]
    if [[ $label == pass || $label == drop ]];
    then (( BASH_REMATCH[1] > 0 && BASH_REMATCH[2] > 0 ));
    fi
done

command_ok 'unblock 2001:0db8:0000:0000:0000:ff00:0042:8328';
ping_ipv6_test


printf 'quit\n' >&"${FW[1]}";
wait "$child";
child=''

echo PASS
