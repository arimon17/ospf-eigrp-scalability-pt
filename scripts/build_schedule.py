"""Susun jadwal sel kampanye Fase A dengan urutan teracak (seed=42).

Jadwal = daftar sel (protokol x skala x mode timer) yang dieksekusi berurutan.
Satu kanvas Packet Tracer hanya memuat satu topologi, sehingga pengacakan
diterapkan pada urutan SEL; trial di dalam sel berurutan (didokumentasikan
sebagai keterbatasan di Metode). Kolom run_order = posisi global trial.
"""
import csv
import json
import random
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkPad\Desktop\Jurnal_OSPF_EIGRP")
SEED = 42
REPS = {"matched": 3, "default": 2}
PING_COUNT = 200


def degrees(plan_path):
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    deg = {}
    for link in plan["links"]:
        if link.get("cable") != "serial":
            continue
        deg[link["device_a"]] = deg.get(link["device_a"], 0) + 1
        deg[link["device_b"]] = deg.get(link["device_b"], 0) + 1
    return dict(sorted(deg.items(), key=lambda kv: int(kv[0][1:])))


def main():
    cells = []
    for mode in ("default", "matched"):
        for proto in ("OSPF", "EIGRP"):
            for n in (4, 8, 12, 16):
                reps = REPS[mode]
                cells.append({"protocol": proto, "scale": n, "timer_mode": mode, "reps": reps,
                              "cell_key": f"{proto}-{n}R-{mode}"})
    rnd = random.Random(SEED)
    rnd.shuffle(cells)
    # Sel validasi instrumen (OSPF-4R default, topologi terkecil) dijalankan pertama
    # sebagai uji asap runner; sisanya mengikuti urutan teracak seed 42.
    smoke = [c for c in cells if c["cell_key"] == "OSPF-4R-default"][0]
    cells.remove(smoke)
    smoke["order_note"] = "instrument smoke test, dijalankan pertama (bukan bagian pengacakan)"
    cells.insert(0, smoke)
    order, base = [], 1
    for c in cells:
        c["run_order_base"] = base
        base += c["reps"]
        c["cell"] = f"{c['protocol']}-{c['scale']}R-{c['timer_mode']}"
        proto, n = c["protocol"], c["scale"]
        if c["timer_mode"] == "matched":
            c["pkt"] = str(ROOT / "revisi_simulasi" / "pkt" / f"{proto}_{n}R_matched.pkt")
        else:
            c["pkt"] = str(ROOT / "simulation" / f"{proto}_{n}R.pkt")
        plan = ROOT / "simulation" / "plans" / f"{proto}_{n}R.plan.json"
        c["deg"] = degrees(plan)
        c["routers"] = [f"R{i}" for i in range(1, n + 1)]
        c["target"] = f"172.17.{n}.10"
        c["target_net"] = f"172.17.{n}.0"
        order.append(c)
    out = ROOT / "revisi_simulasi" / "data" / "run_schedule_seed42.json"
    out.write_text(json.dumps({"seed": SEED, "ping_count": PING_COUNT,
                               "reps": REPS, "cells": order}, indent=2), encoding="utf-8")
    with (ROOT / "revisi_simulasi" / "data" / "run_schedule_seed42.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["seq", "cell", "protocol", "scale_routers", "timer_mode", "reps", "run_order_base", "pkt"])
        for i, c in enumerate(order, 1):
            w.writerow([i, c["cell"], c["protocol"], c["scale"], c["timer_mode"], c["reps"],
                        c["run_order_base"], Path(c["pkt"]).name])
    print(f"{len(order)} sel, total trial = {base - 1}")
    for i, c in enumerate(order, 1):
        print(f"{i:2d} {c['cell']:20s} reps={c['reps']} run_order={c['run_order_base']} deg={list(c['deg'].values())}")


if __name__ == "__main__":
    main()
