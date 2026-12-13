"""Analisis statistik + grafik 300 DPI untuk dataset revisi Fase A.

Input  : revisi_simulasi/data/all_runs.csv, debug_timeline_summary.csv,
         extended_scale_20R_24R.csv (opsional)
Output : data/statistical_summary_revisi.json, .md
         figures/fig_timer_comparison.png, fig_packet_loss_highres.png,
                 fig_rtt_analysis.png, fig_debug_timeline.png

Kebijakan statistik (menjawab R1/R2):
  * sel deterministik (SD = 0,00)  -> HANYA deskriptif: Delta mutlak, min, maks,
    median, IQR. TIDAK ada uji-t/Cohen's d.
  * sel stokastik (SD > 0)         -> Welch t-test + Mann-Whitney U + CI95
    perbedaan rata-rata, dengan koreksi Holm-Bonferroni per keluarga hipotesis.
"""
import csv
import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIG = ROOT / "figures"

METRICS = [
    ("adjacency_time_s", "Waktu pembentukan adjacency (s)"),
    ("convergence_time_s", "Waktu instalasi rute / konvergensi (s)"),
    ("t_init_s", "Konvergensi awal terdeteksi ICMP (s)"),
    ("failover_recovery_s", "Pemulihan kegagalan tautan (s)"),
    ("packet_loss_pct", "Packet loss (%)"),
    ("rtt_pre_ms", "RTT pra-gangguan (ms)"),
    ("rtt_post_ms", "RTT pasca-gangguan (ms)"),
]
HYPO = {
    "H1": ("Waktu konvergensi awal OSPF dan EIGRP berbeda", "convergence_time_s"),
    "H2": ("EIGRP memulihkan kegagalan tautan lebih cepat daripada OSPF", "failover_recovery_s"),
    "H3": ("Packet loss OSPF dan EIGRP berbeda selama failover", "packet_loss_pct"),
    "H4": ("RTT berubah setelah failover dan berbeda antarprotokol", "rtt_delta_ms"),
}


def fnum(v):
    try:
        if v in ("", None):
            return None
        return float(v)
    except (TypeError, ValueError):
        return None


def load(path):
    rows = []
    with Path(path).open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if str(r.get("valid", "")).lower() not in ("true", "1"):
                continue
            for k in ("adjacency_time_s", "convergence_time_s", "failover_recovery_s",
                      "rtt_pre_ms", "rtt_post_ms", "packet_loss_pct", "t_init_s",
                      "packet_loss_count", "ping_sent"):
                r[k] = fnum(r.get(k))
            if r["rtt_pre_ms"] is not None and r["rtt_post_ms"] is not None:
                r["rtt_delta_ms"] = round(r["rtt_post_ms"] - r["rtt_pre_ms"], 2)
            rows.append(r)
    return rows


def desc(vals):
    a = np.array([v for v in vals if v is not None], dtype=float)
    if a.size == 0:
        return None
    q1, q3 = np.percentile(a, [25, 75])
    sd = float(np.std(a, ddof=1)) if a.size > 1 else 0.0
    return {"n": int(a.size), "mean": round(float(np.mean(a)), 2),
            "sd": round(sd, 2), "median": round(float(np.median(a)), 2),
            "min": round(float(a.min()), 2), "max": round(float(a.max()), 2),
            "q1": round(float(q1), 2), "q3": round(float(q3), 2),
            "iqr": round(float(q3 - q1), 2), "deterministic": sd == 0.0,
            "values": [round(float(x), 2) for x in a]}


def welch_ci(a, b):
    from scipy import stats
    a, b = np.asarray(a, float), np.asarray(b, float)
    va, vb = a.var(ddof=1), b.var(ddof=1)
    na, nb = a.size, b.size
    se = math.sqrt(va / na + vb / nb)
    diff = a.mean() - b.mean()
    if se == 0:
        return diff, se, None, None
    df = (va / na + vb / nb) ** 2 / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
    tcrit = stats.t.ppf(0.975, df)
    return diff, se, diff - tcrit * se, diff + tcrit * se


def holm(pvals):
    """Holm-Bonferroni: kembalikan p-adjusted dengan urutan asli."""
    idx = sorted(range(len(pvals)), key=lambda i: pvals[i])
    m = len(pvals)
    adj = [None] * m
    prev = 0.0
    for rank, i in enumerate(idx):
        val = (m - rank) * pvals[i]
        val = min(1.0, max(prev, val))
        adj[i] = val
        prev = val
    return adj


