"""Bangun TopologyPlan ladder generik untuk skala ekstensi (20R / 24R).

Pola ladder identik dengan skala 4-16 (Apendiks A protokol): dua baris router
m x 2, rantai atas, rung vertikal, rantai bawah, LAN sumber di R1 dan LAN
tujuan di R(m). Port serial dialokasikan otomatis: link top dulu, lalu rung,
lalu bottom, selalu port bebas pertama -- pola ini mereproduksi pemetaan
4-16 router (Serial0/0/0, 0/0/1, lalu 0/0/2, lalu 0/1/0).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PLANS = ROOT / "simulation" / "plans"
PORTS = ["Se0/0/0", "Se0/0/1", "Se0/0/2", "Se0/1/0", "Se0/1/1"]


def full(itf):
    return (itf.replace("Se0/0/3", "Serial0/1/1")
               .replace("Se0/0/2", "Serial0/1/0")
               .replace("Se0/0/1", "Serial0/0/1")
               .replace("Se0/0/0", "Serial0/0/0")
               .replace("Se0/1/0", "Serial0/1/0")
               .replace("Se0/1/1", "Serial0/1/1"))


def allocate(used, router):
    for p in PORTS:
        if (router, p) not in used:
            used.add((router, p))
            return p
    raise RuntimeError("kehabisan port serial di " + router)


def build(n, proto):
    m = n // 2
    top = [f"R{i}" for i in range(1, m + 1)]
    bot = [f"R{m + i}" for i in range(1, m + 1)]
    routers = top + bot
    used = set()
    links, k = [], 0

    def link(kind, label, a, b):
        nonlocal k
        k += 1
        pa, pb = allocate(used, a), allocate(used, b)
        links.append({"id": k, "label": label, "kind": kind, "status": "UTAMA" if kind == "top" else "CADANGAN",
                      "a": a, "if_a": pa, "ip_a": f"10.{n}.{k}.1", "b": b, "if_b": pb,
                      "ip_b": f"10.{n}.{k}.2", "subnet": f"10.{n}.{k}.0/30"})

    for i in range(m - 1):
        link("top", f"Top-{i + 1}", top[i], top[i + 1])
    for i in range(m):
        link("rung", f"Rung-{i + 1}", top[i], bot[i])
    for i in range(m - 1):
        link("bottom", f"Bottom-{i + 1}", bot[i], bot[i + 1])

    lan_s = {"router": "R1", "if": "Gi0/0", "subnet": f"172.16.{n}.0/24",
             "gateway": f"172.16.{n}.1", "host": f"172.16.{n}.10"}
    lan_d = {"router": f"R{m}", "if": "Gi0/0", "subnet": f"172.17.{n}.0/24",
             "gateway": f"172.17.{n}.1", "host": f"172.17.{n}.10"}
    loopbacks = {r: f"10.{n}.0.{i + 1}/32" for i, r in enumerate(routers)}

    # posisi kanvas 1920x663 (usable x 45..1825, y 45..553)
    step = 1700 / max(m - 1, 1)
    x0 = 60
    pos = {}
    for j in range(1, m + 1):
        x = round(x0 + (j - 1) * step)
        pos[f"R{j}"] = [x, 90]
        pos[f"R{m + j}"] = [x, 300]
    pos["SW-S"] = [x0, 445]
    pos["PC-S"] = [x0 - 15, 520]
    pos["SW-D"] = [round(x0 + (m - 1) * step), 445]
    pos["PC-D"] = [round(x0 + (m - 1) * step) + 30, 520]

    ifaces = {r: {} for r in routers}
    dce = set()
    serial = {}
    for l in links:
        ifaces[l["a"]][full(l["if_a"])] = f'{l["ip_a"]}/30'
        ifaces[l["b"]][full(l["if_b"])] = f'{l["ip_b"]}/30'
        dce.add((l["a"], full(l["if_a"])))
        serial.setdefault(l["a"], []).append(full(l["if_a"]))
        serial.setdefault(l["b"], []).append(full(l["if_b"]))
    ifaces[lan_s["router"]]["GigabitEthernet0/0"] = f'{lan_s["gateway"]}/24'
    ifaces[lan_d["router"]]["GigabitEthernet0/0"] = f'{lan_d["gateway"]}/24'

    devices, modules, dev_links = [], [], []
    for r in routers:
        devices.append({"name": r, "model": "2911", "category": "router", "role": "core_router",
                        "x": pos[r][0], "y": pos[r][1], "interfaces": ifaces[r], "gateway": "",
                        "interfaces_v6": {}, "gateway_v6": "", "vlan": 0, "wireless": False, "ap": ""})
        modules.append({"device": r, "slot": "0/0", "module": "HWIC-2T"})
        modules.append({"device": r, "slot": "0/1", "module": "HWIC-2T"})
    for name, model in (("SW-S", "2960-24TT"), ("SW-D", "2960-24TT")):
        devices.append({"name": name, "model": model, "category": "switch", "role": "access_switch",
                        "x": pos[name][0], "y": pos[name][1], "interfaces": {}, "gateway": "",
                        "interfaces_v6": {}, "gateway_v6": "", "vlan": 0, "wireless": False, "ap": ""})
    for nm, lan, pcx in (("PC-S", lan_s, pos["PC-S"]), ("PC-D", lan_d, pos["PC-D"])):
        devices.append({"name": nm, "model": "PC-PT", "category": "pc", "role": "end_host",
                        "x": pcx[0], "y": pcx[1],
                        "interfaces": {"FastEthernet0": lan["host"] + "/24"}, "gateway": lan["gateway"],
                        "interfaces_v6": {}, "gateway_v6": "", "vlan": 0, "wireless": False, "ap": ""})
    for l in links:
        dev_links.append({"device_a": l["a"], "port_a": full(l["if_a"]), "device_b": l["b"],
                          "port_b": full(l["if_b"]), "cable": "serial"})
    dev_links += [
        {"device_a": lan_s["router"], "port_a": "GigabitEthernet0/0", "device_b": "SW-S",
         "port_b": "GigabitEthernet0/1", "cable": "straight"},
        {"device_a": "SW-S", "port_a": "FastEthernet0/1", "device_b": "PC-S",
         "port_b": "FastEthernet0", "cable": "straight"},
        {"device_a": lan_d["router"], "port_a": "GigabitEthernet0/0", "device_b": "SW-D",
         "port_b": "GigabitEthernet0/1", "cable": "straight"},
        {"device_a": "SW-D", "port_a": "FastEthernet0/1", "device_b": "PC-D",
         "port_b": "FastEthernet0", "cable": "straight"}]

    networks = {}
    for l in links:
        net = l["subnet"].split("/")[0]
        for r in (l["a"], l["b"]):
            networks.setdefault(r, set()).add((net, "0.0.0.3"))
    networks.setdefault(lan_s["router"], set()).add((lan_s["subnet"].split("/")[0], "0.0.0.255"))
    networks.setdefault(lan_d["router"], set()).add((lan_d["subnet"].split("/")[0], "0.0.0.255"))

    ospf, eigrp, extra, cli = [], [], {}, {}
    hello, dead = (5, 15) if proto == "OSPF" else (5, 15)
    for r in routers:
        rid = loopbacks[r].split("/")[0]
        nets = [{"network": nw, "wildcard": wc, "area": 0} for nw, wc in sorted(networks[r])]
        if proto == "OSPF":
            ospf.append({"router": r, "process_id": 1, "router_id": rid, "networks": nets})
        else:
            eigrp.append({"router": r, "as_number": 100, "router_id": rid,
                          "networks": [{"network": x["network"], "wildcard": x["wildcard"]} for x in nets],
                          "no_auto_summary": True, "variance": 1})
        lines = ["enable", "configure terminal", "interface Loopback0",
                 f" ip address {loopbacks[r].split('/')[0]} 255.255.255.255", " no shutdown", " exit"]
        for itf in serial[r]:
            lines += [f"interface {itf}", " bandwidth 2000"]
            if (r, itf) in dce:
                lines.append(" clock rate 2000000")
            if proto == "OSPF":
                lines += [" ip ospf network point-to-point", f" ip ospf hello-interval {hello}",
                          f" ip ospf dead-interval {dead}"]
            else:
                lines += [f" ip hello-interval eigrp 100 {hello}"]
            lines += [" no shutdown", " exit"]
        if proto == "OSPF":
            lines += ["router ospf 1", " auto-cost reference-bandwidth 100",
                      " passive-interface GigabitEthernet0/0", " passive-interface Loopback0"]
        else:
            lines += ["router eigrp 100", " no auto-summary", " variance 1",
                      " passive-interface GigabitEthernet0/0", " passive-interface Loopback0"]
        lines.append("end")
        cli[r] = lines
        extra[r] = lines[2:]

    plan = {
        "name": f"{proto}_{n}R", "devices": devices, "modules": modules, "links": dev_links,
        "dhcp_pools": [], "static_routes": [], "ospf_configs": ospf, "rip_configs": [],
        "eigrp_configs": eigrp, "vlans": [], "access_ports": [], "trunks": [], "subinterfaces": [],
        "extra_cli": extra,
        "validations": [{"check_type": "ping", "from_device": "PC-S", "to_target": lan_d["host"],
                         "expected": "Reply"}],
    }
    return plan, cli, {"n_links": len(links), "deg": {r: len(serial[r]) for r in routers},
                       "lan": lan_d, "lpri": links[0], "skip": lan_d["router"]}


def main():
    PLANS.mkdir(parents=True, exist_ok=True)
    for n in (20, 24):
        for proto in ("OSPF", "EIGRP"):
            plan, cli, meta = build(n, proto)
            (PLANS / f"{proto}_{n}R.plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
            (PLANS / f"{proto}_{n}R.cli.json").write_text(json.dumps(cli, indent=2), encoding="utf-8")
            print(f"{proto}_{n}R: {len(plan['links'])} links, deg max={max(meta['deg'].values())}, "
                  f"skip={meta['skip']}")


if __name__ == "__main__":
    main()
