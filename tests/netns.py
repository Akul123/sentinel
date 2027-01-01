import subprocess
import time
import sys

# netns
NS_A = "netns_a"
NS_B = "netns_b"

# interfaces
VA = "if_a"
VB = "if_b"

# ip addresses
IPV4_A = "192.0.2.1"
IPV4_B = "192.0.2.2"
IPV6_A = "2001:0db8:0000:0000:0000:ff00:0042:8328"
IPV6_B = "2001:0db8:0000:0000:0000:ff00:0042:8329"

# CIDR
CIDR_IPV4_A = "/24"
CIDR_IPV4_B = "/24"
CIDR_IPV6_A = "/64"
CIDR_IPV6_B = "/64"

def ping(arg):
    res = subprocess.run(arg, capture_output=True, text=True, timeout=5).stdout.strip("\n")
    print(res)
    if "0 received" in res:
        return 0
    else:
        return 1


def send(line, proc):
    proc.stdin.write(line + "\n")
    proc.stdin.flush()          # don't wait for the pipe buffer to fill
    return proc.stdout.readline().strip()

def setup():
    subprocess.run(["ip", "netns", "add", NS_A], check=True)
    subprocess.run(["ip", "netns", "add", NS_B], check=True)
    subprocess.run(["ip", "link", "add", VA, "type", "veth", "peer", "name", VB], check=True)
    subprocess.run(["ip", "link", "set", VA, "netns", NS_A], check=True)
    subprocess.run(["ip", "link", "set", VB, "netns", NS_B], check=True)
    subprocess.run(["ip", "-n", NS_A, "addr", "add", IPV4_A + CIDR_IPV4_A, "dev", VA], check=True)
    subprocess.run(["ip", "-n", NS_B, "addr", "add", IPV4_B + CIDR_IPV4_B, "dev", VB], check=True)
    subprocess.run(["ip", "-n", NS_A, "-6", "addr", "add", "nodad", IPV6_A + CIDR_IPV6_A, "dev", VA], check=True)
    subprocess.run(["ip", "-n", NS_B, "-6", "addr", "add", "nodad", IPV6_B + CIDR_IPV6_B, "dev", VB], check=True)
    subprocess.run(["ip", "-n", NS_A, "link", "set", VA, "up"], check=True)
    subprocess.run(["ip", "-n", NS_B, "link", "set", VB, "up"], check=True)

def cleanup():
    # subprocess.run(["ip", "-n", NS_A, "link", "del", VA], check=True)
    # subprocess.run(["ip", "-n", NS_B, "link", "del", VB], check=True)
    subprocess.run(["ip", "netns", "del", NS_A], check=False)
    subprocess.run(["ip", "netns", "del", NS_B], check=False)

