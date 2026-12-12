"""Ubah ekspor mentah kampanye (raw_export.txt, dipisah '|') menjadi CSV analisis.

Format ekspor (satu baris per trial), dihasilkan oleh this.__csv(i) pada
revisi_simulasi/scripts/pt_runner_v3.js:

  kode|protocol|scale_routers|timer_mode|trial|run_order|seed_id|adjacency_time_s|
  convergence_time_s|failover_recovery_s|rtt_pre_ms|rtt_post_ms|packet_loss_pct|
  packet_loss_count|ping_sent|t_init_s|reset_clear_s|fs_available|failover_mechanism|
  rtt_pre_samples|rtt_post_samples|valid|route_after_fail

Keluaran:
  data/all_runs.csv                  seluruh trial, seluruh sel
  data/matched_timer_results.csv     kolom wajib Modul 1 (+ default timer sebagai pembanding)
  data/highres_packet_loss_rtt.csv   kolom wajib Modul 3
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

COLS = ["kode", "protocol", "scale_routers", "timer_mode", "trial", "run_order", "seed_id",
        "adjacency_time_s", "convergence_time_s", "failover_recovery_s", "rtt_pre_ms",
        "rtt_post_ms", "packet_loss_pct", "packet_loss_count", "ping_sent", "t_init_s",
        "reset_clear_s", "fs_available", "failover_mechanism", "rtt_pre_samples",
        "rtt_post_samples", "valid", "route_after_fail", "convergence_gap_s", "init_vs_conv_s",
        "first_timeout_after_s", "reply_after_timeout_s", "timeouts_observed",
        "router_loss_pct", "loss_combined_pct", "samples_combined", "fs_via_count",
        "rtt_delta_ms", "failover_recovery_router_s"]

NUM = ["scale_routers", "trial", "run_order", "seed_id", "adjacency_time_s", "convergence_time_s",
       "failover_recovery_s", "rtt_pre_ms", "rtt_post_ms", "packet_loss_pct",
       "packet_loss_count", "ping_sent", "t_init_s", "reset_clear_s", "convergence_gap_s",
       "init_vs_conv_s", "first_timeout_after_s", "reply_after_timeout_s", "timeouts_observed",
       "router_loss_pct", "loss_combined_pct", "samples_combined", "fs_via_count",
       "rtt_delta_ms", "failover_recovery_router_s"]


def num(v):
    v = (v or "").strip()
    if v == "" or v.lower() in ("null", "none", "undefined"):
        return ""
    try:
        return float(v) if "." in v else int(v)
    except ValueError:
        return v


def read_rows(name="raw_export.txt"):
    path = DATA / name
    rows = []
    lines = []
    if path.exists():
        lines += [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    for sub in sorted((DATA / "raw").glob("*.txt")):
        lines += [l for l in sub.read_text(encoding="utf-8").splitlines() if l.strip()]
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) < 21:
            continue
        rec = dict(zip(COLS, parts + [""] * (len(COLS) - len(parts))))
        for k in NUM:
            rec[k] = num(rec[k])
        for k in ("rtt_pre_samples", "rtt_post_samples"):
            rec[k + "_n"] = len([x for x in str(rec[k]).split("/") if x.strip()])
        rows.append(rec)
    rows.sort(key=lambda r: (r.get("run_order") or 0, r.get("trial") or 0))
    return rows


def main():
    rows = read_rows()
    if not rows:
        print("raw_export.txt kosong")
        return
    with (DATA / "all_runs.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS + ["rtt_pre_samples_n", "rtt_post_samples_n"])
        w.writeheader()
        for r in rows:
            w.writerow(r)

    m1 = ["run_order", "scale_routers", "protocol", "timer_mode", "adjacency_time_s",
          "convergence_time_s", "failover_recovery_s", "rtt_pre_ms", "rtt_post_ms",
          "seed_id", "trial", "kode", "valid"]
    with (DATA / "matched_timer_results.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=m1, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)

    m3 = ["kode", "protocol", "scale_routers", "timer_mode", "trial", "run_order",
          "ping_sent", "packet_loss_count", "packet_loss_pct", "rtt_pre_ms", "rtt_post_ms",
          "rtt_pre_samples", "rtt_post_samples", "failover_recovery_s", "failover_mechanism"]
    with (DATA / "highres_packet_loss_rtt.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=m3, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)

    from collections import Counter
    c = Counter((r["protocol"], r["scale_routers"], r["timer_mode"]) for r in rows)
    print(f"{len(rows)} trial -> all_runs.csv, matched_timer_results.csv, highres_packet_loss_rtt.csv")
    for k in sorted(c, key=lambda x: (str(x[0]), x[1], str(x[2]))):
        print(k, c[k])


if __name__ == "__main__":
    main()
