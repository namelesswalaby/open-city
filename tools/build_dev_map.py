#!/usr/bin/env python3
"""Build a standalone offline HTML development tracker map for Open City 2030.

Reads:
  - mods/base/maps/region.json   (real terrain heights, water, roads, rail, placed blocks)
  - tools/map_sections.json      (22 check-sections, town_extents, done/open states, views)
  - docs/towns/*.md              (spec status: APPROVED / DRAFT / HOLD)
  - git branch -a                (active port/* and agy/* branches)

Writes:
  - .test/dev_map.html           (single self-contained offline HTML5 Canvas map viewer)

Usage:
  python tools/build_dev_map.py [output_path]
"""
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def git_branches():
    try:
        out = subprocess.check_output(
            ["git", "-C", ROOT, "branch", "-a", "--format=%(refname:short)"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return []
    seen = set()
    result = []
    for line in out.splitlines():
        b = line.strip()
        if b.startswith("origin/"):
            b = b[len("origin/"):]
        if (b.startswith("port/") or b.startswith("agy/")) and b not in seen:
            seen.add(b)
            result.append(b)
    return sorted(result)


def town_spec_statuses():
    towns_dir = os.path.join(ROOT, "docs", "towns")
    statuses = {}
    if not os.path.isdir(towns_dir):
        return statuses
    for fn in os.listdir(towns_dir):
        if not fn.endswith(".md"):
            continue
        key = fn[:-3].replace("_spec", "").lower()
        try:
            head = open(os.path.join(towns_dir, fn), encoding="utf-8").read(1500)
        except OSError:
            continue
        up = head.upper()
        if "APPROVED" in up:
            statuses[key] = "approved"
        elif "HOLD" in up or "FLOODED" in up:
            statuses[key] = "hold"
        elif "DRAFT" in up:
            statuses[key] = "draft"
    return statuses


def match_branches_for_section(sec_name, branches):
    matched = []
    for b in branches:
        bl = b.lower()
        if sec_name == "oxgate" and "oxgate" in bl:
            matched.append(b)
        elif sec_name in ("mill", "country_north_west") and ("nw-" in bl or "tolvermill" in bl):
            matched.append(b)
        elif sec_name == "country_south_west" and "sw-" in bl:
            matched.append(b)
        elif sec_name in ("stanehollow", "old_pit") and ("stanehollow" in bl or "oldpit" in bl):
            matched.append(b)
        elif sec_name == "country_north_east" and "damhead" in bl:
            matched.append(b)
    return matched


def simplify_pts(pts, step=2):
    if not pts:
        return []
    if len(pts) <= 6:
        return [[round(p[0], 1), round(p[1], 1)] for p in pts]
    out = [[round(pts[k][0], 1), round(pts[k][1], 1)] for k in range(0, len(pts), step)]
    last = [round(pts[-1][0], 1), round(pts[-1][1], 1)]
    if out[-1] != last:
        out.append(last)
    return out


def build_payload():
    region_path = os.path.join(ROOT, "mods", "base", "maps", "region.json")
    sections_path = os.path.join(ROOT, "tools", "map_sections.json")
    region = json.load(open(region_path, encoding="utf-8"))
    sec_doc = json.load(open(sections_path, encoding="utf-8"))
    branches = git_branches()
    specs = town_spec_statuses()

    # Downsample heights 2x2 (from ~210x202 to ~105x101) for crisp compact offline file
    h_rows = region["heights"]["rows"]
    h_ox, h_oz = region["heights"]["origin"]
    h_ds = []
    for r in range(0, len(h_rows), 2):
        h_ds.append([round(h_rows[r][c], 1) for c in range(0, len(h_rows[r]), 2)])

    ways = []
    for w in region.get("ways", []):
        pts = w.get("points") or w.get("run") or []
        step = 3 if len(pts) > 40 else (2 if len(pts) > 16 else 1)
        ways.append({
            "name": w.get("name", ""),
            "kind": w.get("kind", "country"),
            "pts": simplify_pts(pts, step),
        })

    lines = []
    for l in region.get("lines", []):
        pts = l.get("points") or l.get("run") or []
        stops = []
        for st in l.get("stops", []):
            at = st.get("at") or []
            if len(at) >= 2:
                stops.append({"name": st.get("name", ""), "id": st.get("id", ""), "x": round(at[0], 1), "z": round(at[1], 1)})
        lines.append({
            "name": l.get("name", ""),
            "pts": simplify_pts(pts, 4),
            "stops": stops,
        })

    rivers = [
        {"name": r.get("name", ""), "width": r.get("width", 40), "pts": simplify_pts(r.get("run", []), 2)}
        for r in region.get("rivers", [])
    ]
    canals = [
        {"name": c.get("name", ""), "pts": simplify_pts(c.get("run", []), 2)}
        for c in region.get("canals", [])
    ]
    waters = [
        {"name": w.get("name", ""), "level": w.get("level", 0), "cells": w.get("cells", [])}
        for w in region.get("waters", [])
    ]

    cells = [[c["at"][0], c["at"][1], c["block"]] for c in region.get("cells", [])]

    sections = []
    for s in sec_doc.get("sections", []):
        name = s["name"]
        s_branches = match_branches_for_section(name, branches)
        raw_state = s.get("state", "open")
        dev_status = raw_state
        if raw_state == "done":
            dev_status = "done"
        elif s_branches:
            dev_status = "in_flight"
        elif name in ("stanehollow", "old_pit") and specs.get("stanehollow") == "approved":
            dev_status = "approved"
        elif name == "country_north_east":
            dev_status = "hold"
        sections.append({
            "name": name,
            "title": s.get("title", name),
            "kind": s.get("kind", ""),
            "state": raw_state,
            "dev_status": dev_status,
            "done": s.get("done", {}),
            "squares": s.get("squares", []),
            "branches": s_branches,
            "views": [{"name": v.get("name", ""), "at": v.get("at", [])} for v in s.get("views", []) if len(v.get("at", [])) >= 3],
        })

    town_extents = {}
    for k, v in sec_doc.get("town_extents", {}).items():
        if k.startswith("_"):
            continue
        town_extents[k] = {
            "role": v.get("role", ""),
            "squares": v.get("squares", []),
            "spec": specs.get(k, "hold" if k == "damhead" else "open"),
        }

    return {
        "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "extent": region.get("extent", [-100, -104, 99, 103]),
        "heights": {"origin": [h_ox, h_oz], "step": 2, "rows": h_ds},
        "waters": waters,
        "rivers": rivers,
        "canals": canals,
        "ways": ways,
        "lines": lines,
        "cells": cells,
        "sections": sections,
        "town_extents": town_extents,
        "all_branches": branches,
    }


# === TEMPLATE_START ===
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Open City 2030 — Live Development Map</title>
<style>
  :root {
    --bg: #0E131A;
    --panel: #141B24;
    --border: #253040;
    --text: #E5ECF4;
    --mute: #94A3B8;
    --blue: #3B82F6;
    --green: #10B981;
    --amber: #F59E0B;
    --red: #EF4444;
    --purple: #C084FC;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; height: 100%; width: 100%; overflow: hidden;
    background: var(--bg); color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
    font-size: 13px;
  }
  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
  body { display: flex; flex-direction: column; user-select: none; }

  header {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    gap: 8px; padding: 8px 14px; background: var(--panel); border-bottom: 1px solid var(--border);
    flex-shrink: 0; z-index: 20;
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .dot { width: 10px; height: 10px; border-radius: 50%; background: var(--green); }
  .brand h1 { margin: 0; font-size: 15px; font-weight: 700; letter-spacing: -0.01em; }
  .brand .stamp { font-size: 11px; color: var(--mute); }
  .presets { display: flex; flex-wrap: wrap; gap: 6px; }
  button {
    border: 1px solid var(--border); background: #1C2533; color: var(--text);
    padding: 5px 9px; border-radius: 5px; font-size: 12px; font-weight: 500; cursor: pointer;
  }
  button:hover { background: #263347; }
  button.active { background: var(--blue); border-color: var(--blue); color: #fff; }

  .workspace { position: relative; flex: 1; display: flex; min-height: 0; overflow: hidden; }
  #map-wrap { position: relative; flex: 1; height: 100%; overflow: hidden; cursor: grab; background: #141E26; }
  #map-wrap:active { cursor: grabbing; }
  canvas { display: block; width: 100%; height: 100%; touch-action: none; }

  .zoom-controls {
    position: absolute; top: 12px; right: 12px; display: flex; flex-direction: column; gap: 4px; z-index: 10;
  }
  .zoom-controls button { width: 32px; height: 32px; padding: 0; font-weight: 700; font-size: 15px; }

  .hud {
    position: absolute; bottom: 12px; left: 12px; max-width: 420px; z-index: 10;
    background: rgba(20, 27, 36, 0.93); border: 1px solid var(--border); border-radius: 8px;
    padding: 10px 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.45);
  }
  .hud-top { display: flex; justify-content: space-between; gap: 14px; border-bottom: 1px solid var(--border); padding-bottom: 5px; margin-bottom: 6px; }
  .hud-cell { color: #93C5FD; font-weight: 600; }
  .hud-elev { color: #FCD34D; }
  .hud-title { font-weight: 600; font-size: 13px; }
  .hud-sub { color: var(--mute); font-size: 12px; margin-top: 3px; line-height: 1.4; }

  aside {
    width: 310px; flex-shrink: 0; background: var(--panel); border-left: 1px solid var(--border);
    display: flex; flex-direction: column; overflow: hidden; z-index: 15;
  }
  .aside-scroll { flex: 1; overflow-y: auto; padding: 12px; display: flex; flex-direction: column; gap: 14px; }
  .stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
  .stat { background: #1A2330; border: 1px solid var(--border); border-radius: 6px; padding: 6px; text-align: center; }
  .stat .v { font-size: 16px; font-weight: 700; }
  .stat .k { font-size: 10px; color: var(--mute); margin-top: 2px; }

  .group-title { font-size: 11px; font-weight: 700; color: var(--mute); text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 6px; }
  .toggles { display: flex; flex-direction: column; gap: 5px; }
  .toggles label { display: flex; align-items: center; gap: 8px; cursor: pointer; }
  .toggles input { accent-color: var(--blue); }

  .legend { display: flex; flex-direction: column; gap: 5px; font-size: 12px; }
  .leg-row { display: flex; align-items: center; gap: 8px; }
  .swatch { width: 13px; height: 13px; border-radius: 3px; flex-shrink: 0; }

  .sec-list { display: flex; flex-direction: column; gap: 5px; }
  .sec-item {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 6px 8px; border-radius: 6px; background: #192230; border: 1px solid var(--border);
    cursor: pointer; text-align: left; width: 100%;
  }
  .sec-item:hover { border-color: #475569; background: #202C3D; }
  .sec-name { font-weight: 600; font-size: 12px; color: var(--text); }
  .sec-sub { font-size: 11px; color: var(--mute); margin-top: 1px; }
  .pill { font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 99px; white-space: nowrap; }
  .pill-done { background: rgba(16,185,129,0.2); color: #34D399; border: 1px solid rgba(16,185,129,0.45); }
  .pill-in_flight { background: rgba(245,158,11,0.2); color: #FBBF24; border: 1px solid rgba(245,158,11,0.45); }
  .pill-approved { background: rgba(59,130,246,0.22); color: #60A5FA; border: 1px solid rgba(59,130,246,0.5); }
  .pill-hold { background: rgba(239,68,68,0.2); color: #F87171; border: 1px solid rgba(239,68,68,0.45); }
  .pill-open { background: rgba(148,163,184,0.14); color: #CBD5E1; border: 1px solid rgba(148,163,184,0.3); }

  @media (max-width: 900px) {
    aside { width: 250px; }
  }
</style>
</head>
<body>
  <header>
    <div class="brand">
      <div class="dot"></div>
      <h1>Open City 2030 — Development Map</h1>
      <span id="gen-stamp" class="stamp mono"></span>
    </div>
    <div class="presets">
      <button class="preset active" data-box="-100,99,-104,103">Whole Region</button>
      <button class="preset" data-box="-28,28,-35,20">Downtown &amp; Ring</button>
      <button class="preset" data-box="-84,-54,56,82">Oxgate (SW)</button>
      <button class="preset" data-box="-76,-52,-80,-60">Tolvermill (NW)</button>
      <button class="preset" data-box="55,83,38,64">Stanehollow &amp; Old Pit (SE)</button>
      <button class="preset" data-box="40,99,-82,-28">Damhead (NE)</button>
      <button class="preset" data-box="2,16,48,60">Walaby's Stop</button>
    </div>
  </header>

  <div class="workspace">
    <div id="map-wrap">
      <canvas id="map-canvas"></canvas>
      <div class="zoom-controls">
        <button id="zoom-in" title="Zoom in">+</button>
        <button id="zoom-out" title="Zoom out">&minus;</button>
        <button id="zoom-reset" title="Whole region" class="mono" style="font-size:11px;">ALL</button>
      </div>
      <div class="hud">
        <div class="hud-top mono">
          <span id="hud-cell" class="hud-cell">Hover map to inspect</span>
          <span id="hud-elev" class="hud-elev">-- m</span>
        </div>
        <div id="hud-title" class="hud-title">20.0 &times; 20.8 km Open City Region</div>
        <div id="hud-sub" class="hud-sub">Drag to pan, scroll to zoom, or click any section on the right to jump straight there.</div>
      </div>
    </div>

    <aside>
      <div class="aside-scroll">
        <div class="stats" id="stats-row"></div>

        <div>
          <div class="group-title">Layers</div>
          <div class="toggles">
            <label><input id="lyr-terrain" type="checkbox" checked> Terrain Relief</label>
            <label><input id="lyr-water" type="checkbox" checked> Rivers, Canal &amp; Reservoirs</label>
            <label><input id="lyr-roads" type="checkbox" checked> Roads &amp; Rail Lines</label>
            <label><input id="lyr-blocks" type="checkbox" checked> Placed Blocks (<span id="blk-count">0</span>)</label>
            <label><input id="lyr-sections" type="checkbox" checked> Section Status Overlays</label>
            <label><input id="lyr-extents" type="checkbox" checked> Town Planning Extents</label>
            <label><input id="lyr-views" type="checkbox"> Camera View Spots</label>
            <label><input id="lyr-grid" type="checkbox"> 1 km / 100 m Grid</label>
          </div>
        </div>

        <div>
          <div class="group-title">Status Key</div>
          <div class="legend">
            <div class="leg-row"><span class="swatch" style="background:rgba(16,185,129,0.45);border:1px solid #34D399;"></span> Done on <code>main</code></div>
            <div class="leg-row"><span class="swatch" style="background:rgba(245,158,11,0.42);border:1px solid #FBBF24;"></span> Active <code>port/*</code> / <code>agy/*</code> Branch</div>
            <div class="leg-row"><span class="swatch" style="background:rgba(59,130,246,0.45);border:1px solid #60A5FA;"></span> Spec Approved (Ready to Build)</div>
            <div class="leg-row"><span class="swatch" style="background:rgba(239,68,68,0.38);border:1px solid #F87171;"></span> On Hold (Needs Survey)</div>
            <div class="leg-row"><span class="swatch" style="background:rgba(148,163,184,0.16);border:1px solid #64748B;"></span> Open / Queued</div>
          </div>
        </div>

        <div>
          <div class="group-title">Sections (Click to Focus)</div>
          <div class="sec-list" id="sec-list"></div>
        </div>
      </div>
    </aside>
  </div>

<script>
const DATA = /*__DEV_MAP_DATA__*/{};

const STATUS_STYLE = {
  done:      { fill: 'rgba(16, 185, 129, 0.24)', stroke: '#34D399', label: 'DONE' },
  in_flight: { fill: 'rgba(245, 158, 11, 0.22)', stroke: '#FBBF24', label: 'IN FLIGHT' },
  approved:  { fill: 'rgba(59, 130, 246, 0.28)', stroke: '#60A5FA', label: 'APPROVED' },
  hold:      { fill: 'rgba(239, 68, 68, 0.22)',  stroke: '#F87171', label: 'HOLD' },
  open:      { fill: 'rgba(148, 163, 184, 0.08)', stroke: '#64748B', label: 'OPEN' }
};

const state = {
  cx: 0, cz: 0, scale: 0.035,
  layers: { terrain: true, water: true, roads: true, blocks: true, sections: true, extents: true, views: false, grid: false },
  dragging: false, lastX: 0, lastY: 0,
  hover: null, selectedSection: null
};

const canvas = document.getElementById('map-canvas');
const wrap = document.getElementById('map-wrap');
const ctx = canvas.getContext('2d');

// Index placed blocks for fast hover lookup
const cellLookup = new Map();
for (const [i, j, blk] of DATA.cells) {
  cellLookup.set(`${i},${j}`, blk);
}

// Pre-render real terrain elevation bitmap onto an offscreen canvas for 60 FPS pan/zoom
const terrainCanvas = document.createElement('canvas');
const hRows = DATA.heights.rows;
const hCols = hRows[0].length;
terrainCanvas.width = hCols;
terrainCanvas.height = hRows.length;
const tCtx = terrainCanvas.getContext('2d');
const imgData = tCtx.createImageData(hCols, hRows.length);
for (let r = 0; r < hRows.length; r++) {
  for (let c = 0; c < hCols; c++) {
    const h = hRows[r][c];
    const idx = (r * hCols + c) * 4;
    if (h < 0) {
      imgData.data[idx] = 28; imgData.data[idx + 1] = 68; imgData.data[idx + 2] = 104; imgData.data[idx + 3] = 255;
    } else {
      const t = Math.max(0, Math.min(1, h / 120));
      imgData.data[idx]     = Math.round(30 + t * 92);
      imgData.data[idx + 1] = Math.round(52 + t * 72);
      imgData.data[idx + 2] = Math.round(42 + t * 50);
      imgData.data[idx + 3] = 255;
    }
  }
}
tCtx.putImageData(imgData, 0, 0);

function blockColor(blk) {
  const b = blk.toLowerCase();
  if (b.includes('walaby')) return '#F59E0B';
  if (b.includes('oxgate')) return '#34D399';
  if (b.includes('mill') || b.includes('tolver')) return '#38BDF8';
  if (b.includes('quarry') || b.includes('stanehollow') || b.includes('old_pit')) return '#FB923C';
  if (b.includes('branches') || b.includes('dam')) return '#A78BFA';
  return '#60A5FA';
}

function elevationAt(i, j) {
  const step = DATA.heights.step || 2;
  const r = Math.round((j - DATA.heights.origin[1]) / step);
  const c = Math.round((i - DATA.heights.origin[0]) / step);
  if (r < 0 || r >= hRows.length || c < 0 || c >= hCols) return null;
  return hRows[r][c];
}

function sectionAt(i, j) {
  for (const s of DATA.sections) {
    for (const [i0, j0, i1, j1] of s.squares) {
      if (i >= i0 && i <= i1 && j >= j0 && j <= j1) return s;
    }
  }
  return null;
}

function worldToScreen(wx, wz) {
  return [
    canvas.clientWidth / 2 + (wx - state.cx) * state.scale,
    canvas.clientHeight / 2 + (wz - state.cz) * state.scale
  ];
}

function screenToWorld(sx, sy) {
  return [
    state.cx + (sx - canvas.clientWidth / 2) / state.scale,
    state.cz + (sy - canvas.clientHeight / 2) / state.scale
  ];
}

function fitBox(i0, i1, j0, j1) {
  const w = wrap.clientWidth || 900, h = wrap.clientHeight || 640;
  const minX = (i0 - 0.5) * 100, maxX = (i1 + 0.5) * 100;
  const minZ = (j0 - 0.5) * 100, maxZ = (j1 + 0.5) * 100;
  state.cx = (minX + maxX) / 2;
  state.cz = (minZ + maxZ) / 2;
  state.scale = Math.min((w - 60) / (maxX - minX), (h - 60) / (maxZ - minZ));
  draw();
}

function draw() {
  const dpr = window.devicePixelRatio || 1;
  const w = wrap.clientWidth, h = wrap.clientHeight;
  if (canvas.width !== Math.floor(w * dpr) || canvas.height !== Math.floor(h * dpr)) {
    canvas.width = Math.floor(w * dpr);
    canvas.height = Math.floor(h * dpr);
  }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.fillStyle = '#0E141B';
  ctx.fillRect(0, 0, w, h);

  const cellPx = 100 * state.scale;

  // 1. Terrain bitmap
  if (state.layers.terrain) {
    const [x0, y0] = worldToScreen((DATA.heights.origin[0] - 0.5) * 100, (DATA.heights.origin[1] - 0.5) * 100);
    const bw = hCols * (DATA.heights.step || 2) * cellPx;
    const bh = hRows.length * (DATA.heights.step || 2) * cellPx;
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(terrainCanvas, x0, y0, bw, bh);
  }

  // 2. Water (reservoirs, rivers, canals)
  if (state.layers.water) {
    ctx.fillStyle = '#2563EB';
    for (const wt of DATA.waters) {
      for (const [ci, cj] of wt.cells) {
        const [sx, sy] = worldToScreen((ci - 0.5) * 100, (cj - 0.5) * 100);
        ctx.fillRect(sx, sy, Math.max(1.5, cellPx + 0.6), Math.max(1.5, cellPx + 0.6));
      }
    }
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (const rv of DATA.rivers) {
      ctx.beginPath();
      rv.pts.forEach(([x, z], idx) => {
        const [sx, sy] = worldToScreen(x, z);
        if (idx === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
      });
      ctx.strokeStyle = '#3B82F6';
      ctx.lineWidth = Math.max(2, (rv.width || 50) * state.scale);
      ctx.stroke();
    }
    for (const cn of DATA.canals) {
      ctx.beginPath();
      cn.pts.forEach(([x, z], idx) => {
        const [sx, sy] = worldToScreen(x, z);
        if (idx === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
      });
      ctx.strokeStyle = '#60A5FA';
      ctx.lineWidth = Math.max(1.5, 22 * state.scale);
      ctx.stroke();
    }
  }

  // 3. Optional Grid
  if (state.layers.grid) {
    const stepCells = cellPx >= 12 ? 1 : 10;
    ctx.strokeStyle = stepCells === 1 ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.12)';
    ctx.lineWidth = 1;
    for (let i = -100; i <= 100; i += stepCells) {
      const [sx, sy1] = worldToScreen((i - 0.5) * 100, -10450);
      const [, sy2] = worldToScreen((i - 0.5) * 100, 10350);
      ctx.beginPath(); ctx.moveTo(sx, sy1); ctx.lineTo(sx, sy2); ctx.stroke();
    }
    for (let j = -100; j <= 100; j += stepCells) {
      const [sx1, sy] = worldToScreen(-10050, (j - 0.5) * 100);
      const [sx2] = worldToScreen(9950, (j - 0.5) * 100);
      ctx.beginPath(); ctx.moveTo(sx1, sy); ctx.lineTo(sx2, sy); ctx.stroke();
    }
  }

  // 4. Section Status Overlays
  if (state.layers.sections) {
    for (let k = DATA.sections.length - 1; k >= 0; k--) {
      const s = DATA.sections[k];
      if (!s.squares.length) continue;
      const st = STATUS_STYLE[s.dev_status] || STATUS_STYLE.open;
      const isSel = state.selectedSection === s.name;
      for (const [i0, j0, i1, j1] of s.squares) {
        const [x1, y1] = worldToScreen((i0 - 0.5) * 100, (j0 - 0.5) * 100);
        const [x2, y2] = worldToScreen((i1 + 0.5) * 100, (j1 + 0.5) * 100);
        ctx.fillStyle = st.fill;
        ctx.fillRect(x1, y1, x2 - x1, y2 - y1);
        ctx.strokeStyle = isSel ? '#FFFFFF' : st.stroke;
        ctx.lineWidth = isSel ? 2.5 : 1.2;
        ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
      }
    }
  }

  // 5. Town Planning Extents
  if (state.layers.extents) {
    ctx.save();
    ctx.setLineDash([6, 4]);
    for (const [name, ex] of Object.entries(DATA.town_extents)) {
      const col = ex.spec === 'approved' ? '#60A5FA' : (ex.spec === 'hold' ? '#F87171' : '#E2E8F0');
      for (const [i0, j0, i1, j1] of ex.squares) {
        const [x1, y1] = worldToScreen((i0 - 0.5) * 100, (j0 - 0.5) * 100);
        const [x2, y2] = worldToScreen((i1 + 0.5) * 100, (j1 + 0.5) * 100);
        ctx.strokeStyle = col;
        ctx.lineWidth = 1.8;
        ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
      }
    }
    ctx.restore();
  }

  // 6. Placed Blocks (949 cells on main)
  if (state.layers.blocks) {
    const pad = cellPx >= 6 ? 0.6 : 0;
    const sz = Math.max(2, cellPx - pad * 2);
    for (const [i, j, blk] of DATA.cells) {
      const [sx, sy] = worldToScreen((i - 0.5) * 100, (j - 0.5) * 100);
      if (sx + sz < 0 || sy + sz < 0 || sx > w || sy > h) continue;
      ctx.fillStyle = blockColor(blk);
      ctx.fillRect(sx + pad, sy + pad, sz, sz);
    }
  }

  // 7. Roads & Rail Lines
  if (state.layers.roads) {
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (const way of DATA.ways) {
      if (way.kind === 'country' && state.scale < 0.028) continue;
      ctx.beginPath();
      way.pts.forEach(([x, z], idx) => {
        const [sx, sy] = worldToScreen(x, z);
        if (idx === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
      });
      if (way.kind === 'motorway') {
        ctx.strokeStyle = '#EA580C'; ctx.lineWidth = Math.max(2.2, 22 * state.scale);
      } else if (way.kind === 'avenue' || way.kind === 'main_street') {
        ctx.strokeStyle = '#F8FAFC'; ctx.lineWidth = Math.max(1.2, 12 * state.scale);
      } else if (way.kind === 'dirt_track') {
        ctx.strokeStyle = '#D97706'; ctx.lineWidth = Math.max(1.2, 10 * state.scale);
      } else {
        ctx.strokeStyle = 'rgba(203, 213, 225, 0.55)'; ctx.lineWidth = Math.max(0.8, 7 * state.scale);
      }
      ctx.stroke();
    }

    // Rail lines & stops
    ctx.save();
    for (const ln of DATA.lines) {
      ctx.beginPath();
      ln.pts.forEach(([x, z], idx) => {
        const [sx, sy] = worldToScreen(x, z);
        if (idx === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
      });
      ctx.strokeStyle = '#C084FC';
      ctx.lineWidth = Math.max(1.8, 10 * state.scale);
      ctx.setLineDash([6, 4]);
      ctx.stroke();
      ctx.setLineDash([]);
      for (const st of ln.stops) {
        const [sx, sy] = worldToScreen(st.x, st.z);
        ctx.beginPath(); ctx.arc(sx, sy, 3.8, 0, Math.PI * 2);
        ctx.fillStyle = '#E9D5FF'; ctx.fill();
        ctx.strokeStyle = '#1E1B4B'; ctx.lineWidth = 1.2; ctx.stroke();
      }
    }
    ctx.restore();
  }

  // 8. Optional Camera View Spots
  if (state.layers.views) {
    for (const s of DATA.sections) {
      for (const v of s.views) {
        const [sx, sy] = worldToScreen(v.at[0], v.at[2]);
        ctx.beginPath(); ctx.arc(sx, sy, 3.2, 0, Math.PI * 2);
        ctx.fillStyle = '#FDE047'; ctx.fill();
      }
    }
  }

  // 9. Key Landmark Labels
  const anchors = [
    { x: -150, z: -450, text: 'Downtown / The Plat' },
    { x: -6900, z: 6800, text: 'Oxgate (DONE)' },
    { x: -6400, z: -7000, text: 'Tolvermill (NW IN FLIGHT)' },
    { x: 7150, z: 5450, text: 'Stanehollow (v3 APPROVED)' },
    { x: 6000, z: 4565, text: 'The Old Pit' },
    { x: 6500, z: -5000, text: 'Damhead (HOLD)' },
    { x: 800, z: 5400, text: "Walaby's Stop" }
  ];
  ctx.textAlign = 'center';
  ctx.font = '600 12px -apple-system, BlinkMacSystemFont, sans-serif';
  for (const a of anchors) {
    const [sx, sy] = worldToScreen(a.x, a.z);
    if (sx < -60 || sx > w + 60 || sy < -30 || sy > h + 30) continue;
    const tw = ctx.measureText(a.text).width;
    ctx.fillStyle = 'rgba(14, 19, 26, 0.82)';
    ctx.fillRect(sx - tw / 2 - 5, sy - 11, tw + 10, 16);
    ctx.fillStyle = '#F8FAFC';
    ctx.fillText(a.text, sx, sy + 1);
  }
  ctx.textAlign = 'left';

  // 10. Hover Cell Box
  if (state.hover) {
    const [sx, sy] = worldToScreen((state.hover.i - 0.5) * 100, (state.hover.j - 0.5) * 100);
    ctx.strokeStyle = '#FFFFFF';
    ctx.lineWidth = 2;
    ctx.strokeRect(sx, sy, Math.max(4, cellPx), Math.max(4, cellPx));
  }
}

function initUI() {
  document.getElementById('gen-stamp').textContent = `Updated ${DATA.generated_at}`;
  document.getElementById('blk-count').textContent = DATA.cells.length;

  const counts = { done: 0, in_flight: 0, approved: 0, open: 0 };
  DATA.sections.forEach(s => {
    if (counts[s.dev_status] !== undefined) counts[s.dev_status]++;
  });
  document.getElementById('stats-row').innerHTML = `
    <div class="stat"><div class="v" style="color:#34D399">${counts.done}</div><div class="k">Done</div></div>
    <div class="stat"><div class="v" style="color:#FBBF24">${counts.in_flight}</div><div class="k">In Flight</div></div>
    <div class="stat"><div class="v" style="color:#60A5FA">${counts.approved}</div><div class="k">Approved</div></div>
    <div class="stat"><div class="v">${DATA.cells.length}</div><div class="k">Blocks</div></div>
  `;

  const list = document.getElementById('sec-list');
  DATA.sections.filter(s => s.squares.length > 0).forEach(s => {
    const btn = document.createElement('button');
    btn.className = 'sec-item';
    const st = STATUS_STYLE[s.dev_status] || STATUS_STYLE.open;
    const brTxt = s.branches.length ? `${s.branches.length} branch${s.branches.length > 1 ? 'es' : ''}` : s.kind;
    btn.innerHTML = `
      <div>
        <div class="sec-name">${s.name}</div>
        <div class="sec-sub">${brTxt}</div>
      </div>
      <span class="pill pill-${s.dev_status}">${st.label}</span>
    `;
    btn.addEventListener('click', () => {
      state.selectedSection = s.name;
      const [i0, j0, i1, j1] = s.squares[0];
      fitBox(i0 - 2, i1 + 2, j0 - 2, j1 + 2);
      document.getElementById('hud-title').textContent = `${s.name} — ${s.title}`;
      document.getElementById('hud-sub').textContent = s.branches.length
        ? `Active branches: ${s.branches.join(', ')}`
        : `Status: ${st.label} (${Object.keys(s.done).length} completed items recorded)`;
    });
    list.appendChild(btn);
  });

  document.querySelectorAll('.preset').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.preset').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const [i0, i1, j0, j1] = btn.dataset.box.split(',').map(Number);
      state.selectedSection = null;
      fitBox(i0, i1, j0, j1);
    });
  });

  ['terrain','water','roads','blocks','sections','extents','views','grid'].forEach(k => {
    document.getElementById(`lyr-${k}`).addEventListener('change', e => {
      state.layers[k] = e.target.checked;
      draw();
    });
  });

  document.getElementById('zoom-in').addEventListener('click', () => { state.scale = Math.min(1.5, state.scale * 1.3); draw(); });
  document.getElementById('zoom-out').addEventListener('click', () => { state.scale = Math.max(0.018, state.scale / 1.3); draw(); });
  document.getElementById('zoom-reset').addEventListener('click', () => fitBox(-100, 99, -104, 103));
}

canvas.addEventListener('pointerdown', e => {
  state.dragging = true; state.lastX = e.clientX; state.lastY = e.clientY;
  canvas.setPointerCapture(e.pointerId);
});
canvas.addEventListener('pointermove', e => {
  const rect = canvas.getBoundingClientRect();
  const sx = e.clientX - rect.left, sy = e.clientY - rect.top;
  if (state.dragging) {
    state.cx -= (e.clientX - state.lastX) / state.scale;
    state.cz -= (e.clientY - state.lastY) / state.scale;
    state.lastX = e.clientX; state.lastY = e.clientY;
    draw();
  } else {
    const [wx, wz] = screenToWorld(sx, sy);
    const i = Math.round(wx / 100), j = Math.round(wz / 100);
    if (i < -100 || i > 99 || j < -104 || j > 103) return;
    state.hover = { i, j };
    const elev = elevationAt(i, j);
    const blk = cellLookup.get(`${i},${j}`);
    const sec = sectionAt(i, j);
    document.getElementById('hud-cell').textContent = `[${i}, ${j}]  (${Math.round(wx)} m, ${Math.round(wz)} m)`;
    document.getElementById('hud-elev').textContent = elev !== null ? `${elev.toFixed(1)} m` : '-- m';
    document.getElementById('hud-title').textContent = blk ? `Block: ${blk}` : (sec ? `Section: ${sec.name}` : 'Open Country');
    const secInfo = sec ? `Section: ${sec.name} (${sec.dev_status.toUpperCase()})` : 'Outside named section';
    const brInfo = sec && sec.branches.length ? ` | Branches: ${sec.branches.join(', ')}` : '';
    document.getElementById('hud-sub').textContent = secInfo + brInfo;
    draw();
  }
});
canvas.addEventListener('pointerup', () => { state.dragging = false; });
canvas.addEventListener('pointercancel', () => { state.dragging = false; });
canvas.addEventListener('wheel', e => {
  e.preventDefault();
  const rect = canvas.getBoundingClientRect();
  const sx = e.clientX - rect.left, sy = e.clientY - rect.top;
  const [wx, wz] = screenToWorld(sx, sy);
  const f = e.deltaY < 0 ? 1.2 : 1 / 1.2;
  state.scale = Math.max(0.018, Math.min(1.5, state.scale * f));
  state.cx = wx - (sx - canvas.clientWidth / 2) / state.scale;
  state.cz = wz - (sy - canvas.clientHeight / 2) / state.scale;
  draw();
}, { passive: false });

window.addEventListener('resize', draw);
window.addEventListener('load', () => { initUI(); fitBox(-100, 99, -104, 103); });
</script>
</body>
</html>
"""
# === TEMPLATE_END ===


def main(argv):
    out_path = argv[1] if len(argv) > 1 else os.path.join(ROOT, ".test", "dev_map.html")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    payload = build_payload()
    html = HTML_TEMPLATE.replace("/*__DEV_MAP_DATA__*/{}", json.dumps(payload, separators=(",", ":")))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"DEV_MAP: wrote {os.path.abspath(out_path)} ({len(html):,} bytes, {len(payload['cells'])} blocks, {len(payload['sections'])} sections)")


if __name__ == "__main__":
    main(sys.argv)
