import streamlit as st
import streamlit.components.v1 as components
from data.map_data import NODES, EDGES
from algorithms.dp_cache import RouteCache
from api.router import compute_all_routes
from gui.map_view import render_animated_map_html

st.set_page_config(page_title="AI Route Planner", layout="wide")
st.title("AI Route Planner with Traffic Prediction")
st.caption("Modular Architecture: Data | Algorithms | API | GUI")

# Session State for Live Dynamic Graph (No Code Editing Needed!)
if "nodes" not in st.session_state:
    st.session_state.nodes = dict(NODES)
if "edges" not in st.session_state:
    st.session_state.edges = list(EDGES)
if "dp_cache" not in st.session_state:
    st.session_state.dp_cache = RouteCache()

nodes = st.session_state.nodes
edges = st.session_state.edges

# Sidebar Controls
st.sidebar.header("Route Controls")
locations = list(nodes.keys())
start = st.sidebar.selectbox("Start Location", locations, index=0)
goal = st.sidebar.selectbox("Destination", locations, index=min(6, len(locations) - 1))

# Algorithm Selection (Including DFS & BFS Live Traversal!)
st.sidebar.header("Algorithm Selection")
selected_algo = st.sidebar.selectbox(
    "Choose Algorithm to Visualize",
    ["A* Search", "Dijkstra", "BFS", "DFS", "DP (Cached Route)"],
    index=0,
)

st.sidebar.header("AI Traffic Conditions")
hour = st.sidebar.slider("Hour of Day (0-23)", 0, 23, 9)
is_weekend = st.sidebar.checkbox("Weekend", value=False)
is_rainy = st.sidebar.checkbox("Rainy Weather", value=False)

road_labels = [f"{u} - {v}" for u, v, _, _ in edges]
blocked_selected = st.sidebar.multiselect("Block Roads (Live Reroute)", road_labels)
blocked_set = {tuple(item.split(" - ")) for item in blocked_selected}

# Manage Map (Add City / Node & Add Road / Edge directly from UI)
st.sidebar.divider()
with st.sidebar.expander("➕ Add City / Node"):
    with st.form("add_node_form", clear_on_submit=True):
        new_name = st.text_input("City / Area Name", placeholder="e.g. Malir")
        c_x, c_y = st.columns(2)
        new_x = c_x.number_input("X Coord", value=4.0, step=0.5)
        new_y = c_y.number_input("Y Coord", value=-1.0, step=0.5)
        connect_to = st.selectbox("Connect to Existing", locations)
        dist_km = st.number_input("Distance (km)", min_value=0.5, value=3.5, step=0.5)
        speed_kmh = st.number_input("Base Speed (km/h)", min_value=10, value=45, step=5)
        submitted_node = st.form_submit_button("Add Node & Road")

        if submitted_node:
            clean_name = new_name.strip()
            if not clean_name:
                st.error("Please enter a valid name.")
            elif clean_name in nodes:
                st.warning(f"'{clean_name}' already exists!")
            else:
                st.session_state.nodes[clean_name] = (new_x, new_y)
                st.session_state.edges.append((clean_name, connect_to, dist_km, speed_kmh))
                st.session_state.dp_cache.clear()
                st.success(f"Added '{clean_name}' connected to '{connect_to}'!")
                st.rerun()

with st.sidebar.expander("🔗 Add Road (Edge)"):
    with st.form("add_edge_form"):
        r_from = st.selectbox("From", locations, key="r_from")
        r_to = st.selectbox("To", locations, index=min(1, len(locations) - 1), key="r_to")
        r_dist = st.number_input("Distance (km)", min_value=0.5, value=4.0, step=0.5, key="r_dist")
        r_speed = st.number_input("Speed (km/h)", min_value=10, value=50, step=5, key="r_speed")
        submitted_edge = st.form_submit_button("Add Road")

        if submitted_edge:
            if r_from == r_to:
                st.error("Choose two different locations.")
            else:
                st.session_state.edges.append((r_from, r_to, r_dist, r_speed))
                st.session_state.dp_cache.clear()
                st.success(f"Road added: {r_from} ↔ {r_to}")
                st.rerun()

if st.sidebar.button("Reset Map to Default"):
    st.session_state.nodes = dict(NODES)
    st.session_state.edges = list(EDGES)
    st.session_state.dp_cache.clear()
    st.rerun()

