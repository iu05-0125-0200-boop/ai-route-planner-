def build_graph(multiplier: float, blocked_set: set, nodes: dict, edges: list) -> dict:
    """Builds adjacency list with real-time predicted travel times (minutes)."""
    graph = {node: [] for node in nodes}

    for u, v, dist_km, speed_kmh in edges:
        if (u, v) in blocked_set or (v, u) in blocked_set:
            continue
        travel_time = (dist_km / speed_kmh) * 60 * multiplier
        graph[u].append((v, round(travel_time, 2)))
        graph[v].append((u, round(travel_time, 2)))

    return graph