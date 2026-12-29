// Dress pattern studio: UI, piece drawing, Pyodide engine, projector.
// Units: pattern coordinates in cm (y down); downloads at true size (1 SVG unit = 1 cm, width in mm).
(function () {
  "use strict";
  const G = window.DressGeom;
  // Pyodide release used for own measurements. Override with ?pyodide=<url of pyodide.js>.
  const PYODIDE_URL = new URLSearchParams(location.search).get("pyodide") || "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.js";
  const ENGINE_DIR = "../dressgen/";
  const $ = (id) => document.getElementById(id);
  const esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  const state = { meta: null, data: null, piece: null, engine: null, enginePromise: null };

  // ------------------------------------------------------------------ start
  async function init() {
    state.meta = await (await fetch("data/meta.json")).json();
    $("design").innerHTML = state.meta.designs.map((d) => `<option value="${d.id}">${d.id} ${esc(d.title)} (${d.countries.join(" + ")})</option>`).join("");
    $("measFields").innerHTML = state.meta.measurements.map((m) =>
      `<label title="${esc(m.how)}"><span class="${m.required ? "req" : ""}">${esc(m.label)}</span>` +
      `<input type="number" step="0.1" min="0" name="${m.key}" ${m.required ? "required" : ""}></label>`).join("");
    document.querySelectorAll('input[name="size"]').forEach((r) => r.addEventListener("change", () => { $("measForm").hidden = sizeChoice() !== "custom"; }));
    $("fill110").onclick = () => fillMeas(state.meta.standard["110"]);
    $("fill122").onclick = () => fillMeas(state.meta.standard["122"]);
    $("saveMeas").onclick = () => { localStorage.setItem("dress.meas", JSON.stringify(readMeas())); status("Measurements saved on this device."); };
    $("exportMeas").onclick = () => download("measurements.json", JSON.stringify(readMeas(), null, 1), "application/json");
    $("importMeas").onchange = async (e) => { const f = e.target.files[0]; if (f) fillMeas(JSON.parse(await f.text())); };
    $("generate").onclick = run;
    $("downloadSheet").onclick = downloadSheet;
    $("projectAll").onclick = () => openProjector(0);
    $("backToList").onclick = () => { $("pieceView").hidden = true; $("results").hidden = false; };
    $("downloadPiece").onclick = () => download(`${state.piece.code}_${state.data.size}_1to1.svg`, pieceFileSVG(state.piece), "image/svg+xml");
    $("projectPiece").onclick = () => openProjector(state.data.pieces.indexOf(state.piece));
    const saved = localStorage.getItem("dress.meas");
    fillMeas(saved ? JSON.parse(saved) : state.meta.standard["110"]);
    initProjector();
  }

  function sizeChoice() { return document.querySelector('input[name="size"]:checked').value; }
  function status(t, err) { const s = $("status"); s.textContent = t; s.className = "status" + (err ? " err" : ""); }
  function fillMeas(m) { for (const k in m) { const el = $("measFields").querySelector(`[name="${k}"]`); if (el) el.value = m[k] ?? ""; } }
  function readMeas() {
    const m = {};
    $("measFields").querySelectorAll("input").forEach((i) => { if (i.value !== "") m[i.name] = parseFloat(i.value); });
    return m;
  }

  // ------------------------------------------------------------------ engine (Pyodide)
  function loadScript(src) {
    return new Promise((ok, bad) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = () => bad(new Error("cannot load " + src)); document.head.appendChild(s); });
  }
  async function engine() {
    if (state.engine) return state.engine;
    if (!state.enginePromise) state.enginePromise = (async () => {
      status("Loading the pattern engine (Python in the browser, about 20 MB the first time)…");
      if (!window.loadPyodide) await loadScript(PYODIDE_URL);
      const py = await window.loadPyodide();
      status("Loading numpy and shapely…");
      await py.loadPackage(["numpy", "shapely"]);
      py.FS.mkdirTree("/home/pyodide/dressgen");
      for (const f of state.meta.engine_files) {
        const r = await fetch(ENGINE_DIR + f);
        if (!r.ok) throw new Error("cannot read " + ENGINE_DIR + f + " (serve the repository root, not only webapp/)");
        py.FS.writeFile("/home/pyodide/dressgen/" + f, await r.text());
      }
      py.runPython("import sys; sys.path.insert(0, '/home/pyodide'); import dressgen.web");
      state.engine = py;
      return py;
    })();
    return state.enginePromise;
  }
  async function pyCall(expr, args) {
    const py = await engine();
    py.globals.set("_args", JSON.stringify(args));
    return py.runPython(`import json, dressgen.web as W\n_a = json.loads(_args)\n${expr}`);
  }

  // ------------------------------------------------------------------ generate
  async function run() {
    const did = $("design").value, sz = sizeChoice();
    $("generate").disabled = true;
    try {
      if (sz === "custom") {
        const m = readMeas();
        const miss = state.meta.measurements.filter((x) => x.required && !m[x.key]).map((x) => x.label);
        if (miss.length) throw new Error("Missing: " + miss.join(", "));
        status("Drafting the pattern for these measurements…");
        state.data = JSON.parse(await pyCall("W.generate(_a['did'], _a['m'])", { did, m }));
        state.data.input = m;
      } else {
        state.data = await (await fetch(`data/${did}_${sz}.json`)).json();
      }
      status(`${state.data.design} ${state.data.title}, size ${state.data.size}: ${state.data.pieces.length} pieces.`);
      render();
    } catch (e) {
      console.error(e);
      status(e.message.split("\n").slice(-2).join(" "), true);
    } finally { $("generate").disabled = false; }
  }

  function render() {
    const d = state.data;
    $("results").hidden = false; $("pieceView").hidden = true;
    $("checks").innerHTML = d.checks.map((c) => `<li class="${c.ok ? "ok" : "fail"}">${esc(c.text)}</li>`).join("");
    $("warnings").innerHTML = (d.warnings || []).map((w) => `<li>${esc(w)}</li>`).join("");
    $("measTable").innerHTML = "<tr><th>Measurement</th><th>cm</th><th>Source</th></tr>" +
      Object.values(d.measurements).map((m) => `<tr><td>${esc(m.label)}</td><td>${m.value.toFixed(1)}</td><td>${esc(m.source)}</td></tr>`).join("");
    $("pieces").innerHTML = "";
    d.pieces.forEach((p) => {
      const c = document.createElement("div");
      c.className = "card";
      c.innerHTML = pieceSVG(p, { thumb: true }) + `<div class="code">${esc(p.code)} ${esc(p.name)}</div><div class="meta">${esc(p.cut)} · ${esc(p.fabric)}</div>`;
      c.onclick = () => showPiece(p);
      $("pieces").appendChild(c);
    });
    $("embTable").innerHTML = "<tr><th>Embroidery</th><th>Piece</th><th>Scale</th><th>Position</th><th>Transfer</th></tr>" +
      d.placements.map((pl, i) => `<tr><td>${esc(pl.key)}</td><td>${esc(pl.piece)}</td><td>×${pl.scale.toFixed(2)}${pl.fits ? "" : " ⚠ does not fit"}</td>` +
        `<td>${esc(pl.anchor)}${pl.repeat ? "<br>" + esc(pl.repeat) : ""}</td><td>${pl.transfer ? `<button data-tr="${i}">SVG 1:1</button>` : "chart in booklet"}</td></tr>`).join("");
    $("embTable").querySelectorAll("button[data-tr]").forEach((b) => b.onclick = () => downloadTransfer(d.placements[+b.dataset.tr]));
    $("fabTable").innerHTML = "<tr><th>Fabric</th><th>Width cm</th><th>Length cm</th><th>Buy m</th></tr>" +
      d.fabrics.map((f) => `<tr><td>${esc(f.fabric)}</td><td>${f.width_cm}</td><td>${f.length_cm}</td><td>${f.buy_m}</td></tr>`).join("");
    $("notions").textContent = (d.notions || []).join("; ");
  }

  async function downloadTransfer(pl) {
    const d = state.data;
    if (d.size !== "custom" && !(Math.abs(pl.scale - 1) > 0.005 || pl.key === "d1_skirt_band")) {
      window.open(`../designs/${d.slug}/embroidery/${pl.key}_transfer_1to1.pdf`, "_blank");
      return;
    }
    if (d.size !== "custom") {
      const f = pl.key === "d1_skirt_band" ? `d1_skirt_band_quarter_${d.size}_transfer_1to1.pdf` : `${pl.key}_transfer_${d.size}_1to1.pdf`;
      window.open(`../designs/${d.slug}/embroidery/${f}`, "_blank");
      return;
    }
    try {
      status("Drawing the transfer for this size…");
      const svg = await pyCall("W.transfer(_a['key'], _a['scale'], _a['did'], _a['m'])", { key: pl.key, scale: pl.scale, did: d.design, m: d.input });
      download(`${pl.key}_custom_transfer_1to1.svg`, svg, "image/svg+xml");
      status("Transfer ready. Print at 100 % and check the 10 mm scale bar.");
    } catch (e) { status(e.message, true); }
  }

  // ------------------------------------------------------------------ drawing (screen and file)
  const STYLE = {
    cut: "fill:#f6f2e8;stroke:#111;stroke-width:0.6", sew: "fill:none;stroke:#444;stroke-width:0.3;stroke-dasharray:3,2",
    fold: "fill:none;stroke:#1a5fb4;stroke-width:0.5;stroke-dasharray:8,2,1.5,2", place: "fill:none;stroke:#a51d2d;stroke-width:0.35;stroke-dasharray:1,1.5",
    gather: "fill:none;stroke:#26a269;stroke-width:0.35;stroke-dasharray:4,1,1,1", adjust: "fill:none;stroke:#7a4b00;stroke-width:0.35",
    grain: "fill:none;stroke:#111;stroke-width:0.4", notch: "stroke:#111;stroke-width:0.5",
  };
  const pathD = (pts, close) => "M" + pts.map((p) => `${p[0].toFixed(3)},${p[1].toFixed(3)}`).join("L") + (close ? "Z" : "");

  function centroid(pts) {
    let a = 0, cx = 0, cy = 0;
    for (let i = 0; i < pts.length; i++) {
      const [x0, y0] = pts[i], [x1, y1] = pts[(i + 1) % pts.length], f = x0 * y1 - x1 * y0;
      a += f; cx += (x0 + x1) * f; cy += (y0 + y1) * f;
    }
    return a ? [cx / (3 * a), cy / (3 * a)] : pts[0];
  }

  // Pattern elements in cm. `u` = stroke unit: 0.1 for files (mm-width lines), else non-scaling.
  function pieceBody(p, file) {
    const ns = file ? "" : ' vector-effect="non-scaling-stroke"';
    const st = (k) => file ? STYLE[k].replace(/stroke-width:([\d.]+)/, (m, w) => `stroke-width:${(w / 10).toFixed(3)}`).replace(/dasharray:([\d.,]+)/, (m, d) => "dasharray:" + d.split(",").map((v) => (v / 10).toFixed(2)).join(",")) : STYLE[k];
    const out = [`<path style="${st("cut")}"${ns} d="${pathD(p.outline, true)}"/>`];
    p.edges.forEach((e) => {
      out.push(`<path style="${st(e.fold ? "fold" : "sew")}"${ns} d="${pathD(e.pts)}"/>`);
      const s = Math.max(e.sa, 0.6);
      e.notches.forEach(([x, y, nx, ny]) => out.push(`<path style="${st("notch")}"${ns} d="${pathD([[x - nx * s, y - ny * s], [x + nx * s, y + ny * s]])}"/>`));
    });
    p.lines.forEach((l) => out.push(`<path style="${st(STYLE[l.style] ? l.style : "place")}"${ns} d="${pathD(l.pts)}"/>`));
    if (p.grain) {
      const [a, b] = p.grain;
      out.push(`<path style="${st("grain")}"${ns} d="${pathD([a, b])}"/>`);
      [[b, a], [a, b]].forEach(([tip, base]) => {
        const ang = Math.atan2(tip[1] - base[1], tip[0] - base[0]), h = 0.8;
        out.push(`<path style="${st("grain")}"${ns} d="${pathD([[tip[0] - h * Math.cos(ang - 0.4), tip[1] - h * Math.sin(ang - 0.4)], tip, [tip[0] - h * Math.cos(ang + 0.4), tip[1] - h * Math.sin(ang + 0.4)]])}"/>`);
      });
    }
    p.marks.forEach((m) => {
      if (m.kind === "buttonhole") out.push(`<path style="${st("grain")}"${ns} d="M${m.x - 0.6},${m.y}L${m.x + 0.6},${m.y}"/>`);
      else out.push(`<circle cx="${m.x}" cy="${m.y}" r="${m.kind === "button" ? 0.3 : 0.16}" style="${st("grain")}"${ns}/>`);
    });
    const [x0, y0, x1, y1] = p.bounds;
    const c = centroid(p.outline);
    const lines = [`${p.code}  ${p.name}`, `Size ${state.data.size}`, p.cut, `Fabric: ${p.fabric}`, p.sa].concat(p.note ? [p.note] : []);
    const fs = Math.max(0.25, Math.min(0.8, (x1 - x0) * 0.85 / (0.58 * Math.max(...lines.map((t) => t.length)))));
    lines.forEach((t, i) => out.push(`<text x="${c[0].toFixed(2)}" y="${(c[1] + (i - 1) * fs * 1.25).toFixed(2)}" font-size="${fs.toFixed(2)}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-weight="${i ? "normal" : "bold"}">${esc(t)}</text>`));
    p.labels.forEach((l) => out.push(`<text x="${l.x}" y="${l.y}" font-size="${l.size}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" fill="#333">${esc(l.text)}</text>`));
    return out.join("");
  }

  function pieceSVG(p) {
    const [x0, y0, x1, y1] = p.bounds, m = 1;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${x0 - m} ${y0 - m} ${x1 - x0 + 2 * m} ${y1 - y0 + 2 * m}" preserveAspectRatio="xMidYMid meet">${pieceBody(p, false)}</svg>`;
  }

  function testSquare(x, y) {
    return `<rect x="${x}" y="${y}" width="10" height="10" fill="none" stroke="#111" stroke-width="0.05"/>` +
      `<text x="${x + 5}" y="${y + 5}" font-size="0.6" text-anchor="middle" font-family="DejaVu Sans, sans-serif">10 cm × 10 cm</text>` +
      `<text x="${x + 5}" y="${y + 6}" font-size="0.4" text-anchor="middle" font-family="DejaVu Sans, sans-serif">print at 100 %</text>`;
  }

  // One piece at true size: 1 unit = 1 cm, width given in mm.
  function pieceFileSVG(p) {
    const [x0, y0, x1, y1] = p.bounds, m = 2;
    const W = x1 - x0 + 2 * m + 12, H = Math.max(y1 - y0 + 2 * m, 14);
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${(W * 10).toFixed(1)}mm" height="${(H * 10).toFixed(1)}mm" viewBox="${x0 - m} ${y0 - m} ${W} ${H}">` +
      `<rect x="${x0 - m}" y="${y0 - m}" width="${W}" height="${H}" fill="white"/>${pieceBody(p, true)}${testSquare(x1 + m, y0)}</svg>`;
  }

  function downloadSheet() {
    // simple shelf packing, 110 cm wide (plotter roll)
    const d = state.data, gap = 2, maxW = 110;
    const items = d.pieces.slice().sort((a, b) => (b.bounds[3] - b.bounds[1]) - (a.bounds[3] - a.bounds[1]));
    let x = 0, y = 14, sh = 0, W = 0; const parts = [];
    items.forEach((p) => {
      const [x0, y0, x1, y1] = p.bounds, w = x1 - x0, h = y1 - y0;
      if (x > 0 && x + w > maxW) { x = 0; y += sh + gap; sh = 0; }
      parts.push(`<g transform="translate(${(x - x0 + gap).toFixed(3)},${(y - y0 + gap).toFixed(3)})">${pieceBody(p, true)}</g>`);
      x += w + gap; sh = Math.max(sh, h); W = Math.max(W, x);
    });
    W += gap; const H = y + sh + 2 * gap;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${(W * 10).toFixed(1)}mm" height="${(H * 10).toFixed(1)}mm" viewBox="0 0 ${W} ${H}">` +
      `<rect width="${W}" height="${H}" fill="white"/><text x="2" y="4" font-size="1.4" font-weight="bold" font-family="DejaVu Sans, sans-serif">${esc(d.design + " " + d.title)} — size ${esc(d.size)}</text>` +
      testSquare(W - 12, 1) + parts.join("") + "</svg>";
    download(`${d.design}_${d.size}_all_pieces_1to1.svg`, svg, "image/svg+xml");
  }

  function showPiece(p) {
    state.piece = p;
    $("results").hidden = true; $("pieceView").hidden = false;
    $("pieceTitle").textContent = `${p.code} ${p.name}`;
    $("pieceInfo").textContent = `${p.cut} · ${p.fabric} · ${p.sa}${p.note ? " · " + p.note : ""} · ${(p.bounds[2] - p.bounds[0]).toFixed(1)} × ${(p.bounds[3] - p.bounds[1]).toFixed(1)} cm with allowances`;
    $("pieceBig").innerHTML = pieceSVG(p);
  }

  function download(name, text, type) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type }));
    a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }

  // ------------------------------------------------------------------ projector
  const P = { idx: 0, view: { tx: 0, ty: 0, rot: 0, mirror: false }, tiles: false, tile: 0, grid: false, labels: true, sew: true,
              place: true, lw: 2, invert: false, calib: null, calibMode: false, dragging: -1, lastCorner: 0 };

  function calibKey() { return `dress.calib.${screen.width}x${screen.height}`; }
  function defaultCalib() {
    const w = window.innerWidth, h = window.innerHeight, W = 40, H = 30;
    const s = Math.min(w * 0.6 / W, h * 0.6 / H), ox = (w - W * s) / 2, oy = (h - H * s) / 2;
    return { W, H, dst: [[ox, oy], [ox + W * s, oy], [ox + W * s, oy + H * s], [ox, oy + H * s]] };
  }
  function calibH() { const c = P.calib; return G.homography([[0, 0], [c.W, 0], [c.W, c.H], [0, c.H]], c.dst); }

  function initProjector() {
    const saved = localStorage.getItem(calibKey());
    P.calib = saved ? JSON.parse(saved) : defaultCalib();
    $("projBar").addEventListener("click", (e) => { const a = e.target.dataset.act; if (a) act(a); });
    $("projPiece").onchange = () => { P.idx = +$("projPiece").value; P.tile = 0; fit(); draw(); };
    $("calApplyScale").onclick = () => {
      const m = parseFloat($("calMeasured").value);
      if (!(m > 0)) return;
      const k = 20 / m, c = P.calib, cx = c.dst.reduce((s, p) => s + p[0], 0) / 4, cy = c.dst.reduce((s, p) => s + p[1], 0) / 4;
      c.dst = c.dst.map(([x, y]) => [cx + (x - cx) * k, cy + (y - cy) * k]);
      $("calMeasured").value = ""; draw();
    };
    $("calSave").onclick = () => { readCalSize(); localStorage.setItem(calibKey(), JSON.stringify(P.calib)); P.calibMode = false; $("calibPanel").hidden = true; fit(); draw(); };
    $("calReset").onclick = () => { P.calib = defaultCalib(); readCalSize(); draw(); };
    ["calW", "calH"].forEach((id) => $(id).onchange = () => { readCalSize(); draw(); });
    const svg = $("projSvg");
    svg.addEventListener("pointerdown", (e) => {
      if (!P.calibMode) return;
      const i = P.calib.dst.findIndex(([x, y]) => Math.hypot(x - e.clientX, y - e.clientY) < 30);
      if (i >= 0) { P.dragging = i; P.lastCorner = i; svg.setPointerCapture(e.pointerId); }
    });
    svg.addEventListener("pointermove", (e) => { if (P.dragging >= 0) { P.calib.dst[P.dragging] = [e.clientX, e.clientY]; draw(); } });
    svg.addEventListener("pointerup", () => { P.dragging = -1; });
    window.addEventListener("keydown", onKey);
    window.addEventListener("resize", () => { if (!$("projector").hidden) draw(); });
  }
  function readCalSize() { P.calib.W = parseFloat($("calW").value) || 40; P.calib.H = parseFloat($("calH").value) || 30; }

  function openProjector(i) {
    $("projector").hidden = false;
    $("projPiece").innerHTML = state.data.pieces.map((p, k) => `<option value="${k}">${esc(p.code)} ${esc(p.name)}</option>`).join("");
    P.idx = Math.max(0, i); $("projPiece").value = P.idx; P.tile = 0;
    $("calW").value = P.calib.W; $("calH").value = P.calib.H;
    if (!localStorage.getItem(calibKey())) { P.calibMode = true; $("calibPanel").hidden = false; }
    fit(); draw();
  }

  // Piece extent after mirror/rotation (cm), for fitting and sections.
  function rotatedBounds(p) {
    const f = G.viewMap({ tx: 0, ty: 0, rot: P.view.rot, mirror: P.view.mirror });
    const q = p.outline.map(f), xs = q.map((v) => v[0]), ys = q.map((v) => v[1]);
    return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  }
  const OVERLAP = 3; // cm shared by neighbouring sections
  function tileGrid(p) {
    const [x0, y0, x1, y1] = rotatedBounds(p), c = P.calib;
    const sx = c.W - OVERLAP, sy = c.H - OVERLAP;
    const cols = Math.max(1, Math.ceil((x1 - x0 - OVERLAP) / sx)), rows = Math.max(1, Math.ceil((y1 - y0 - OVERLAP) / sy));
    return { x0, y0, cols, rows, sx, sy };
  }
  function fit() {
    const p = state.data.pieces[P.idx], c = P.calib;
    if (P.tiles) {
      const t = tileGrid(p), n = t.cols * t.rows; P.tile = ((P.tile % n) + n) % n;
      const col = P.tile % t.cols, row = Math.floor(P.tile / t.cols);
      P.view.tx = -t.x0 - col * t.sx; P.view.ty = -t.y0 - row * t.sy;
      $("tileInfo").textContent = `section ${String.fromCharCode(65 + row)}${col + 1} of ${t.rows}×${t.cols}`;
    } else {
      const [x0, y0, x1, y1] = rotatedBounds(p);
      P.view.tx = c.W / 2 - (x0 + x1) / 2; P.view.ty = c.H / 2 - (y0 + y1) / 2;
      $("tileInfo").textContent = "";
    }
  }

  function act(a) {
    if (a === "fit") fit();
    else if (a === "rot") { P.view.rot = (P.view.rot + 90) % 360; fit(); }
    else if (a === "mirror") { P.view.mirror = !P.view.mirror; fit(); }
    else if (a === "tiles") { P.tiles = !P.tiles; P.tile = 0; fit(); }
    else if (a === "nextTile") { P.tile++; P.tiles = true; fit(); }
    else if (a === "prevTile") { P.tile--; P.tiles = true; fit(); }
    else if (a === "grid") P.grid = !P.grid;
    else if (a === "calib") { P.calibMode = !P.calibMode; $("calibPanel").hidden = !P.calibMode; $("helpPanel").hidden = true; }
    else if (a === "help") { $("helpPanel").hidden = !$("helpPanel").hidden; $("calibPanel").hidden = true; P.calibMode = false; }
    else if (a === "full") { const el = $("projector"); (document.fullscreenElement ? document.exitFullscreen() : el.requestFullscreen()).catch(() => {}); }
    else if (a === "close") { $("projector").hidden = true; P.calibMode = false; $("calibPanel").hidden = true; if (document.fullscreenElement) document.exitFullscreen(); return; }
    draw();
  }

  function onKey(e) {
    if ($("projector").hidden || e.target.tagName === "INPUT") return;
    const big = e.shiftKey ? 10 : 1;
    if (P.calibMode && e.key.startsWith("Arrow")) {
      const d = P.calib.dst[P.lastCorner], s = e.shiftKey ? 10 : 1;
      if (e.key === "ArrowLeft") d[0] -= s; if (e.key === "ArrowRight") d[0] += s;
      if (e.key === "ArrowUp") d[1] -= s; if (e.key === "ArrowDown") d[1] += s;
      e.preventDefault(); draw(); return;
    }
    const k = e.key;
    if (k === "ArrowLeft") P.view.tx -= big; else if (k === "ArrowRight") P.view.tx += big;
    else if (k === "ArrowUp") P.view.ty -= big; else if (k === "ArrowDown") P.view.ty += big;
    else if (k === "r" || k === "R") return act("rot");
    else if (k === "m" || k === "M") return act("mirror");
    else if (k === "f" || k === "F") return act("fit");
    else if (k === "t" || k === "T") return act("tiles");
    else if (k === "n" || k === "N") return act("nextTile");
    else if (k === "b" || k === "B") return act("prevTile");
    else if (k === "g" || k === "G") return act("grid");
    else if (k === "c" || k === "C") return act("calib");
    else if (k === "h" || k === "H") return act("help");
    else if (k === "l" || k === "L") P.labels = !P.labels;
    else if (k === "s" || k === "S") P.sew = !P.sew;
    else if (k === "p" || k === "P") P.place = !P.place;
    else if (k === "i" || k === "I") { P.invert = !P.invert; $("projector").classList.toggle("invert", P.invert); }
    else if (k === "+" || k === "=") P.lw = Math.min(8, P.lw + 0.5);
    else if (k === "-") P.lw = Math.max(0.5, P.lw - 0.5);
    else if (k === "PageDown") { P.idx = (P.idx + 1) % state.data.pieces.length; $("projPiece").value = P.idx; P.tile = 0; fit(); }
    else if (k === "PageUp") { P.idx = (P.idx - 1 + state.data.pieces.length) % state.data.pieces.length; $("projPiece").value = P.idx; P.tile = 0; fit(); }
    else if (k === "Escape") return act("close");
    else return;
    e.preventDefault(); draw();
  }

  // Draw everything in screen px: piece (cm) -> table (cm) via the view, table -> screen via H.
  function draw() {
    const svg = $("projSvg"), w = window.innerWidth, h = window.innerHeight;
    svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
    const H = calibH(), V = G.viewMap(P.view), c = P.calib;
    const T = (q) => G.apply(H, q), PT = (q) => T(V(q));
    const ink = P.invert ? "#000" : "#fff", lw = P.lw;
    const line = (pts, stroke, width, dash) => `<path d="${pathD(pts)}" fill="none" stroke="${stroke}" stroke-width="${width}"${dash ? ` stroke-dasharray="${dash}"` : ""}/>`;
    const dense = (a, b, n = 20) => Array.from({ length: n + 1 }, (_, i) => [a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]);
    const out = [];
    // calibrated area (only this area is checked)
    out.push(line([[0, 0], [c.W, 0], [c.W, c.H], [0, c.H], [0, 0]].map(T), P.calibMode ? "#ffd400" : "#444", P.calibMode ? 2 : 1, P.calibMode ? "" : "6,6"));
    if (P.grid || P.calibMode) {
      for (let x = 0; x <= c.W + 1e-6; x += 10) out.push(line(dense([x, 0], [x, c.H]).map(T), "#3a7", 1));
      for (let y = 0; y <= c.H + 1e-6; y += 10) out.push(line(dense([0, y], [c.W, y]).map(T), "#3a7", 1));
    }
    if (P.calibMode) {
      const y = c.H / 2;
      out.push(line(dense([c.W / 2 - 10, y], [c.W / 2 + 10, y]).map(T), "#f33", 3));
      out.push(`<text x="${T([c.W / 2, y])[0]}" y="${T([c.W / 2, y])[1] - 10}" fill="#f33" font-size="16" text-anchor="middle">20 cm</text>`);
      c.dst.forEach(([x, yy], i) => out.push(`<circle cx="${x}" cy="${yy}" r="${i === P.lastCorner ? 12 : 9}" fill="none" stroke="#fff" stroke-width="3"/>`));
      svg.innerHTML = out.join("");
      return;
    }
    const p = state.data.pieces[P.idx];
    const quad = [[0, 0], [c.W, 0], [c.W, c.H], [0, c.H]].map(T);
    out.push(`<clipPath id="calArea"><path d="${pathD(quad, true)}"/></clipPath><g${P.tiles ? ' clip-path="url(#calArea)"' : ""}>`);
    out.push(line(p.outline.concat([p.outline[0]]).map(PT), ink, lw));
    p.edges.forEach((e) => {
      if (e.fold) out.push(line(e.pts.map(PT), "#3cf", lw, `${4 * lw},${2 * lw},${lw},${2 * lw}`));
      else if (P.sew) out.push(line(e.pts.map(PT), "#999", Math.max(1, lw * 0.6), `${3 * lw},${2 * lw}`));
      const s = Math.max(e.sa, 0.6);
      e.notches.forEach(([x, y, nx, ny]) => out.push(line([[x - nx * s, y - ny * s], [x + nx * s, y + ny * s]].map(PT), ink, lw)));
    });
    p.lines.forEach((l) => {
      if (l.style === "place" && !P.place) return;
      const col = { place: "#f0f", fold: "#3cf", gather: "#6d6", adjust: "#fa0" }[l.style] || "#f0f";
      out.push(line(l.pts.map(PT), col, Math.max(1, lw * 0.7), l.style === "adjust" ? "" : `${lw},${2 * lw}`));
    });
    if (p.grain) {
      const [a, b] = p.grain;
      out.push(line([a, b].map(PT), ink, lw));
      [[b, a], [a, b]].forEach(([tip, base]) => {
        const ang = Math.atan2(tip[1] - base[1], tip[0] - base[0]), hh = 1.2;
        out.push(line([[tip[0] - hh * Math.cos(ang - 0.4), tip[1] - hh * Math.sin(ang - 0.4)], tip, [tip[0] - hh * Math.cos(ang + 0.4), tip[1] - hh * Math.sin(ang + 0.4)]].map(PT), ink, lw));
      });
    }
    p.marks.forEach((m) => {
      const q = PT([m.x, m.y]), sc = G.localScale(H, V([m.x, m.y]))[0];
      out.push(`<circle cx="${q[0]}" cy="${q[1]}" r="${(m.kind === "button" ? 0.5 : 0.25) * sc}" fill="none" stroke="${ink}" stroke-width="${lw}"/>`);
    });
    // reference crosses every 10 cm, fixed to the piece (chalk them to join sections)
    const [bx0, by0, bx1, by1] = p.bounds;
    for (let x = Math.ceil(bx0 / 10) * 10; x <= bx1; x += 10)
      for (let y = Math.ceil(by0 / 10) * 10; y <= by1; y += 10) {
        out.push(line([[x - 0.6, y], [x + 0.6, y]].map(PT), "#fd0", 1) + line([[x, y - 0.6], [x, y + 0.6]].map(PT), "#fd0", 1));
        if (P.labels) { const q = PT([x, y]); out.push(`<text x="${q[0] + 4}" y="${q[1] - 4}" fill="#fd0" font-size="11">${x},${y}</text>`); }
      }
    if (P.labels) {
      const cc = centroid(p.outline), q = PT(cc), sc = G.localScale(H, V(cc))[0];
      const fs = Math.max(10, Math.min(28, sc * 0.9));
      [`${p.code} ${p.name}`, `${p.cut} · size ${state.data.size}`, p.sa].forEach((t, i) =>
        out.push(`<text x="${q[0]}" y="${q[1] + i * fs * 1.3}" fill="${ink}" font-size="${fs}" text-anchor="middle" font-family="DejaVu Sans, sans-serif">${esc(t)}</text>`));
      p.labels.forEach((l) => { const r = PT([l.x, l.y]); out.push(`<text x="${r[0]}" y="${r[1]}" fill="#bbb" font-size="${Math.max(9, l.size * sc)}" text-anchor="middle">${esc(l.text)}</text>`); });
    }
    out.push("</g>");
    svg.innerHTML = out.join("");
  }

  // exposed for tests
  window.DressStudio = { state, P, draw, fit, openProjector, pieceFileSVG, run };
  init().catch((e) => status("Cannot start: " + e.message + " — serve the repository root with a web server (see webapp/README.md).", true));
})();