def compare(a_rows, b_rows, key):
    """Bandingkan dua kelompok pada satu metrik; deskriptif bila deterministik."""
    a = [r[key] for r in a_rows if r.get(key) is not None]
    b = [r[key] for r in b_rows if r.get(key) is not None]
    if not a or not b:
        return None
    da, db = desc(a), desc(b)
    out = {"group_a": da, "group_b": db,
           "delta_mean": round(da["mean"] - db["mean"], 2),
           "delta_median": round(da["median"] - db["median"], 2),
           "deterministic": bool(da["deterministic"] and db["deterministic"])}
    if out["deterministic"] or len(a) < 2 or len(b) < 2:
        out["test"] = "deskriptif (varians nol / n < 2)"
        return out
    from scipy import stats
    t, p = stats.ttest_ind(a, b, equal_var=False)
    try:
        u, pu = stats.mannwhitneyu(a, b, alternative="two-sided")
    except ValueError:
        u, pu = None, None
    diff, se, lo, hi = welch_ci(a, b)
    out.update({"test": "Welch t-test + Mann-Whitney U",
                "t": round(float(t), 3) if t == t else None,
                "p": round(float(p), 5) if p == p else None,
                "mannwhitney_u": round(float(u), 2) if u is not None else None,
                "p_mannwhitney": round(float(pu), 5) if pu is not None and pu == pu else None,
                "diff_mean": round(float(diff), 2), "se": round(float(se), 3),
                "ci95_low": None if lo is None else round(float(lo), 2),
                "ci95_high": None if hi is None else round(float(hi), 2)})
    return out


def verdict(family):
    """Putusan hipotesis: sel deterministik berselisih nol dihitung sebagai bukti
    deskriptif, sel stokastik memakai p Holm-Bonferroni."""
    def supported(f):
        if f.get("deterministic"):
            return abs(f["delta_mean"]) > 0          # varians nol + selisih nol = tidak ada efek
        return f.get("p_adj") is not None and f["p_adj"] < 0.05

    if not family:
        return "Tidak dapat dievaluasi", "tidak ada data"
    sup = [f for f in family if supported(f)]
    det_sup = [f for f in sup if f.get("deterministic")]
    stoch_sup = [f for f in sup if not f.get("deterministic")]
    if any(f["deterministic"] and abs(f["delta_mean"]) == 0 for f in family) and not det_sup and not stoch_sup:
        return ("Ditolak (deterministik)",
                "seluruh sel varians nol dan selisih rata-rata nol: tidak ada perbedaan terukur")
    why = (f"{len(sup)}/{len(family)} perbandingan mendukung "
           f"({len(det_sup)} deterministik SD=0, {len(stoch_sup)} signifikan Holm-Bonferroni)")
    if len(sup) == len(family):
        return "Didukung", why
    if sup:
        return "Didukung Sebagian", why
    return "Ditolak", "tidak ada perbandingan yang mendukung setelah koreksi Holm-Bonferroni"


