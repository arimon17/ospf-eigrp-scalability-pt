"""Catat hasil uji ekstensi skala 20R & 24R (Modul 4).

Berkas ini berisi FAKTA TERUKUR dari sesi MCP 13 Des 2026, bukan simulasi
ulang: hasil pt_validate_plan / pt_live_deploy dan pemeriksaan RIB setelah
deploy. Metrik konvergensi/failover pada 20R/24R TIDAK diklaim karena
konfigurasi routing dari plan belum terpasang penuh (lihat kolom catatan).
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "extended_scale_20R_24R.csv"

ROWS = [
    {"scale_routers": 20, "protocol": "OSPF", "plan": "simulation/plans/OSPF_20R.plan.json",
     "plan_valid": True, "deploy_seconds": 2, "devices_verified": "24/24",
     "links_verified": "32/32", "commands_sent": 120,
     "adjacency_check": "R1 tanpa neighbor OSPF setelah deploy",
     "convergence_time_s": "", "failover_recovery_s": "", "packet_loss_pct": "",
     "status": "topologi terbangun & terverifikasi; konfigurasi routing dari plan belum lengkap",
     "notes": "plan dibuat oleh revisi_simulasi/scripts/build_extended_plans.py (ladder m=10; 9 top + 10 rung + 9 bottom)"},
    {"scale_routers": 24, "protocol": "OSPF", "plan": "simulation/plans/OSPF_24R.plan.json",
     "plan_valid": True, "deploy_seconds": 7, "devices_verified": "28/28",
     "links_verified": "38/38", "commands_sent": 142,
     "adjacency_check": "tidak diuji (uji 20R menunjukkan config routing belum lengkap)",
     "convergence_time_s": "", "failover_recovery_s": "", "packet_loss_pct": "",
     "status": "topologi terbangun & terverifikasi; uji protokol tidak dijalankan",
     "notes": "ladder m=12; 11 top + 12 rung + 11 bottom; simulator tetap responsif (7 s untuk 28 perangkat)"},
    {"scale_routers": 20, "protocol": "EIGRP", "plan": "simulation/plans/EIGRP_20R.plan.json",
     "plan_valid": True, "deploy_seconds": "", "devices_verified": "", "links_verified": "",
     "commands_sent": "", "adjacency_check": "-", "convergence_time_s": "",
     "failover_recovery_s": "", "packet_loss_pct": "",
     "status": "plan siap (valid) tetapi tidak dideploy pada sesi ini",
     "notes": "dibatasi anggaran waktu sesi; plan & skrip pembangun tersedia untuk replikasi"},
    {"scale_routers": 24, "protocol": "EIGRP", "plan": "simulation/plans/EIGRP_24R.plan.json",
     "plan_valid": True, "deploy_seconds": "", "devices_verified": "", "links_verified": "",
     "commands_sent": "", "adjacency_check": "-", "convergence_time_s": "",
     "failover_recovery_s": "", "packet_loss_pct": "",
     "status": "plan siap (valid) tetapi tidak dideploy pada sesi ini",
     "notes": "dibatasi anggaran waktu sesi"},
]

FIELDS = ["scale_routers", "protocol", "plan", "plan_valid", "deploy_seconds",
          "devices_verified", "links_verified", "commands_sent", "adjacency_check",
          "convergence_time_s", "failover_recovery_s", "packet_loss_pct", "status", "notes"]

with OUT.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    for r in ROWS:
        w.writerow(r)
print(f"{len(ROWS)} baris -> {OUT}")
