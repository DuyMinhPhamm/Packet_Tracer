"""Thiết kế và kiểm tra logic IPv4 của Project 3. Không mô phỏng IOS."""
from ipaddress import IPv4Network, IPv4Address
from pathlib import Path
from itertools import combinations
import csv

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "setup"
IDS = ["25120382", "25120375", "25120370"]
GROUP = "_".join(IDS)
XX = sum(int(i[-1]) for i in IDS)
BLOCK = IPv4Network(f"192.168.{XX}.0/24")
NEED = dict(Sales=100, Marketing=50, IT=25, HR=12, Server=5, L12=2, L23=2)
NET = {}
cursor = BLOCK.network_address
for name, need in NEED.items():
    prefix = 32 - (need + 1).bit_length()
    n = NET[name] = IPv4Network((cursor, prefix))
    assert n.subnet_of(BLOCK) and n.num_addresses // 2 - 2 < need <= n.num_addresses - 2
    cursor += n.num_addresses
assert cursor == BLOCK.broadcast_address + 1
assert not any(a.overlaps(b) for a, b in combinations(NET.values(), 2))

DNS, WEB = NET["Server"][2], NET["Server"][3]
DOMAIN = f"www.nhom{XX}.lab"
PORTS = {
    "R1": {"0/0": ("Sales", 1), "0/1": ("L12", 1), "1/0": ("IT", 1)},
    "R2": {"0/0": ("L12", 2), "0/1": ("L23", 1), "1/0": ("Server", 1)},
    "R3": {"0/0": ("Marketing", 1), "0/1": ("L23", 2), "1/0": ("HR", 1)}
}
VIA = {
    "R1": dict.fromkeys(["Marketing", "HR", "Server", "L23"], NET["L12"][2]),
    "R2": {"Sales": NET["L12"][1], "IT": NET["L12"][1],
           "Marketing": NET["L23"][2], "HR": NET["L23"][2]},
    "R3": dict.fromkeys(["Sales", "IT", "Server", "L12"], NET["L23"][1])
}
LANS = {
    "Sales": ("SW1", "PC-S1", "PC-S2"), "IT": ("SW2", "PC-IT1"),
    "Server": ("SW5", "DHCP-DNS", "WEB"), "Marketing": ("SW3", "PC-M1", "PC-M2"),
    "HR": ("SW4", "PC-HR1")
}
PC = {pc: (lan, NET[lan][10 + i]) for lan,(sw,*hosts) in LANS.items()
      if lan != "Server" for i,pc in enumerate(hosts)}
POOL = {lan: (NET[lan][2], NET[lan][1 + NEED[lan]]) for lan in LANS if lan != "Server"}
for lan,(start,end) in POOL.items():
    assert NET[lan][1] < start <= end < NET[lan].broadcast_address
    assert int(end) - int(start) + 1 == NEED[lan]
DIRECT = {r: {lan for lan,i in ports.values()} for r,ports in PORTS.items()}
OWNER = {NET[lan][i]: r for r,ports in PORTS.items() for lan,i in ports.values()}
assert len(OWNER) == 9
for r in PORTS:
    assert set(VIA[r]) == set(NET) - DIRECT[r] and len(VIA[r]) == 4
    for dest, hop in VIA[r].items():
        assert OWNER[hop] != r and any(hop in NET[n] for n in DIRECT[r])

def route(router, dest):
    path = [router]
    while dest not in DIRECT[path[-1]]:
        nxt = OWNER[VIA[path[-1]][dest]]
        assert nxt not in path
        path.append(nxt)
    return path

def ios(r):
    lines = ["enable", "configure terminal", "hostname " + r]
    for port,(lan,offset) in PORTS[r].items():
        n = NET[lan]
        lines += ["interface FastEthernet" + port, f" ip address {n[offset]} {n.netmask}"]
        if lan in POOL:
            lines.append(f" ip helper-address {DNS}")
        lines += [" no shutdown", " exit"]
    for dest,hop in VIA[r].items():
        n = NET[dest]
        lines.append(f"ip route {n.network_address} {n.netmask} {hop}")
    return "\n".join(lines + ["end", "write memory", ""])

def write_table(file, header, rows):
    with (OUT/file).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header.split())
        writer.writerows(rows)

def create():
    OUT.mkdir(exist_ok=True)
    (ROOT/GROUP/"Config").mkdir(parents=True, exist_ok=True)
    (ROOT/"evidence").mkdir(exist_ok=True)
    for r in PORTS:
        (OUT/f"{r}.ios").write_text(ios(r), encoding="ascii")
    for sw,*_ in LANS.values():
        (OUT/f"{sw}.ios").write_text(f"enable\nconfigure terminal\nhostname {sw}\nend\nwrite memory\n", encoding="ascii")
    assert sum(ios(r).count("ip helper-address") for r in PORTS) == 4
    write_table("vlsm.csv","Subnet Hosts h CIDR Mask First Last Broadcast Gateway",
                [(k,NEED[k],32-n.prefixlen,n,n.netmask,n[1],n[-2],n[-1],n[1] if k in LANS else "-") for k,n in NET.items()])
    write_table("dhcp.csv","Pool Gateway DNS Start Mask Users Last",
                [(k,NET[k][1],DNS,a,NET[k].netmask,NEED[k],b) for k,(a,b) in POOL.items()])
    devices = {**PC,"DHCP-DNS":("Server",DNS),"WEB":("Server",WEB)}
    write_table("static.csv","Device LAN IP Mask Gateway DNS",
                [(k,lan,ip,NET[lan].netmask,NET[lan][1],DNS) for k,(lan,ip) in devices.items()])
    links = []
    for r,interfaces in PORTS.items():
        for port,(lan,i) in interfaces.items():
            if lan in LANS:
                links.append((r,"Fa"+port,LANS[lan][0],"Fa0/24","Straight-through",lan))
            elif i == 1:
                peer,peerport = next((p,j) for p,other in PORTS.items() for j,li in other.items() if li==(lan,2))
                links.append((r,"Fa"+port,peer,"Fa"+peerport,"Cross-over",lan))
    for lan,(sw,*hosts) in LANS.items():
        links.extend((sw,"Fa0/"+str(i),host,"Fa0","Straight-through",lan) for i,host in enumerate(hosts,1))
    assert len(links) == 15 and len(set([(a,b) for a,b,*_ in links]+[(a,b) for _,_,a,b,*_ in links]))==30
    write_table("links.csv","Device_A Port_A Device_B Port_B Cable Subnet",links)
    checks = []
    for pc,(lan,ip) in PC.items():
        commands = []
        for host,(dest,target) in devices.items():
            if host == pc:
                continue
            commands.append(f"ping {target}")
            path = [] if lan==dest else route(OWNER[NET[lan][1]], dest)
            back = [] if lan==dest else route(OWNER[NET[dest][1]], lan)
            assert path == back[::-1]
            checks.append([pc,ip,host,target," > ".join(path) or "LAN"," > ".join(back) or "LAN"])
        (OUT/f"{pc}-static.txt").write_text("\n".join(commands)+"\n",encoding="ascii")
    assert len(checks)==42
    write_table("paths-design.csv","From IP_A To IP_B Forward Return", checks)
    for r in PORTS:
        for dest in NET:
            route(r,dest)
    print(f"{BLOCK} | 7 subnets | 15 cables | 9 router IPs | 12 routes | 4 pools | 42 theoretical paths + returns")

if __name__ == "__main__":
    create()