def main():
    DATA.mkdir(exist_ok=True)
    FIG.mkdir(exist_ok=True)
    rows = load(DATA / "all_runs.csv")
    if not rows:
        print("all_runs.csv kosong / belum ada data")
        return
    cells = defaultdict(list)
    for r in rows:
        cells[(r["protocol"], int(r["scale_routers"]), r["timer_mode"])].append(r)

    summary = {"generated": datetime.now(timezone.utc).isoformat(),
               "dataset": str(DATA / "all_runs.csv"), "n_trials": len(rows),
               "scales": sorted({int(r["scale_routers"]) for r in rows}),
               "protocols": sorted({r["protocol"] for r in rows}),
               "timer_modes": sorted({r["timer_mode"] for r in rows}),
               "descriptive": {}, "hypotheses": {}, "timer_effect": {}}

    for key in sorted(cells, key=lambda k: (k[2], k[0], k[1])):
        label = f"{key[0]}-{key[1]}R-{key[2]}"
        summary["descriptive"][label] = {
            "protocol": key[0], "scale_routers": key[1], "timer_mode": key[2],
            "n_trials": len(cells[key]),
            "run_order": sorted(r["run_order"] for r in cells[key] if r.get("run_order")),
            "metrics": {m: desc([r[m] for r in cells[key]]) for m, _ in METRICS},
            "rtt_delta": desc([r.get("rtt_delta_ms") for r in cells[key]]),
            "rtt_delta_up": sum(1 for r in cells[key] if (r.get("rtt_delta_ms") or 0) > 0),
            "failover_mechanism": sorted({r.get("failover_mechanism", "") for r in cells[key]}),
        }

    # ---- hipotesis: OSPF vs EIGRP per (mode, skala)
    for h, (label, metric) in HYPO.items():
        family = []
        for mode in ("default", "matched"):
            for n in summary["scales"]:
                a = cells.get(("OSPF", n, mode))
                b = cells.get(("EIGRP", n, mode))
                if not a or not b:
                    continue
                cmp = compare(a, b, metric)
                if cmp is None:
                    continue
                cmp.update({"hypothesis": h, "metric": metric, "timer_mode": mode, "scale_routers": n,
                            "comparison": f"OSPF-{n}R-{mode} vs EIGRP-{n}R-{mode}"})
                family.append(cmp)
        ps = [f["p"] for f in family if f.get("p") is not None]
        if ps:
            adj = holm(ps)
            it = iter(adj)
            for f in family:
                if f.get("p") is not None:
                    f["p_adj"] = round(float(next(it)), 5)
        decision, why = verdict(family)
        summary["hypotheses"][h] = {"statement": label, "metric": metric,
                                    "decision": decision, "rationale": why, "family": family}

    # ---- efek timer: matched vs default dalam protokol yang sama
    for proto in summary["protocols"]:
        for n in summary["scales"]:
            d = cells.get((proto, n, "default"))
            m = cells.get((proto, n, "matched"))
            if not d or not m:
                continue
            for metric in ("t_init_s", "failover_recovery_s", "packet_loss_pct", "adjacency_time_s"):
                cmp = compare(m, d, metric)
                if cmp:
                    cmp["comparison"] = f"{proto}-{n}R matched vs default"
                    summary["timer_effect"][f"{proto}-{n}R-{metric}"] = cmp

    (DATA / "statistical_summary_revisi.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (DATA / "statistical_summary_revisi.md").write_text(render_md(summary), encoding="utf-8")
    print(f"statistik: {len(rows)} trial, {len(summary['hypotheses'])} hipotesis -> statistical_summary_revisi.json/.md")
    make_figures(summary, rows)
    for h, v in summary["hypotheses"].items():
        print(h, v["decision"], "|", v["rationale"])


def render_md(s):
    L = ["# Ringkasan Statistik Revisi Fase A", "",
         f"- Dibuat: {s['generated']}", f"- Trial valid: {s['n_trials']}",
         f"- Skala: {', '.join(str(x) + 'R' for x in s['scales'])}",
         f"- Kondisi timer: {', '.join(s['timer_modes'])}", "",
         "## 1. Statistik deskriptif per sel", "",
         "| Sel | n | adjacency (s) | konvergensi (s) | t_init (s) | failover (s) | loss (%) | RTT pra (ms) | RTT pasca (ms) |",
         "|---|--:|---|---|---|---|---|---|---|"]
    def cell(x):
        if not x:
            return "–"
        return f"{x['mean']} ± {x['sd']}" + (" **(det.)**" if x["deterministic"] else "")
    for label, c in s["descriptive"].items():
        m = c["metrics"]
        L.append(f"| {label} | {c['n_trials']} | {cell(m['adjacency_time_s'])} | {cell(m['convergence_time_s'])} | "
                 f"{cell(m['t_init_s'])} | {cell(m['failover_recovery_s'])} | {cell(m['packet_loss_pct'])} | "
                 f"{cell(m['rtt_pre_ms'])} | {cell(m['rtt_post_ms'])} |")
    L += ["", "**det.** = SD = 0,00 → dilaporkan deskriptif (tanpa uji-t / Cohen's d).", "",
          "## 2. Putusan hipotesis (Holm-Bonferroni, α = 0,05)", "",
          "| H | Pernyataan | Putusan | Dasar |", "|---|---|---|---|"]
    for h, v in s["hypotheses"].items():
        L.append(f"| **{h}** | {v['statement']} | **{v['decision']}** | {v['rationale']} |")
    L += ["", "### Rincian uji per hipotesis", ""]
    for h, v in s["hypotheses"].items():
        L += [f"**{h}** — metrik `{v['metric']}`", "",
              "| Perbandingan | Δ mean | CI95 Δ | t | p | p (Holm) | U | p (MW) | Uji |",
              "|---|--:|---|---|--:|--:|--:|--:|---|"]
        for f in v["family"]:
            ci = f"({f.get('ci95_low')}, {f.get('ci95_high')})" if f.get("ci95_low") is not None else "–"
            L.append(f"| {f['comparison']} | {f['delta_mean']} | {ci} | {f.get('t', '–')} | {f.get('p', '–')} | "
                     f"{f.get('p_adj', '–')} | {f.get('mannwhitney_u', '–')} | {f.get('p_mannwhitney', '–')} | {f['test']} |")
        L.append("")
    L += ["## 3. Efek timer (matched vs default, protokol sama)", "",
          "| Perbandingan | Δ mean (matched − default) | Uji | p | p (Holm-lokal) |",
          "|---|--:|---|--:|--:|"]
    fam = list(s["timer_effect"].items())
    ps = [c["p"] for _, c in fam if c.get("p") is not None]
    if ps:
        for (k, c), pa in zip([(k, c) for k, c in fam if c.get("p") is not None], holm(ps)):
            c["p_adj_local"] = round(float(pa), 5)
    for k, c in fam:
        L.append(f"| {c['comparison']} `{k.split('-')[-1]}` | {c['delta_mean']} | {c['test']} | "
                 f"{c.get('p', '–')} | {c.get('p_adj_local', '–')} |")
    return "\n".join(L) + "\n"


# --------------------------------------------------------------------- grafik
def make_figures(summary, rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # Ukuran dirancang untuk lebar kolom JTIK (8,4 cm = 3,3 in) agar teks tetap
    # terbaca saat dicetak: figure 3,5 in dengan font 7 pt -> skala 0,94.
    plt.rcParams.update({"font.size": 7, "axes.grid": True, "grid.alpha": 0.3,
                         "axes.titlesize": 7.5, "axes.labelsize": 7,
                         "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
                         "legend.fontsize": 6, "figure.dpi": 300, "savefig.dpi": 300})
    scales = summary["scales"]
    colors = {"OSPF": "#c0392b", "EIGRP": "#1f618d"}
    hatches = {"default": "", "matched": "//"}

    # 1. timer comparison: konvergensi awal + failover, default vs matched
    fig, axes = plt.subplots(2, 1, figsize=(3.5, 3.9))
    for ax, metric, title in zip(axes, ("t_init_s", "failover_recovery_s"),
                                 ("(a) Waktu konvergensi awal", "(b) Waktu pemulihan link failure")):
        x = np.arange(len(scales))
        w = 0.2
        for i, (proto, mode) in enumerate([("OSPF", "default"), ("OSPF", "matched"),
                                           ("EIGRP", "default"), ("EIGRP", "matched")]):
            vals, errs = [], []
            for n in scales:
                d = summary["descriptive"].get(f"{proto}-{n}R-{mode}")
                m = d["metrics"][metric] if d else None
                vals.append(m["mean"] if m else 0)
                errs.append(m["sd"] if m else 0)
            if not any(vals):
                continue
            ax.bar(x + (i - 1.5) * w, vals, w, yerr=errs, capsize=2,
                   color=colors[proto], hatch=hatches[mode], edgecolor="black", linewidth=0.4,
                   label=f"{proto} {'default' if mode == 'default' else 'matched'}", alpha=0.9)
        ax.set_xticks(x, [f"{n}R" for n in scales])
        ax.set_ylabel("detik")
        ax.title.set_text("(b) Waktu pemulihan link failure" if "pemulihan" in title else "(a) Waktu konvergensi awal")
    axes[1].legend(fontsize=5.6, ncol=2, loc="upper left")
    axes[0].set_title("(a) Waktu instalasi rute (konvergensi awal)")
    fig.tight_layout()
    fig.savefig(FIG / "fig_timer_comparison.png", bbox_inches="tight")
    plt.close(fig)

    # 2. packet loss resolusi tinggi
    fig, ax = plt.subplots(figsize=(3.5, 2.6))
    x = np.arange(len(scales))
    w = 0.2
    for i, (proto, mode) in enumerate([("OSPF", "default"), ("OSPF", "matched"),
                                       ("EIGRP", "default"), ("EIGRP", "matched")]):
        vals = []
        for n in scales:
            d = summary["descriptive"].get(f"{proto}-{n}R-{mode}")
            m = d["metrics"]["packet_loss_pct"] if d else None
            vals.append(m["mean"] if m else 0)
        bars = ax.bar(x + (i - 1.5) * w, vals, w, color=colors[proto], hatch=hatches[mode],
                      edgecolor="black", linewidth=0.4, alpha=0.9,
                      label=f"{proto} {'default' if mode == 'default' else 'matched'}")
        for b, v in zip(bars, vals):
            if v:
                ax.annotate(f"{v:.2f}", (b.get_x() + b.get_width() / 2, v), ha="center",
                            va="bottom", fontsize=5, rotation=90)
    ax.set_xticks(x, [f"{n}R" for n in scales])
    ax.set_ylabel("packet loss (%)")
    ax.set_title("Packet loss per sel (stream 60 paket, anotasi 2 desimal)")
    ax.legend(fontsize=5.4, ncol=2, loc="upper center")
    fig.tight_layout()
    fig.savefig(FIG / "fig_packet_loss_highres.png", bbox_inches="tight")
    plt.close(fig)

    # 3. distribusi RTT pra vs pasca
    fig, ax = plt.subplots(figsize=(3.5, 2.6))
    labels, pre, post = [], [], []
    for proto in ("OSPF", "EIGRP"):
        for n in scales:
            for mode in ("default", "matched"):
                d = summary["descriptive"].get(f"{proto}-{n}R-{mode}")
                if not d:
                    continue
                mp, mq = d["metrics"]["rtt_pre_ms"], d["metrics"]["rtt_post_ms"]
                if not mp or not mq:
                    continue
                labels.append(f"{n}R" if (proto == "OSPF" and mode == "default") else "")
                pre.append((mp["mean"], mp["sd"]))
                post.append((mq["mean"], mq["sd"]))
    if labels:
        x = np.arange(len(labels))
        ax.bar(x - 0.2, [p[0] for p in pre], 0.4, yerr=[p[1] for p in pre], capsize=2,
               label="pra-gangguan", color="#7fb3d5", edgecolor="black", linewidth=0.4)
        ax.bar(x + 0.2, [p[0] for p in post], 0.4, yerr=[p[1] for p in post], capsize=2,
               label="pasca-failover", color="#e59866", edgecolor="black", linewidth=0.4)
        ax.set_xticks(x, labels, fontsize=4.4)
        ax.set_ylabel("RTT (ms)")
        ax.legend(fontsize=6, loc="upper left")
    ax.set_title("RTT pra- dan pasca-gangguan (10 paket, ARP warm-up)")
    fig.tight_layout()
    fig.savefig(FIG / "fig_rtt_analysis.png", bbox_inches="tight")
    plt.close(fig)

    # 4. timeline debug (bila tersedia)
    tl = DATA / "debug_timeline_summary.csv"
    if tl.exists():
        make_timeline(tl, plt)


def make_timeline(path, plt):
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    if not rows:
        return
    kinds = ["link_down", "neighbor_or_fsm", "spf_or_query", "rib_update", "first_reply"]
    group = defaultdict(dict)
    for r in rows:
        if not r.get("ms_from_link_down"):
            continue
        group[(r["protocol"], r["scale_routers"], r["timer_mode"])].setdefault(r["event_kind"], []).append(
            float(r["ms_from_link_down"]))
    fig, ax = plt.subplots(figsize=(3.5, 2.4))
    for i, (k, ev) in enumerate(sorted(group.items())):
        for j, kind in enumerate(kinds):
            if kind not in ev:
                continue
            ax.barh(i, max(np.median(ev[kind]), 0.1), left=0, height=0.28,
                    color=plt.cm.viridis(j / (len(kinds) - 1)), alpha=0.85)
            ax.plot(np.median(ev[kind]), i, "|", color="black", markersize=8)
            ax.annotate(f"{np.median(ev[kind]):.0f}", (np.median(ev[kind]), i + 0.20),
                        fontsize=5, ha="center")
    ax.set_yticks(range(len(group)),
                  [f"{p}-{n}R-{m}" for (p, n, m) in sorted(group)], fontsize=5.4)
    ax.set_xlabel("ms sejak carrier-down (stempel waktu debug)")
    ax.set_title("Kronologi: deteksi → SPF/DUAL → RIB → paket pulih")
    fig.tight_layout()
    fig.savefig(FIG / "fig_debug_timeline.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