def test_ipv4_blocking():
    try:
        print("\n")
        print (f"\033[92m{test_ipv4_blocking.__name__.upper()} STARTED!\033[0m")
        proc = None

        # prepare network
        setup()

        # command for starting sentinel-cli in netns_b
        cmd = ["ip", "netns", "exec", NS_B, "./target/release/sentinel-cli",
               "--interface", VB]
        # run command
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1)

        assert proc.stdout.readline().strip() == "READY"

        if(not ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Failed to ping {IPV4_B} from {NS_A}")

        # block
        send(f"block {IPV4_A}", proc) # OK
        if(ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Succesful ping {IPV4_B} from {NS_A}")

        # unblock
        send(f"unblock {IPV4_A}", proc) # OK
        if(not ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Failed to ping {IPV4_B} from {NS_A}")

        print (f"\033[92m{test_ipv4_blocking.__name__.upper()} PASSED !\033[0m")

    finally:
        if proc is not None:
            proc.stdin.close()
            proc.terminate()
            proc.wait(timeout=5)

        cleanup()

def test_ipv6_blocking():
    try:
        print("\n")
        print (f"\033[92m{test_ipv6_blocking.__name__.upper()} STARTED!\033[0m")
        proc = None

        # prepare network
        setup()

        # command for starting sentinel-cli in netns_b
        cmd = ["ip", "netns", "exec", NS_B, "./target/release/sentinel-cli",
               "--interface", VB]
        # run command
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1)

        assert proc.stdout.readline().strip() == "READY"

        if(not ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV6_B])):
            raise ValueError(f"Failed to ping {IPV6_B} from {NS_A}")

        # block
        send(f"block {IPV6_A}", proc) # OK
        if(ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV6_B])):
            raise ValueError(f"Succesful ping {IPV6_B} from {NS_A}")

        # unblock
        send(f"unblock {IPV6_A}", proc) # OK
        if(not ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Failed to ping {IPV6_B} from {NS_A}")

        print (f"\033[92m{test_ipv6_blocking.__name__.upper()} PASSED !\033[0m")

    finally:
        if proc is not None:
            proc.stdin.close()
            proc.terminate()
            proc.wait(timeout=5)

        cleanup()

def test_vlan_8021Q():
    try:
        print("\n")
        print (f"\033[92m{test_vlan_8021Q.__name__.upper()} STARTED!\033[0m")
        proc = None

        # prepare network
        setup()
        # vlan 100
        subprocess.run(["ip", "-n", NS_A, "link", "add", "link", VA, "name", VA + ".100", "type", "vlan", "id", "100"])
        subprocess.run(["ip", "-n", NS_B, "link", "add", "link", VB, "name", VB + ".100", "type", "vlan", "id", "100"])
        subprocess.run(["ip", "-n", NS_A, "addr", "del", IPV4_A + CIDR_IPV4_A, "dev", VA], check=True)
        subprocess.run(["ip", "-n", NS_B, "addr", "del", IPV4_B + CIDR_IPV4_B, "dev", VB], check=True)
        subprocess.run(["ip", "-n", NS_A, "addr", "add", IPV4_A + CIDR_IPV4_A, "dev", VA + ".100"], check=True)
        subprocess.run(["ip", "-n", NS_B, "addr", "add", IPV4_B + CIDR_IPV4_B, "dev", VB + ".100"], check=True)
        subprocess.run(["ip", "-n", NS_A, "link", "set", VA + ".100", "up"], check=True)
        subprocess.run(["ip", "-n", NS_B, "link", "set", VB + ".100", "up"], check=True)

        # set offload to off so vlan is visible in xdp
        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA, "txvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA, "rxvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB, "txvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB, "rxvlan", "off"], check=True);

        # command for starting sentinel-cli in netns_b
        cmd = ["ip", "netns", "exec", NS_B, "./target/release/sentinel-cli",
               "--interface", VB]

        # run command
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1)

        # check if sentinel is ready
        assert proc.stdout.readline().strip() == "READY"

        # check if ping works
        if(not ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Failed to ping {IPV4_B} from {NS_A}")

        # block
        send(f"block {IPV4_A}", proc) # OK
        if(ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Succesful ping {IPV4_B} from {NS_A}")

        # unblock
        send(f"unblock {IPV4_A}", proc) # OK
        if(not ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Failed to ping {IPV4_B} from {NS_A}")

        print (f"\033[92m{test_vlan_8021Q.__name__.upper()} PASSED !\033[0m")

    finally:
        if proc is not None:
            proc.stdin.close()
            proc.terminate()
            proc.wait(timeout=5)

        cleanup()

# this test has to be moved TC ebpf since XDP can not get outer vlan tag in 802.1QinQ packets
def test_vlan_8021QinQ():
    try:
        print("\n")
        print (f"\033[92m{test_vlan_8021QinQ.__name__.upper()} STARTED!\033[0m")
        proc = None

        # prepare network
        setup()

        # vlan 100
        subprocess.run(["ip", "-n", NS_A, "link", "add", "link", VA, "name", VA + ".s100", "type", "vlan", "protocol", "802.1ad", "id", "100"])
        subprocess.run(["ip", "-n", NS_B, "link", "add", "link", VB, "name", VB + ".s100", "type", "vlan", "protocol", "802.1ad", "id", "100"])
        # vlan 200
        subprocess.run(["ip", "-n", NS_A, "link", "add", "link", VA + ".s100", "name", VA + ".s100.c200", "type", "vlan", "id", "200"])
        subprocess.run(["ip", "-n", NS_B, "link", "add", "link", VB + ".s100", "name", VB + ".s100.c200", "type", "vlan", "id", "200"])
        subprocess.run(["ip", "-n", NS_A, "addr", "del", IPV4_A + CIDR_IPV4_A, "dev", VA], check=True)
        subprocess.run(["ip", "-n", NS_B, "addr", "del", IPV4_B + CIDR_IPV4_B, "dev", VB], check=True)
        subprocess.run(["ip", "-n", NS_A, "addr", "add", IPV4_A + CIDR_IPV4_A, "dev", VA + ".s100.c200"], check=True)
        subprocess.run(["ip", "-n", NS_B, "addr", "add", IPV4_B + CIDR_IPV4_B, "dev", VB + ".s100.c200"], check=True)
        subprocess.run(["ip", "-n", NS_A, "link", "set", VA + ".s100", "up"], check=True)
        subprocess.run(["ip", "-n", NS_B, "link", "set", VB + ".s100", "up"], check=True)
        subprocess.run(["ip", "-n", NS_A, "link", "set", VA + ".s100.c200", "up"], check=True)
        subprocess.run(["ip", "-n", NS_B, "link", "set", VB + ".s100.c200", "up"], check=True)

        # set offload to off so vlan is visible in xdp
        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA, "txvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA, "rxvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB, "txvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB, "rxvlan", "off"], check=True);

        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA, "rx-vlan-stag-hw-parse", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB, "rx-vlan-stag-hw-parse", "off"], check=True);

        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA + ".s100", "txvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA + ".s100", "rxvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB + ".s100", "txvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB + ".s100", "rxvlan", "off"], check=True);

        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA + ".s100", "rx-vlan-stag-hw-parse", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB + ".s100", "rx-vlan-stag-hw-parse", "off"], check=True);

        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA + ".s100.c200", "txvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA + ".s100.c200", "rxvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB + ".s100.c200", "txvlan", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB + ".s100.c200", "rxvlan", "off"], check=True);

        subprocess.run(["ip", "netns", "exec", NS_A, "ethtool", "-K", VA + ".s100.c200", "rx-vlan-stag-hw-parse", "off"], check=True);
        subprocess.run(["ip", "netns", "exec", NS_B, "ethtool", "-K", VB + ".s100.c200", "rx-vlan-stag-hw-parse", "off"], check=True);

        # command for starting sentinel-cli in netns_b
        cmd = ["ip", "netns", "exec", NS_B, "./target/release/sentinel-cli",
               "--interface", VB]

        # run command
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1)

        # check if sentinel is ready
        assert proc.stdout.readline().strip() == "READY"

        # check if ping works
        if(not ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Failed to ping {IPV4_B} from {NS_A}")

        # block
        send(f"block {IPV4_A}", proc) # OK
        if(ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Succesful ping {IPV4_B} from {NS_A}")

        # unblock
        send(f"unblock {IPV4_A}", proc) # OK
        if(not ping(["ip", "netns", "exec", NS_A, "ping", "-c", "1", "-W", "1", IPV4_B])):
            raise ValueError(f"Failed to ping {IPV4_B} from {NS_A}")

        print (f"\033[92m{test_vlan_8021QinQ.__name__.upper()} PASSED !\033[0m")

    finally:
        if proc is not None:
            proc.stdin.close()
            proc.terminate()
            proc.wait(timeout=5)

        cleanup()


if __name__ == '__main__':
    test_ipv4_blocking()
    test_ipv6_blocking()

    test_vlan_8021Q()

    # this test has to be moved TC ebpf since XDP can not get outer vlan tag in 802.1QinQ packets
    # test_vlan_8021QinQ()