if st.sidebar.button("Clear DP Cache"):
    st.session_state.dp_cache.clear()
    st.sidebar.success("Cache cleared!")

# Call API Layer
res = compute_all_routes(
    start, goal, hour, is_weekend, is_rainy, blocked_set, st.session_state.dp_cache, nodes, edges
)

# Fixed: unpacking all 5 values for BFS and DFS
bfs_p, bfs_t, bfs_e, bfs_ms, bfs_order = res["bfs"]
dfs_p, dfs_t, dfs_e, dfs_ms, dfs_order = res["dfs"]
dij_p, dij_t, dij_e, dij_ms = res["dijkstra"]
ast_p, ast_t, ast_e, ast_ms = res["astar"]
dp_p, dp_t, dp_e, dp_ms, dp_status = res["dp"]

algo_map = {
    "A* Search": (ast_p, ast_t, ast_e, "A* Search", None),
    "Dijkstra": (dij_p, dij_t, dij_e, "Dijkstra", None),
    "BFS": (bfs_p, bfs_t, bfs_e, "BFS (Level-by-Level)", bfs_order),
    "DFS": (dfs_p, dfs_t, dfs_e, "DFS (Depth-First)", dfs_order),
    "DP (Cached Route)": (dp_p, dp_t, dp_e, f"DP ({dp_status})", None),
}
active_path, active_time, active_explored, active_label, active_order = algo_map[selected_algo]

# KPI Cards
c1, c2, c3, c4 = st.columns(4)
c1.metric("AI Traffic Multiplier", f"{res['multiplier']}x")
c2.metric(f"Travel Time ({selected_algo.split()[0]})", f"{active_time} min" if active_path else "No Path")
c3.metric("Nodes Explored", f"{active_explored} (A*: {ast_e} vs Dij: {dij_e})")
c4.metric("DP Cache Status", dp_status)

# Animated Interactive Dark Map
map_html = render_animated_map_html(
    active_path,
    blocked_set,
    res["multiplier"],
    algo_name=active_label,
    nodes=nodes,
    edges=edges,
    visited_order=active_order,
)
components.html(map_html, height=580, scrolling=False)

# Comparison Table
st.subheader("Algorithm Performance Comparison")
st.table([
    {"Algorithm": "BFS", "Time (min)": bfs_t, "Explored": bfs_e, "Exec (ms)": round(bfs_ms, 4), "Complexity": "O(V + E)", "Path": " -> ".join(bfs_p) if bfs_p else "No Path"},
    {"Algorithm": "DFS", "Time (min)": dfs_t, "Explored": dfs_e, "Exec (ms)": round(dfs_ms, 4), "Complexity": "O(V + E)", "Path": " -> ".join(dfs_p) if dfs_p else "No Path"},
    {"Algorithm": "Dijkstra", "Time (min)": dij_t, "Explored": dij_e, "Exec (ms)": round(dij_ms, 4), "Complexity": "O((V + E) log V)", "Path": " -> ".join(dij_p) if dij_p else "No Path"},
    {"Algorithm": "A* Search", "Time (min)": ast_t, "Explored": ast_e, "Exec (ms)": round(ast_ms, 4), "Complexity": "O(E log V)", "Path": " -> ".join(ast_p) if ast_p else "No Path"},
    {"Algorithm": f"DP ({dp_status})", "Time (min)": dp_t, "Explored": dp_e, "Exec (ms)": round(dp_ms, 4), "Complexity": "O(1) on hit", "Path": " -> ".join(dp_p) if dp_p else "No Path"},
])

with st.sidebar.expander("🗑️ Delete City / Node"):
    if len(nodes) <= 2:
        st.info("Kam se kam 2 nodes rehna zaroori hain.")
    else:
        del_node = st.selectbox("Select Node to Delete", locations, key="del_node_sel")
        if st.button("Delete Node", key="btn_del_node"):
            # Node ko dictionary se remove karein
            st.session_state.nodes.pop(del_node, None)
            # Is node se jude saare roads (edges) bhi automatically remove karein
            st.session_state.edges = [
                (u, v, d, s) for u, v, d, s in st.session_state.edges
                if u != del_node and v != del_node
            ]
            st.session_state.dp_cache.clear()
            st.success(f"Deleted '{del_node}' and its connected roads!")
            st.rerun()