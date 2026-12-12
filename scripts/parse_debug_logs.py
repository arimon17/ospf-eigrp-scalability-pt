"""Rangkum log debug berstempel milidetik (hasil __dbg3) menjadi tabel kronologi.

Input : revisi_simulasi/logs/raw_debug_<CELL>.txt, format:
        ### cell=... proto=... scale=... mode=... recovery=... marks={...}
        ROUTER|ms|teks baris log
Output: revisi_simulasi/logs/debug_ospf_8R_16R.txt
        revisi_simulasi/logs/debug_eigrp_8R_16R.txt
        revisi_simulasi/data/debug_timeline_summary.csv
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "logs"
DATA = ROOT / "data"

KIND = [
    ("link_down", re.compile(r"(UPDOWN|LINEPROTO).*(down|changed state)", re.I)),
    ("neighbor_or_fsm", re.compile(r"(ADJCHG|NBRCHANGE)", re.I)),
    ("spf_or_query", re.compile(r"(SPF|DUAL|QUERY|FSM)", re.I)),
    ("rib_update", re.compile(r"\bRT:\s")),
]


def classify(text):
    for kind, rx in KIND:
        if rx.search(text):
            return kind
    return "other"


def main():
    files = sorted(LOGS.glob("raw_debug_*.txt"))
    rows = []
    raw = {"OSPF": [], "EIGRP": []}
    for path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        meta = {}
        header = ""
        if lines and lines[0].startswith("### "):
            header = lines[0][4:]
            for kv in header.split(" "):
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    meta[k] = v
            try:
                meta["marks"] = json.loads(header.split("marks=", 1)[1]) if "marks=" in header else {}
            except json.JSONDecodeError:
                meta["marks"] = {}
        proto = meta.get("proto", path.stem.split("_")[2])
        raw.setdefault(proto, []).append(
            "\n" + "=" * 72 + f"\n{header}\n" + "=" * 72)
        base = {}
        for line in lines[1:]:
            parts = line.split("|")
            if len(parts) < 3:
                continue
            router, ms, text = parts[0], parts[1], "|".join(parts[2:]).strip()
            if not text:
                continue
            raw[proto].append(f"{router:4s} {ms:>9s}  {text}")
            try:
                ms = float(ms)
            except ValueError:
                ms = None
            kind = classify(text)
            if kind == "link_down" and router not in base and ms is not None:
                base[router] = ms
        for line in lines[1:]:
            parts = line.split("|")
            if len(parts) < 3:
                continue
            router, ms, text = parts[0], parts[1], "|".join(parts[2:]).strip()
            if not text:
                continue
            try:
                msv = float(ms)
            except ValueError:
                continue
            ref = base.get(router)
            rows.append({
                "cell": meta.get("cell", path.stem),
                "protocol": proto,
                "scale_routers": meta.get("scale", ""),
                "timer_mode": meta.get("mode", ""),
                "router": router,
                "event_kind": classify(text),
                "sim_timestamp": "" if ms == "" else f"{int(msv) // 3600000:02d}:{(int(msv) // 60000) % 60:02d}:{(int(msv) // 1000) % 60:02d}.{int(msv) % 1000:03d}",
                "ms_from_link_down": round(msv - ref, 1) if ref is not None else None,
                "ms_absolute": msv,
                "raw_line": text[:180],
            })
        if "recovery" in meta:
            rows.append({"cell": meta.get("cell", ""), "protocol": proto,
                         "scale_routers": meta.get("scale", ""), "timer_mode": meta.get("mode", ""),
                         "router": "PC-S", "event_kind": "first_reply",
                         "sim_timestamp": "",
                         "ms_from_link_down": float(meta["recovery"]) * 1000,
                         "ms_absolute": None,
                         "raw_line": f"balasan ICMP pertama (wall-clock runner) = {meta['recovery']} s"})

    for proto, body in raw.items():
        names = {"OSPF": "debug_ospf_8R_16R.txt", "EIGRP": "debug_eigrp_8R_16R.txt"}
        if proto in names and body:
            (LOGS / names[proto]).write_text(
                f"# Log debug mentah berstempel milidetik - {proto} (PT 9, service timestamps debug datetime msec)\n"
                + "\n".join(body) + "\n", encoding="utf-8")

    fields = ["cell", "protocol", "scale_routers", "timer_mode", "router", "event_kind",
              "sim_timestamp", "ms_from_link_down", "ms_absolute", "raw_line"]
    with (DATA / "debug_timeline_summary.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"{len(rows)} baris kronologi debug dari {len(files)} berkas")
    for kind in ("link_down", "neighbor_or_fsm", "spf_or_query", "rib_update", "first_reply"):
        sel = [r for r in rows if r["event_kind"] == kind and r["ms_from_link_down"] is not None]
        if sel:
            vals = sorted(r["ms_from_link_down"] for r in sel)
            print(f"  {kind:16s} n={len(vals):3d} median={vals[len(vals)//2]:.0f} ms "
                  f"min={vals[0]:.0f} max={vals[-1]:.0f}")


if __name__ == "__main__":
    main()
