// ============================================================================
// pt_runner_v2.js — runner kampanye revisi (Fase A) untuk Cisco Packet Tracer 9
// Diinjeksi ke Script Engine lewat pt_send_raw, lalu dijalankan per sel:
//   this.__runCell({...})      -> kampanye konvergensi/failover resolusi tinggi
//   this.__runDebug({...})     -> satu event kegagalan dengan debug log msec
//   this.__export(i)           -> JSON trial ke-i (string)
//   this.__exportDebug(i, from, len) -> potongan teks debug
// Konvensi: hanya ES5 (mesin JS Qt). Semua waktu = Date.now() dinding nyata.
// ============================================================================
try {
  var G = this;
  G.__campaign = G.__campaign || { cell: "", timer_mode: "", state: "idle", trials: [], debug: [] };

  function dev(n) { return ipc.network().getDevice(n); }
  function cl(n) { return dev(n).getCommandLine(); }
  function cmd(n, c) { return cl(n).enterCommand(c); }
  function out(n) { return cl(n).getOutput(); }
  function now() { return Date.now(); }
  function r1(x) { return Math.round(x * 10) / 10; }
  function r2(x) { return Math.round(x * 100) / 100; }

  function serialIfaces(r) {
    var res = [], ps = dev(r).getPorts();
    for (var i = 0; i < ps.length; i++) {
      var p = ps[i];
      if (p.indexOf("Serial") !== 0) continue;
      try { if (dev(r).getPort(p).getLink()) res.push(p); } catch (e) {}
    }
    return res;
  }
  function hasNet(n, net) {
    try {
      var t = dev(n).getProcess("RoutingProcess").getRoutingTable();
      for (var i = 0; i < t.routingNetworks.length; i++) {
        var x = t.routingNetworks[i];
        if (x.network === net) {
          for (var j = 0; j < x.routingEntries.length; j++) {
            var ty = x.routingEntries[j].typeOfProtocol;
            if (ty !== 67 && ty !== 76) return true; // bukan connected/local
          }
        }
      }
      return false;
    } catch (e) { return false; }
  }
  function allHaveNet(nets, net) {
    for (var i = 0; i < nets.length; i++) if (!hasNet(nets[i], net)) return false;
    return true;
  }
  function countFull(txt) {
    var m = txt.match(/FULL/g);
    return m ? m.length : 0;
  }
  function countEigrpPeers(txt) {
    var parts = txt.split("\n"), c = 0;
    for (var i = 0; i < parts.length; i++) {
      if (/^\s*\d+\s+\d+\.\d+\.\d+\.\d+/.test(parts[i])) c++;
    }
    return c;
  }
  function rtts(txt, limit) {
    var a = [], parts = txt.split("\n");
    for (var i = 0; i < parts.length; i++) {
      if (parts[i].indexOf("Reply from") === 0) {
        var k = parts[i].indexOf("time=");
        if (k < 0) k = parts[i].indexOf("time<");
        if (k >= 0) {
          var m = parts[i].slice(k).match(/[0-9]+/);
          if (m) { a.push(parseInt(m[0])); if (limit && a.length >= limit) break; }
        }
      }
    }
    return a;
  }
  function mean(a) {
    if (!a.length) return null;
    var s = 0;
    for (var i = 0; i < a.length; i++) s += a[i];
    return r2(s / a.length);
  }
  function pngSummary(txt) {
    var st = txt.lastIndexOf("Ping statistics");
    var seg = st > -1 ? txt.slice(st, st + 240) : txt.slice(-240);
    var sent = null, recv = null, lost = null;
    var m = seg.match(/Sent\s*=\s*(\d+),\s*Received\s*=\s*(\d+),\s*Lost\s*=\s*(\d+)/);
    if (m) { sent = parseInt(m[1]); recv = parseInt(m[2]); lost = parseInt(m[3]); }
    return { sent: sent, recv: recv, lost: lost, line: seg.replace(/[\r\n]+/g, " ").slice(0, 200) };
  }

  // ---------------------------------------------------------------- kampanye
  G.__runCell = function (CFG) {
    var C = G.__campaign;
    if (C.cell !== CFG.cell) { C.cell = CFG.cell; C.state = "idle"; C.trials = []; }
    if (C.state === "running" || C.state === "done") return C.state;
    var T = null;
    var NETS = CFG.routers;

    function allIfaces() {
      var map = {};
      for (var i = 0; i < NETS.length; i++) map[NETS[i]] = serialIfaces(NETS[i]);
      return map;
    }

    function startTrial() {
      if (C.trials.length >= CFG.reps) { C.state = "done"; return; }
      T = { phase: "reset", polls: 0 };
      var k = C.trials.length + 1;
      T.rec = {
        kode: CFG.cell + "-T" + ("0" + k).slice(-2),
        protocol: CFG.proto, scale_routers: CFG.scale, timer_mode: CFG.timer_mode,
        trial: k, run_order: CFG.run_order_base + (k - 1), seed_id: CFG.seed_id,
        timestamp_start: new Date().toISOString()
      };
      T.ifaces = allIfaces();
      for (var i = 0; i < NETS.length; i++) {
        var r = NETS[i], ifs = T.ifaces[r];
        cmd(r, "enable"); cmd(r, "configure terminal");
        for (var j = 0; j < ifs.length; j++) { cmd(r, "interface " + ifs[j]); cmd(r, "shutdown"); }
        cmd(r, "end");
      }
      T.tReset = now();
      setTimeout(waitCleared, 2000);
    }

    function waitCleared() {
      T.polls++;
      var cleared = !allHaveNet(NETS, CFG.targetNet);
      if (!cleared && (now() - T.tReset) < 90000) { setTimeout(waitCleared, 1500); return; }
      T.rec.reset_clear_s = r1((now() - T.tReset) / 1000);
      for (var i = 0; i < NETS.length; i++) {
        var r = NETS[i], ifs = T.ifaces[r];
        cmd(r, "enable"); cmd(r, "configure terminal");
        for (var j = 0; j < ifs.length; j++) { cmd(r, "interface " + ifs[j]); cmd(r, "no shutdown"); }
        cmd(r, "end");
      }
      T.t0 = now();
      T.adjDone = false;
      setTimeout(pollAdj, 700);
    }

    function pollAdj() {
      if (T.adjDone) return;
      var total = 0, full = 0, done = 0;
      for (var i = 0; i < NETS.length; i++) {
        var r = NETS[i], need = CFG.deg[r];
        total += need;
        var txt = "";
        try { txt = out(r); } catch (e) {}
        var have = 0;
        if (CFG.proto === "OSPF") {
          var k = txt.lastIndexOf("show ip ospf neighbor");
          have = countFull(txt.slice(Math.max(k, 0), txt.length));
        } else {
          var k2 = txt.lastIndexOf("show ip eigrp neighbors");
          have = countEigrpPeers(txt.slice(Math.max(k2, 0), txt.length));
        }
        if (have > need) have = need;
        full += have;
        if (have >= need) done++;
      }
      if (done >= NETS.length || (now() - T.t0) > 120000) {
        T.adjDone = true;
        T.rec.adjacency_time_s = r1((now() - T.t0) / 1000);
        T.rec.adjacency_complete = (done >= NETS.length);
        pollConv();
      } else {
        var q = CFG.proto === "OSPF" ? "show ip ospf neighbor" : "show ip eigrp neighbors";
        for (var n = 0; n < NETS.length; n++) cmd(NETS[n], q);
        setTimeout(pollAdj, 900);
      }
    }

    function pollConv() {
      if (allHaveNet(NETS, CFG.targetNet)) {
        T.rec.convergence_time_s = r1((now() - T.t0) / 1000);
        T.rec.convergence_gap_s = r1(T.rec.convergence_time_s - (T.rec.adjacency_time_s || 0));
        probeInit();
        return;
      }
      if (now() - T.t0 > 180000) {
        T.rec.convergence_time_s = null; T.rec.notes = "convergence timeout";
        finishTrial(); return;
      }
      setTimeout(pollConv, 500);
    }

    function probeInit() {
      T.marker = out("PC-S").length;
      cmd("PC-S", "ping " + CFG.target + " -n 1");
      T.tProbe = now();
      setTimeout(checkProbe, 250);
    }
    function checkProbe() {
      var txt = "";
      try { txt = out("PC-S").slice(T.marker); } catch (e) {}
      if (txt.indexOf("Reply from") > -1) {
        T.rec.t_init_s = r1((now() - T.t0) / 1000);
        T.rec.init_probes = T.probe + 1;
        T.rec.init_vs_conv_s = r1(T.rec.t_init_s - (T.rec.convergence_time_s || 0));
        setTimeout(warmup, 500);
        return;
      }
      if (now() - T.tProbe < 1500) { setTimeout(checkProbe, 250); return; }
      T.probe = (T.probe || 0) + 1;
      if (T.probe > 120) { T.rec.notes = "no ICMP reply"; finishTrial(); return; }
      probeInit();
    }

    function warmup() {
      // ARP warm-up (dibuang) lalu sampling RTT pra-gangguan 10 paket
      T.markerW = out("PC-S").length;
      cmd("PC-S", "ping " + CFG.target + " -n 4");
      setTimeout(function () { preRtt(); }, 6500);
    }
    function preRtt() {
      T.markerP = out("PC-S").length;
      cmd("PC-S", "ping " + CFG.target + " -n 10");
      setTimeout(preDone, 12000);
    }
    function preDone() {
      var txt = "";
      try { txt = out("PC-S").slice(T.markerP); } catch (e) {}
      var a = rtts(txt, 10);
      T.rec.rtt_pre_samples = a;
      T.rec.rtt_pre_ms = mean(a);
      // deteksi FS EIGRP sebelum gangguan
      T.rec.fs_available = null;
      if (CFG.proto === "EIGRP") {
        cmd(CFG.lpriDev, "enable");
        cmd(CFG.lpriDev, "show ip eigrp topology");
        var tt = out(CFG.lpriDev);
        var k = tt.lastIndexOf("show ip eigrp topology");
        var seg = tt.slice(Math.max(k, 0));
        T.rec.fs_available = seg.indexOf("Feasible successor") > -1 || seg.indexOf("Successor") > -1;
      }
      // memicu kegagalan tautan utama sambil menjalankan dua stream paralel
      cmd(CFG.lpriDev, "enable"); cmd(CFG.lpriDev, "configure terminal");
      cmd(CFG.lpriDev, "interface " + CFG.lpriIf);
      T.tFail = now();
      cmd(CFG.lpriDev, "shutdown");
      cmd(CFG.lpriDev, "end");
      T.markerF = out("PC-S").length;
      T.markerR = out(CFG.lpriDev).length;
      cmd("PC-S", "ping " + CFG.target + " -n " + CFG.pingCount);
      cmd(CFG.lpriDev, "ping " + CFG.target + " -n " + CFG.pingCount);
      T.tStream = now();
      T.firstReply = null; T.firstReplyR1 = null;
      setTimeout(streamPoll, 400);
      setTimeout(streamEnd, CFG.pingCount * 1100 + 8000);
    }

    function streamPoll() {
      var txt = "", txt2 = "";
      try { txt = out("PC-S").slice(T.markerF); } catch (e) {}
      try { txt2 = out(CFG.lpriDev).slice(T.markerR); } catch (e) {}
      if (T.firstReply === null && txt.indexOf("Reply from") > -1) T.firstReply = now();
      if (T.firstReplyR1 === null && txt2.indexOf("Reply from") > -1) T.firstReplyR1 = now();
      if (txt.indexOf("Ping statistics") > -1 && txt2.indexOf("Ping statistics") > -1) { streamEnd(); return; }
      if (now() - T.tStream > CFG.pingCount * 1100 + 12000) { streamEnd(); return; }
      setTimeout(streamPoll, 300);
    }

    function streamEnd() {
      if (T.doneEnd) return;
      T.doneEnd = true;
      var txt = "", txt2 = "";
      try { txt = out("PC-S").slice(T.markerF); } catch (e) {}
      try { txt2 = out(CFG.lpriDev).slice(T.markerR); } catch (e) {}
      var s1 = pngSummary(txt), s2 = pngSummary(txt2);
      T.rec.ping_sent = s1.sent; T.rec.ping_received = s1.recv;
      T.rec.packet_loss_count = s1.lost;
      T.rec.packet_loss_pct = (s1.sent && s1.lost !== null) ? r2(s1.lost / s1.sent * 100) : null;
      T.rec.ping_summary = s1.line;
      T.rec.router_sent = s2.sent; T.rec.router_lost = s2.lost;
      T.rec.router_loss_pct = (s2.sent && s2.lost !== null) ? r2(s2.lost / s2.sent * 100) : null;
      if (s1.sent && s2.sent && s1.lost !== null && s2.lost !== null) {
        T.rec.loss_combined_pct = r2((s1.lost + s2.lost) / (s1.sent + s2.sent) * 100);
        T.rec.samples_combined = s1.sent + s2.sent;
      }
      T.rec.failover_recovery_s = T.firstReply ? r1((T.firstReply - T.tFail) / 1000) : null;
      T.rec.failover_recovery_router_s = T.firstReplyR1 ? r1((T.firstReplyR1 - T.tFail) / 1000) : null;
      var post = rtts(txt, 10);
      T.rec.rtt_post_samples = post;
      T.rec.rtt_post_ms = mean(post);
      T.rec.rtt_delta_ms = (T.rec.rtt_post_ms !== null && T.rec.rtt_pre_ms !== null)
        ? r2(T.rec.rtt_post_ms - T.rec.rtt_pre_ms) : null;
      // bukti detour + pulihkan tautan
      cmd(CFG.lpriDev, "show ip route " + CFG.targetNet);
      var rt = out(CFG.lpriDev);
      var kk = rt.lastIndexOf("show ip route");
      T.rec.route_after_fail = rt.slice(Math.max(kk, 0)).replace(/[\r\n]+/g, " | ").slice(0, 300);
      cmd(CFG.lpriDev, "enable"); cmd(CFG.lpriDev, "configure terminal");
      cmd(CFG.lpriDev, "interface " + CFG.lpriIf);
      cmd(CFG.lpriDev, "no shutdown");
      cmd(CFG.lpriDev, "end");
      T.rec.failover_mechanism = CFG.proto === "EIGRP"
        ? (T.rec.fs_available ? "FS-available" : "Active/DUAL")
        : "SPF";
      T.rec.valid = (T.rec.t_init_s !== null) && (T.rec.failover_recovery_s !== null) &&
                    (T.rec.packet_loss_pct !== null);
      C.trials.push(T.rec);
      setTimeout(startTrial, CFG.cooldownS * 1000);
    }

    function finishTrial() {
      T.rec.ping_sent = 0; T.rec.ping_received = 0; T.rec.packet_loss_count = 0;
      T.rec.packet_loss_pct = null; T.rec.rtt_pre_ms = null; T.rec.rtt_post_ms = null;
      T.rec.failover_recovery_s = null; T.rec.valid = false;
      C.trials.push(T.rec);
      setTimeout(startTrial, 5000);
    }

    C.state = "running";
    startTrial();
    return "started";
  };

  // ------------------------------------------------------------- debug event
  G.__runDebug = function (CFG) {
    var D = G.__campaign;
    if (D.state === "running") return "busy";
    D.state = "running";
    var R = { kode: CFG.cell, protocol: CFG.proto, scale_routers: CFG.scale,
              timer_mode: CFG.timer_mode, timestamp_start: new Date().toISOString(),
              marks: {}, texts: {} };
    var ifs = serialIfaces(CFG.lpriDev);
    function emit() { D.debug.push(R); }

    function pre() {
      // reset antarmuka -> konvergensi bersih
      for (var i = 0; i < CFG.routers.length; i++) {
        var r = CFG.routers[i], ps = serialIfaces(r);
        cmd(r, "enable"); cmd(r, "configure terminal");
        for (var j = 0; j < ps.length; j++) { cmd(r, "interface " + ps[j]); cmd(r, "shutdown"); }
        cmd(r, "end");
      }
      setTimeout(afterReset, 2000);
    }
    function afterReset() {
      for (var i = 0; i < CFG.routers.length; i++) {
        var r = CFG.routers[i], ps = serialIfaces(r);
        cmd(r, "enable"); cmd(r, "configure terminal");
        for (var j = 0; j < ps.length; j++) { cmd(r, "interface " + ps[j]); cmd(r, "no shutdown"); }
        cmd(r, "end");
      }
      R.marks.converged_at = new Date().toISOString();
      setTimeout(arm, 25000);
    }
    function arm() {
      for (var i = 0; i < CFG.debug_routers.length; i++) {
        var r = CFG.debug_routers[i];
        cmd(r, "enable");
        cmd(r, "configure terminal");
        cmd(r, "service timestamps debug datetime msec");
        cmd(r, "service timestamps log datetime msec");
        cmd(r, "logging console");
        if (CFG.proto === "OSPF") {
          cmd(r, "debug ip ospf adj");
          cmd(r, "debug ip ospf spf");
        } else {
          cmd(r, "debug eigrp fsm");
        }
        cmd(r, "debug ip routing");
        cmd(r, "end");
        R.texts["marker_" + r] = out(r).length;
      }
      R.marks.debug_armed_at = new Date().toISOString();
      setTimeout(fire, 1500);
    }
    function fire() {
      cmd("PC-S", "ping " + CFG.target + " -n 30");
      cmd(CFG.lpriDev, "enable"); cmd(CFG.lpriDev, "configure terminal");
      cmd(CFG.lpriDev, "interface " + CFG.lpriIf);
      R.marks.link_down_wall = new Date().toISOString();
      R.tFail = now();
      cmd(CFG.lpriDev, "shutdown");
      cmd(CFG.lpriDev, "end");
      R.markerPC = out("PC-S").length;
      setTimeout(watch, 500);
    }
    function watch() {
      var txt = "";
      try { txt = out("PC-S").slice(R.markerPC); } catch (e) {}
      if (R.firstReply === undefined && txt.indexOf("Reply from") > -1) {
        R.firstReply = now();
        R.marks.first_reply_wall = new Date().toISOString();
        R.recovery_s = r1((R.firstReply - R.tFail) / 1000);
      }
      if (now() - R.tFail > 40000) { collect(); return; }
      setTimeout(watch, 300);
    }
    function collect() {
      for (var i = 0; i < CFG.debug_routers.length; i++) {
        var r = CFG.debug_routers[i];
        var txt = "";
        try { txt = out(r).slice(R.texts["marker_" + r]); } catch (e) {}
        R.texts[r] = txt;
      }
      R.marks.collected_at = new Date().toISOString();
      var s = pngSummary(out("PC-S").slice(R.markerPC));
      R.ping_sent = s.sent; R.ping_lost = s.lost;
      cmd(CFG.lpriDev, "enable"); cmd(CFG.lpriDev, "configure terminal");
      cmd(CFG.lpriDev, "interface " + CFG.lpriIf);
      cmd(CFG.lpriDev, "no shutdown");
      cmd(CFG.lpriDev, "end");
      for (var k = 0; k < CFG.debug_routers.length; k++) {
        cmd(CFG.debug_routers[k], "enable");
        cmd(CFG.debug_routers[k], "undebug all");
        cmd(CFG.debug_routers[k], "end");
      }
      emit();
      D.state = "done";
    }
    pre();
    return "debug-started";
  };

  // ---------------------------------------------------- kontrol timer eksplisit
  // Dipakai sekali per topologi untuk membuat berkas *_matched.pkt (hello 5 / hold 15).
  G.__setTimers = function (proto, hello, hold) {
    var names = getDevices("router"), applied = 0, lines = [];
    for (var i = 0; i < names.length; i++) {
      var d = ipc.network().getDevice(names[i]);
      if (!d) continue;
      var ps = d.getPorts(), c2 = d.getCommandLine();
      c2.enterCommand("enable");
      c2.enterCommand("configure terminal");
      for (var j = 0; j < ps.length; j++) {
        if (ps[j].indexOf("Serial") !== 0) continue;
        c2.enterCommand("interface " + ps[j]);
        if (proto === "OSPF") {
          c2.enterCommand(" ip ospf hello-interval " + hello);
          c2.enterCommand(" ip ospf dead-interval " + hold);
        } else {
          c2.enterCommand(" ip hello-interval eigrp 100 " + hello);
          c2.enterCommand(" ip hold-time eigrp 100 " + hold);
        }
        c2.enterCommand(" exit");
        applied++;
      }
      c2.enterCommand("end");
      c2.enterCommand("write memory");
      lines.push(names[i]);
    }
    reportResult("timers " + proto + " h" + hello + "/d" + hold + " -> " + applied +
                 " iface pada " + lines.join(","));
  };

  G.__export = function (i) {
    var C = G.__campaign;
    return JSON.stringify(C.trials[i] || null);
  };
  G.__exportInfo = function () {
    var C = G.__campaign;
    var sizes = [], texts = [];
    if (C.debug && C.debug.length) {
      var d = C.debug[0];
      for (var k in d.texts) {
        if (d.texts.hasOwnProperty(k) && k.indexOf("marker_") !== 0) {
          texts.push(k + ":" + d.texts[k].length);
        }
      }
    }
    return JSON.stringify({ cell: C.cell, state: C.state, n: C.trials.length,
      ndebug: (C.debug || []).length, texts: texts.join(","), size: sizes.join(",") });
  };
  G.__exportDebug = function (field, from, len) {
    var d = G.__campaign.debug[0];
    var t = d.texts[field] || "";
    return t.slice(from, from + len);
  };
  reportResult("runner-v2-ready");
} catch (e) { reportResult("ERR:" + e); }
