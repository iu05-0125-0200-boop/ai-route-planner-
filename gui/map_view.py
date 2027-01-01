import json
from data.map_data import NODES, EDGES


def render_animated_map_html(
    path, blocked_set, multiplier, algo_name="A* Search", nodes=None, edges=None, visited_order=None
):
    """Generates a dark-themed, animated, zoomable & pannable SVG route map with live BFS/DFS exploration."""
    if nodes is None:
        nodes = NODES
    if edges is None:
        edges = EDGES

    road_color = "#22c55e" if multiplier <= 1.2 else "#f59e0b" if multiplier <= 1.9 else "#ef4444"
    traffic_label = "Clear" if multiplier <= 1.2 else "Moderate" if multiplier <= 1.9 else "Heavy"

    # Normalize coordinates into SVG canvas (900 x 440) with generous padding
    xs = [coord[0] for coord in nodes.values()]
    ys = [coord[1] for coord in nodes.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    width, height = 900, 440
    pad_x, pad_y = 85, 60

    def to_svg(name):
        x, y = nodes[name]
        sx = pad_x + ((x - min_x) / (max_x - min_x or 1)) * (width - 2 * pad_x)
        sy = height - (pad_y + ((y - min_y) / (max_y - min_y or 1)) * (height - 2 * pad_y))
        return round(sx, 1), round(sy, 1)

    svg_nodes = {name: to_svg(name) for name in nodes}

    path_edges = set()
    if path and len(path) > 1:
        for i in range(len(path) - 1):
            path_edges.add((path[i], path[i + 1]))
            path_edges.add((path[i + 1], path[i]))

    # Build Edges SVG
    edges_svg = []
    for u, v, dist_km, speed_kmh in edges:
        x1, y1 = svg_nodes[u]
        x2, y2 = svg_nodes[v]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        t_min = round((dist_km / speed_kmh) * 60 * multiplier, 1)

        if (u, v) in blocked_set or (v, u) in blocked_set:
            edges_svg.append(
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                f'stroke="#64748b" stroke-width="3" stroke-dasharray="8,7" />'
                f'<rect x="{mx-30}" y="{my-11}" width="60" height="22" rx="6" fill="#450a0a" stroke="#ef4444" stroke-width="1"/>'
                f'<text x="{mx}" y="{my+4}" fill="#fca5a5" font-size="10" font-weight="700" text-anchor="middle">BLOCKED</text>'
            )
        elif (u, v) in path_edges:
            edges_svg.append(
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                f'stroke="#1e293b" stroke-width="9" stroke-linecap="round" />'
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                f'stroke="#38bdf8" stroke-width="4" stroke-opacity="0.35" stroke-linecap="round" />'
                f'<rect x="{mx-22}" y="{my-11}" width="44" height="22" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="1.2"/>'
                f'<text x="{mx}" y="{my+4}" fill="#7dd3fc" font-size="11" font-weight="700" text-anchor="middle">{t_min}m</text>'
            )
        else:
            edges_svg.append(
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                f'stroke="{road_color}" stroke-width="2.6" stroke-opacity="0.55" stroke-linecap="round" />'
                f'<rect x="{mx-20}" y="{my-10}" width="40" height="20" rx="5" fill="#0f172a" fill-opacity="0.88" stroke="#334155" stroke-width="1"/>'
                f'<text x="{mx}" y="{my+4}" fill="#cbd5e1" font-size="10.5" font-weight="600" text-anchor="middle">{t_min}m</text>'
            )

    # Build Nodes SVG
    nodes_svg = []
    for name, (x, y) in svg_nodes.items():
        if path and name == path[0]:
            fill, glow, r = "#22c55e", "#22c55e", 13
        elif path and name == path[-1]:
            fill, glow, r = "#ef4444", "#ef4444", 13
        elif path and name in path:
            fill, glow, r = "#38bdf8", "#38bdf8", 11
        else:
            fill, glow, r = "#475569", "none", 9

        nodes_svg.append(
            f'<g class="node">'
            f'  <circle cx="{x}" cy="{y}" r="{r+6}" fill="{glow}" opacity="0.22" />'
            f'  <circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="#0f172a" stroke-width="2.5" />'
            f'  <text x="{x}" y="{y - r - 9}" fill="#f1f5f9" font-size="13" font-weight="700" text-anchor="middle">{name}</text>'
            f'</g>'
        )

    path_coords = [{"name": n, "x": svg_nodes[n][0], "y": svg_nodes[n][1]} for n in (path or [])]
    path_json = json.dumps(path_coords)

    visited_coords = [
        {"name": n, "x": svg_nodes[n][0], "y": svg_nodes[n][1]}
        for n in (visited_order or [])
        if n in svg_nodes
    ]
    visited_json = json.dumps(visited_coords)

    html = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: transparent;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    color: #e2e8f0;
  }}
  .card {{
    background: linear-gradient(145deg, #0b1120, #111827);
    border: 1px solid #1e293b;
    border-radius: 16px;
    padding: 14px 18px 12px;
    box-shadow: 0 12px 32px rgba(0,0,0,0.45);
  }}
  .header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .title {{
    font-size: 16px;
    font-weight: 700;
    color: #f8fafc;
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }}
  .badge {{
    font-size: 11px;
    padding: 3px 9px;
    border-radius: 999px;
    background: rgba(56,189,248,0.14);
    border: 1px solid rgba(56,189,248,0.4);
    color: #7dd3fc;
    font-weight: 600;
  }}
  .badge-traffic {{
    background: rgba(255,255,255,0.06);
    border-color: {road_color};
    color: {road_color};
  }}
  .controls {{
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  button {{
    background: #1e293b;
    color: #f1f5f9;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 5px 11px;
    font-weight: 700;
    font-size: 12.5px;
    cursor: pointer;
    transition: transform 0.12s, background 0.15s;
  }}
  button:hover {{ background: #334155; transform: translateY(-1px); }}
  .btn-play {{
    background: #0ea5e9;
    color: #0b1120;
    border: none;
    padding: 6px 13px;
  }}
  .btn-play:hover {{ background: #38bdf8; }}
  .svg-wrap {{
    width: 100%;
    height: 430px;
    border-radius: 12px;
    overflow: hidden;
    background: radial-gradient(circle at 50% 45%, #111c33 0%, #090e1a 100%);
    border: 1px solid #1e293b;
    cursor: grab;
    user-select: none;
  }}
  .svg-wrap:active {{ cursor: grabbing; }}
  svg {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .status {{
    font-size: 12.5px;
    color: #94a3b8;
    margin-top: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .status strong {{ color: #38bdf8; }}
  .legend {{
    display: flex;
    gap: 14px;
    font-size: 11.5px;
    color: #94a3b8;
    flex-wrap: wrap;
  }}
  .dot {{
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    margin-right: 4px;
  }}
</style>
</head>
<body>
<div class="card">
  <div class="header">
    <div class="title">
      Live Route Map
      <span class="badge">{algo_name}</span>
      <span class="badge badge-traffic">Traffic: {traffic_label} ({multiplier}x)</span>
    </div>
    <div class="controls">
      <button onclick="zoom(0.8)" title="Zoom In">＋</button>
      <button onclick="zoom(1.25)" title="Zoom Out">－</button>
      <button onclick="resetView()" title="Reset View">⟲ Reset</button>
      <button class="btn-play" onclick="startAnimation()">▶ Replay Route</button>
    </div>
  </div>

  <div class="svg-wrap" id="svgWrap">
    <svg id="mapSvg" viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet">
      <defs>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="4" result="coloredBlur"/>
          <feMerge>
            <feMergeNode in="coloredBlur"/>
            <feMergeNode in="SourceGraphic"/>
          </feMerge>
        </filter>
      </defs>

      {"".join(edges_svg)}

      <polyline id="trail" fill="none" stroke="#38bdf8" stroke-width="5.5"
                stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" points="" />

      <g id="visitedLayer"></g>

      {"".join(nodes_svg)}

      <g id="traveler" style="display:none;" filter="url(#glow)">
        <circle r="13" fill="#38bdf8" opacity="0.28">
          <animate attributeName="r" values="10;18;10" dur="1.1s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.45;0.1;0.45" dur="1.1s" repeatCount="indefinite"/>
        </circle>
        <circle r="7" fill="#facc15" stroke="#ffffff" stroke-width="2" />
      </g>
    </svg>
  </div>

  <div class="status">
    <div id="statusText">Tip: Scroll to zoom, drag to pan.</div>
    <div class="legend">
      <span><span class="dot" style="background:#22c55e"></span>Start</span>
      <span><span class="dot" style="background:#ef4444"></span>Goal</span>
      <span><span class="dot" style="background:#a855f7"></span>Visited (BFS/DFS)</span>
      <span><span class="dot" style="background:#38bdf8"></span>Optimal Path</span>
      <span><span class="dot" style="background:#facc15"></span>Moving Node</span>
    </div>
  </div>
</div>

<script>
  const path = {path_json};
  const visitedOrder = {visited_json};
  const svg = document.getElementById("mapSvg");
  const svgWrap = document.getElementById("svgWrap");
  const traveler = document.getElementById("traveler");
  const trail = document.getElementById("trail");
  const visitedLayer = document.getElementById("visitedLayer");
  const statusText = document.getElementById("statusText");
  let animFrame = null;
  let visitTimer = null;

  // --- Zoom & Pan State ---
  const initBox = {{ x: 0, y: 0, w: {width}, h: {height} }};
  let vb = {{ ...initBox }};
  let isPanning = false;
  let startPt = {{ x: 0, y: 0 }};

  function updateViewBox() {{
    svg.setAttribute("viewBox", `${{vb.x}} ${{vb.y}} ${{vb.w}} ${{vb.h}}`);
  }}

  function zoom(factor) {{
    const cx = vb.x + vb.w / 2;
    const cy = vb.y + vb.h / 2;
    const newW = Math.min(Math.max(vb.w * factor, 200), initBox.w * 2.5);
    const newH = Math.min(Math.max(vb.h * factor, 100), initBox.h * 2.5);
    vb.x = cx - newW / 2;
    vb.y = cy - newH / 2;
    vb.w = newW;
    vb.h = newH;
    updateViewBox();
  }}

  function resetView() {{
    vb = {{ ...initBox }};
    updateViewBox();
  }}

  svgWrap.addEventListener("wheel", (e) => {{
    e.preventDefault();
    zoom(e.deltaY > 0 ? 1.15 : 0.87);
  }}, {{ passive: false }});

  svgWrap.addEventListener("mousedown", (e) => {{
    isPanning = true;
    startPt = {{ x: e.clientX, y: e.clientY }};
  }});

  window.addEventListener("mousemove", (e) => {{
    if (!isPanning) return;
    const rect = svgWrap.getBoundingClientRect();
    const dx = (e.clientX - startPt.x) * (vb.w / rect.width);
    const dy = (e.clientY - startPt.y) * (vb.h / rect.height);
    vb.x -= dx;
    vb.y -= dy;
    startPt = {{ x: e.clientX, y: e.clientY }};
    updateViewBox();
  }});

  window.addEventListener("mouseup", () => {{
    isPanning = false;
  }});

  // --- Step 1: BFS / DFS Exploration Animation ---
  function startAnimation() {{
    if (animFrame) cancelAnimationFrame(animFrame);
    if (visitTimer) clearTimeout(visitTimer);
    visitedLayer.innerHTML = "";
    trail.setAttribute("points", "");
    traveler.style.display = "none";

    if (visitedOrder && visitedOrder.length > 0) {{
      let vIdx = 0;
      function showNextVisited() {{
        if (vIdx >= visitedOrder.length) {{
          animateFinalPath();
          return;
        }}
        const node = visitedOrder[vIdx];
        const g = document.createElementNS("http://www.w3.org/2000/svg", "g");

        const c = document.createElementNS("http://www.w3.org/2000/svg", "circle");
        c.setAttribute("cx", node.x);
        c.setAttribute("cy", node.y);
        c.setAttribute("r", 17);
        c.setAttribute("fill", "none");
        c.setAttribute("stroke", "#a855f7");
        c.setAttribute("stroke-width", "3");
        g.appendChild(c);

        const t = document.createElementNS("http://www.w3.org/2000/svg", "text");
        t.setAttribute("x", node.x);
        t.setAttribute("y", node.y + 29);
        t.setAttribute("fill", "#d8b4fe");
        t.setAttribute("font-size", "11");
        t.setAttribute("font-weight", "700");
        t.setAttribute("text-anchor", "middle");
        t.textContent = `#${{vIdx + 1}}`;
        g.appendChild(t);

        visitedLayer.appendChild(g);
        statusText.innerHTML = `Exploring (${{vIdx + 1}}/${{visitedOrder.length}}): <strong>${{node.name}}</strong>`;
        vIdx++;
        visitTimer = setTimeout(showNextVisited, 550);
      }}
      showNextVisited();
    }} else {{
      animateFinalPath();
    }}
  }}

  // --- Step 2: Final Route Animation ---
  function animateFinalPath() {{
    if (!path || path.length < 2) {{
      statusText.innerHTML = "No valid path available to animate.";
      return;
    }}
    traveler.style.display = "block";
    trail.setAttribute("points", `${{path[0].x}},${{path[0].y}}`);
    let seg = 0;
    let progress = 0;
    const speed = 0.015;

    function step() {{
      const p1 = path[seg];
      const p2 = path[seg + 1];
      progress += speed;
      const t = Math.min(progress, 1);
      const ease = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      const cx = p1.x + (p2.x - p1.x) * ease;
      const cy = p1.y + (p2.y - p1.y) * ease;

      traveler.setAttribute("transform", `translate(${{cx}}, ${{cy}})`);
      let pts = [];
      for (let i = 0; i <= seg; i++) pts.push(`${{path[i].x}},${{path[i].y}}`);
      pts.push(`${{cx}},${{cy}}`);
      trail.setAttribute("points", pts.join(" "));

      statusText.innerHTML = `Final Route: <strong>${{p1.name}}</strong> ➜ <strong>${{p2.name}}</strong> (${{Math.round(t * 100)}}%)`;

      if (progress >= 1) {{
        seg++;
        progress = 0;
        if (seg >= path.length - 1) {{
          statusText.innerHTML = `Arrived at <strong>${{path[path.length - 1].name}}</strong>! Total stops: ${{path.length}}`;
          return;
        }}
      }}
      animFrame = requestAnimationFrame(step);
    }}
    animFrame = requestAnimationFrame(step);
  }}

  startAnimation();
</script>
</body>
</html>
"""
    return html