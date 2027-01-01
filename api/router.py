from algorithms.traffic_model import predict_traffic_multiplier
from algorithms.graph_builder import build_graph
from algorithms.bfs import bfs_shortest_hops
from algorithms.dfs import dfs_search
from algorithms.dijkstra import dijkstra
from algorithms.astar import a_star


def compute_all_routes(start, goal, hour, is_weekend, is_rainy, blocked_set, cache, nodes, edges):
    """Unified API function returning predicted traffic, graph, and algorithm results."""
    multiplier = predict_traffic_multiplier(hour, int(is_weekend), int(is_rainy))
    graph = build_graph(multiplier, blocked_set, nodes, edges)

    bfs_res = bfs_shortest_hops(graph, start, goal)
    dfs_res = dfs_search(graph, start, goal)
    dij_res = dijkstra(graph, start, goal)
    ast_res = a_star(graph, start, goal, nodes)
    dp_res = cache.get_or_compute(graph, start, goal, multiplier, blocked_set, nodes)

    return {
        "multiplier": multiplier,
        "graph": graph,
        "bfs": bfs_res,
        "dfs": dfs_res,
        "dijkstra": dij_res,
        "astar": ast_res,
        "dp": dp_res,
    }