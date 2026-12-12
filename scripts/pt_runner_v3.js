// pt_runner_v3.js — kernel kampanye revisi Fase A (Packet Tracer 9, Script Engine ES5)
// Diinjeksi SEKALI per sesi PT (objek `this` bertahan meski proyek .pkt diganti).
// API: __prime(nama[]) __setTimers(proto,h,d) __reset() __runCell(CFG) __runDbg(CFG)
//      __info() __rec(i) __dbg(f,r,l) __stop()
try {
  var G = this;
  function D(n) { return ipc.network().getDevice(n); }
  function C(n) { return D(n).getCommandLine(); }
  function X(n, c) { return C(n).enterCommand(c); }
  function O(n) { return C(n).getOutput(); }
  function NO() { return Date.now(); }
  function r1(x) { return Math.round(x * 10) / 10; }
  function r2(x) { return Math.round(x * 100) / 100; }
  function SIF(r) {
    var a = [], p = D(r).getPorts();
    for (var i = 0; i < p.length; i++) {
      if (p[i].indexOf("Serial") !== 0) continue;
      try { if (D(r).getPort(p[i]).getLink()) a.push(p[i]); } catch (e) {}
    }
    return a;
  }
  function HN(n, net) {
    try {
      var t = D(n).getProcess("RoutingProcess").getRoutingTable();
      for (var i = 0; i < t.routingNetworks.length; i++) {
        var x = t.routingNetworks[i];
        if (x.network === net) {
          for (var j = 0; j < x.routingEntries.length; j++) {
            var ty = x.routingEntries[j].typeOfProtocol;
            if (ty !== 67 && ty !== 76) return true;
          }
        }
      }
      return false;
    } catch (e) { return false; }
  }
  function ALL(ns, net) { for (var i = 0; i < ns.length; i++) if (!HN(ns[i], net)) return false; return true; }
  function tail(n, key) {
    var t = "";
    try { t = O(n); } catch (e) {}
    var k = t.lastIndexOf(key);
    return k < 0 ? "" : t.slice(k);
  }
  function neigh(r, proto) {
    var t = tail(r, proto === "OSPF" ? "show ip ospf neighbor" : "show ip eigrp neighbors");
    if (proto === "OSPF") { var m = t.match(/FULL/g); return m ? m.length : 0; }
    var p = t.split("\n"), c = 0;
    for (var i = 0; i < p.length; i++) if (/^\s*\d+\s+\d+\.\d+\.\d+\.\d+/.test(p[i])) c++;
    return c;
  }
  function RT(t, lim) {
    var a = [], p = t.split("\n");
    for (var i = 0; i < p.length; i++) {
      if (p[i].indexOf("Reply from") === 0) {
        var k = p[i].indexOf("time=");
        if (k < 0) k = p[i].indexOf("time<");
        if (k >= 0) { var m = p[i].slice(k).match(/[0-9]+/); if (m) { a.push(parseInt(m[0])); if (lim && a.length >= lim) break; } }
      }
    }
    return a;
  }
  function ME(a) { if (!a.length) return null; var s = 0; for (var i = 0; i < a.length; i++) s += a[i]; return r2(s / a.length); }
  function PS(t) {
    var s = t.lastIndexOf("Ping statistics"), g = s > -1 ? t.slice(s, s + 240) : t.slice(-240);
    var m = g.match(/Sent\s*=\s*(\d+),\s*Received\s*=\s*(\d+),\s*Lost\s*=\s*(\d+)/);
    return m ? { s: parseInt(m[1]), r: parseInt(m[2]), l: parseInt(m[3]), line: g.replace(/[\r\n]+/g, " ").slice(0, 180) }
             : { s: null, r: null, l: null, line: "" };
  }

  G.__camp = G.__camp || { cell: "", st: "idle", tr: [], db: [] };
  G.__reset = function () { G.__camp = { cell: "", st: "idle", tr: [], db: [] }; return "reset"; };
  G.__stop = function () { G.__camp.st = "done"; return "stopped"; };

  G.__prime = function (names) {
    for (var i = 0; i < names.length; i++) { X(names[i], "no"); X(names[i], ""); X(names[i], "enable"); }
    return "primed " + names.length;
  };
  G.__setTimers = function (proto, h, d, names) {
    var ap = 0;
    for (var i = 0; i < names.length; i++) {
      var p = D(names[i]).getPorts();
      X(names[i], "enable"); X(names[i], "configure terminal");
      for (var j = 0; j < p.length; j++) {
        if (p[j].indexOf("Serial") !== 0) continue;
        X(names[i], "interface " + p[j]);
        if (proto === "OSPF") { X(names[i], " ip ospf hello-interval " + h); X(names[i], " ip ospf dead-interval " + d); }
        else { X(names[i], " ip hello-interval eigrp 100 " + h); X(names[i], " ip hold-time eigrp 100 " + d); }
        X(names[i], " exit"); ap++;
      }
      X(names[i], "end"); X(names[i], "write memory");
    }
    return "timers " + proto + " " + h + "/" + d + " -> " + ap + " iface / " + names.length + " router";
  };

  // ---------------------------------------------------------------- kampanye
  G.__runCell = function (F) {
    var K = G.__camp;
    if (K.cell !== F.cell) { K.cell = F.cell; K.tr = []; K.st = "idle"; }
    if (K.st === "running" || K.st === "done") return "busy:" + K.st;
    var T = null, IF = {};

    function qneigh() {
      var q = F.proto === "OSPF" ? "show ip ospf neighbor" : "show ip eigrp neighbors";
      for (var i = 0; i < F.routers.length; i++) X(F.routers[i], q);
    }
    function resetAll() {
      for (var i = 0; i < F.routers.length; i++) {
        var r = F.routers[i];
        X(r, "enable"); X(r, "configure terminal");
        for (var j = 0; j < IF[r].length; j++) { X(r, "interface " + IF[r][j]); X(r, "shutdown"); }
        X(r, "end");
      }
    }
    function upAll() {
      for (var i = 0; i < F.routers.length; i++) {
        var r = F.routers[i];
        X(r, "enable"); X(r, "configure terminal");
        for (var j = 0; j < IF[r].length; j++) { X(r, "interface " + IF[r][j]); X(r, "no shutdown"); }
        X(r, "end");
      }
    }
    function finish(note) {
      if (T.done) return;
      T.done = true;
      T.rec.notes = note || T.rec.notes || "";
      T.rec.valid = !!(T.rec.t_init_s !== null && T.rec.failover_recovery_s !== null && T.rec.packet_loss_pct !== null);
      K.tr.push(T.rec); T.phase = "cool"; T.tc = NO();
      setTimeout(tick, 400);
    }
    function startTrial() {
      if (K.tr.length >= F.reps) { K.st = "done"; return; }
      var k = K.tr.length + 1;
      T = { phase: "clear", done: false, probes: 0 };
      T.rec = { kode: F.cell + "-T0" + k, protocol: F.proto, scale_routers: F.scale,
                timer_mode: F.timer_mode, trial: k, run_order: F.run_order_base + k - 1,
                seed_id: F.seed_id, timestamp_start: new Date().toISOString() };
      IF = {};
      for (var i = 0; i < F.routers.length; i++) IF[F.routers[i]] = SIF(F.routers[i]);
      resetAll();
      T.tReset = NO();
      setTimeout(tick, 1000);
    }

    function tick() {
      if (!T) { startTrial(); return; }
      if (T.done) {
        if (T.phase === "cool") {
          if (NO() - T.tc > F.cooldownS * 1000) startTrial(); else setTimeout(tick, 500);
        }
        return;
      }
      var P = T.phase, rec = T.rec;
      if (P === "clear") {
        if (!ALL(F.routers, F.targetNet) || NO() - T.tReset > 90000) {
          rec.reset_clear_s = r1((NO() - T.tReset) / 1000);
          upAll(); T.t0 = NO(); T.phase = "adj"; setTimeout(tick, 700); return;
        }
        setTimeout(tick, 1200); return;
      }
      if (P === "adj") {
        var ok = 0;
        for (var i = 0; i < F.routers.length; i++) {
          var need = F.deg[F.routers[i]], have = neigh(F.routers[i], F.proto);
          if (have >= need) ok++;
        }
        if (ok >= F.routers.length || NO() - T.t0 > 120000) {
          rec.adjacency_time_s = r1((NO() - T.t0) / 1000);
          rec.adjacency_complete = (ok >= F.routers.length);
          T.phase = "conv"; setTimeout(tick, 400); return;
        }
        qneigh(); setTimeout(tick, 1100); return;
      }
      if (P === "conv") {
        if (ALL(F.routers, F.targetNet)) {
          rec.convergence_time_s = r1((NO() - T.t0) / 1000);
          rec.convergence_gap_s = r1(rec.convergence_time_s - (rec.adjacency_time_s || 0));
          T.phase = "probe"; T.marker = O("PC-S").length;
          X("PC-S", "ping " + F.target + " -n 1"); T.tp = NO(); setTimeout(tick, 350); return;
        }
        if (NO() - T.t0 > 180000) { rec.notes = "convergence timeout"; finish(); return; }
        setTimeout(tick, 500); return;
      }
      if (P === "probe") {
        var tx = O("PC-S").slice(T.marker);
        if (tx.indexOf("Reply from") > -1) {
          rec.t_init_s = r1((NO() - T.t0) / 1000);
          rec.init_vs_conv_s = r1(rec.t_init_s - (rec.convergence_time_s || 0));
          rec.init_probes = T.probes + 1;
          T.phase = "warm"; T.marker = O("PC-S").length;
          X("PC-S", "ping " + F.target + " -n 4"); T.tp = NO(); setTimeout(tick, 500); return;
        }
        if (NO() - T.tp > 1600) {
          T.probes++;
          if (T.probes > 120) { rec.notes = "no ICMP reply"; finish(); return; }
          T.marker = O("PC-S").length; X("PC-S", "ping " + F.target + " -n 1"); T.tp = NO();
        }
        setTimeout(tick, 400); return;
      }
      if (P === "warm") {           // buang 4 paket ARP warm-up
        if (NO() - T.tp > 6000) {
          T.phase = "pre"; T.marker = O("PC-S").length;
          X("PC-S", "ping " + F.target + " -n 10"); T.tp = NO();
        }
        setTimeout(tick, 500); return;
      }
      if (P === "pre") {
        if (NO() - T.tp > 11500) {
          rec.rtt_pre_samples = RT(O("PC-S").slice(T.marker), 10);
          rec.rtt_pre_ms = ME(rec.rtt_pre_samples);
          rec.fs_available = null;
          if (F.proto === "EIGRP") {
            X(F.lpriDev, "enable"); X(F.lpriDev, "show ip eigrp topology");
            var t2 = tail(F.lpriDev, "show ip eigrp topology");
            rec.fs_available = (t2.indexOf("Feasible successor") > -1);
          }
          X(F.lpriDev, "enable"); X(F.lpriDev, "configure terminal");
          X(F.lpriDev, "interface " + F.lpriIf);
          rec.link_down_at = new Date().toISOString();
          T.tFail = NO(); X(F.lpriDev, "shutdown"); X(F.lpriDev, "end");
          T.markerF = O("PC-S").length; T.markerR = O(F.lpriDev).length;
          X("PC-S", "ping " + F.target + " -n " + F.pingCount);
          X(F.lpriDev, "ping " + F.target + " -n " + F.pingCount);
          T.tStream = NO(); T.f1 = null; T.f2 = null;
          T.phase = "stream"; setTimeout(tick, 400);
        }
        setTimeout(tick, 500); return;
      }
      if (P === "stream") {
        var a = "", b = "";
        try { a = O("PC-S").slice(T.markerF); } catch (e) {}
        try { b = O(F.lpriDev).slice(T.markerR); } catch (e) {}
        if (T.f1 === null && a.indexOf("Reply from") > -1) { T.f1 = NO(); rec.failover_recovery_s = r1((T.f1 - T.tFail) / 1000); rec.first_reply_at = new Date().toISOString(); }
        if (T.f2 === null && b.indexOf("Reply from") > -1) { T.f2 = NO(); rec.failover_recovery_router_s = r1((T.f2 - T.tFail) / 1000); }
        var doneA = a.indexOf("Ping statistics") > -1, doneB = b.indexOf("Ping statistics") > -1;
        if ((doneA && doneB) || NO() - T.tStream > F.pingCount * 1100 + 15000) {
          var s1 = PS(a), s2 = PS(b);
          rec.ping_sent = s1.s; rec.ping_received = s1.r; rec.packet_loss_count = s1.l;
          rec.packet_loss_pct = (s1.s && s1.l !== null) ? r2(s1.l / s1.s * 100) : null;
          rec.ping_summary = s1.line;
          rec.router_sent = s2.s; rec.router_lost = s2.l;
          rec.router_loss_pct = (s2.s && s2.l !== null) ? r2(s2.l / s2.s * 100) : null;
          if (s1.s && s2.s && s1.l !== null && s2.l !== null) {
            rec.samples_combined = s1.s + s2.s;
            rec.loss_combined_pct = r2((s1.l + s2.l) / rec.samples_combined * 100);
            rec.loss_combined_count = s1.l + s2.l;
          }
          rec.rtt_post_samples = RT(a, 10);
          rec.rtt_post_ms = ME(rec.rtt_post_samples);
          rec.rtt_delta_ms = (rec.rtt_post_ms !== null && rec.rtt_pre_ms !== null) ? r2(rec.rtt_post_ms - rec.rtt_pre_ms) : null;
          X(F.lpriDev, "show ip route " + F.targetNet);
          rec.route_after_fail = tail(F.lpriDev, "show ip route").replace(/[\r\n]+/g, " | ").slice(0, 320);
          X(F.lpriDev, "enable"); X(F.lpriDev, "configure terminal");
          X(F.lpriDev, "interface " + F.lpriIf); X(F.lpriDev, "no shutdown"); X(F.lpriDev, "end");
          rec.failover_mechanism = F.proto === "EIGRP" ? (rec.fs_available ? "FS-available" : "Active/DUAL") : "SPF";
          rec.timing_method = "wall-clock Date.now(); probe 0.4 s; stream 1 pkt/s";
          finish(); return;
        }
        setTimeout(tick, 300); return;
      }
    }
    K.st = "running";
    startTrial();
    return "started";
  };

  // ------------------------------------------------- event debug berstempel msec
  G.__runDbg = function (F) {
    var K = G.__camp;
    if (K.st === "running") return "busy";
    K.st = "running";
    var R = { kode: F.cell, protocol: F.proto, scale_routers: F.scale, timer_mode: F.timer_mode,
              timestamp_start: new Date().toISOString(), texts: {} }, PH = 0, t0 = NO(), m = {};
    function step() {
      if (PH === 0) {
        for (var i = 0; i < F.routers.length; i++) {
          var r = F.routers[i], p = SIF(r);
          X(r, "enable"); X(r, "configure terminal");
          for (var j = 0; j < p.length; j++) { X(r, "interface " + p[j]); X(r, "shutdown"); }
          X(r, "end");
        }
        PH = 1; setTimeout(step, 2500); return;
      }
      if (PH === 1) {
        for (var i2 = 0; i2 < F.routers.length; i2++) {
          var r2n = F.routers[i2], p2 = SIF(r2n);
          X(r2n, "enable"); X(r2n, "configure terminal");
          for (var j2 = 0; j2 < p2.length; j2++) { X(r2n, "interface " + p2[j2]); X(r2n, "no shutdown"); }
          X(r2n, "end");
        }
        PH = 2; t0 = NO(); setTimeout(step, 30000); return;
      }
      if (PH === 2) {
        for (var i3 = 0; i3 < F.dbgRouters.length; i3++) {
          var r3 = F.dbgRouters[i3];
          X(r3, "enable"); X(r3, "configure terminal");
          X(r3, "service timestamps debug datetime msec");
          X(r3, "service timestamps log datetime msec");
          X(r3, "logging console");
          if (F.proto === "OSPF") { X(r3, "debug ip ospf adj"); X(r3, "debug ip ospf spf"); X(r3, "debug ip ospf events"); }
          else { X(r3, "debug eigrp fsm"); X(r3, "debug eigrp packets hello"); }
          X(r3, "debug ip routing"); X(r3, "end");
          m[r3] = O(r3).length;
        }
        R.marks_armed_at = new Date().toISOString();
        PH = 3; setTimeout(step, 1200); return;
      }
      if (PH === 3) {
        R.marks_link_down_at = new Date().toISOString();
        R.tFail = NO();
        X(F.lpriDev, "enable"); X(F.lpriDev, "configure terminal");
        X(F.lpriDev, "interface " + F.lpriIf); X(F.lpriDev, "shutdown"); X(F.lpriDev, "end");
        R.markerPC = O("PC-S").length;
        X("PC-S", "ping " + F.target + " -n 30");
        PH = 4; setTimeout(step, 400); return;
      }
      if (PH === 4) {
        var a = "";
        try { a = O("PC-S").slice(R.markerPC); } catch (e) {}
        if (!R.recovery_s && a.indexOf("Reply from") > -1) {
          R.recovery_s = r1((NO() - R.tFail) / 1000);
          R.marks_first_reply_at = new Date().toISOString();
        }
        if (a.indexOf("Ping statistics") > -1 || NO() - R.tFail > 45000) { PH = 5; setTimeout(step, 2500); return; }
        setTimeout(step, 300); return;
      }
      if (PH === 5) {
        for (var i4 = 0; i4 < F.dbgRouters.length; i4++) {
          var r4 = F.dbgRouters[i4], t4 = "";
          try { t4 = O(r4).slice(m[r4]); } catch (e) {}
          R.texts[r4] = t4;
        }
        R.marks_collected_at = new Date().toISOString();
        var s = PS(O("PC-S").slice(R.markerPC));
        R.ping_sent = s.s; R.ping_lost = s.l;
        X(F.lpriDev, "enable"); X(F.lpriDev, "configure terminal");
        X(F.lpriDev, "interface " + F.lpriIf); X(F.lpriDev, "no shutdown"); X(F.lpriDev, "end");
        for (var i5 = 0; i5 < F.dbgRouters.length; i5++) {
          X(F.dbgRouters[i5], "enable"); X(F.dbgRouters[i5], "undebug all"); X(F.dbgRouters[i5], "end");
        }
        K.db.push(R); K.st = "done"; return;
      }
    }
    step();
    return "dbg-started";
  };

  G.__info = function () {
    var K = G.__camp, tx = [];
    if (K.db.length) { for (var k in K.db[0].texts) if (K.db[0].texts.hasOwnProperty(k)) tx.push(k + ":" + K.db[0].texts[k].length); }
    return JSON.stringify({ cell: K.cell, st: K.st, n: K.tr.length, ndb: K.db.length, texts: tx.join(",") });
  };
  G.__rec = function (i) { return JSON.stringify(G.__camp.tr[i] || null); };
  G.__dbgText = function (f, from, len) { var d = G.__camp.db[0]; return (d && d.texts[f] ? d.texts[f] : "").slice(from, from + len); };
  G.__dbgMeta = function () { var d = G.__camp.db[0]; if (!d) return "null"; var o = {}; for (var k in d) if (k !== "texts") o[k] = d[k]; return JSON.stringify(o); };
  reportResult("runner-v3-ready");
} catch (e) { reportResult("ERR:" + e); }
