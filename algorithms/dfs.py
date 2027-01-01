import time


def dfs_search(graph: dict, start: str, goal: str):
    """Depth-First Search (DFS) using a Stack.
    Returns: (path, total_time, explored_count, exec_ms, visited_order)
    """
    t0 = time.perf_counter()
    stack = [(start, [start], 0.0)]
    visited = set()
    visited_order = []
    explored = 0

    while stack:
        cur, path, total_t = stack.pop()
        if cur in visited:
            continue
        visited.add(cur)
        visited_order.append(cur)
        explored += 1

        if cur == goal:
            return path, round(total_t, 2), explored, (time.perf_counter() - t0) * 1000, visited_order

        # Reverse order taake natural left-to-right traversal ho
        for nxt, w in reversed(graph[cur]):
            if nxt not in visited:
                stack.append((nxt, path + [nxt], total_t + w))

    return None, float("inf"), explored, (time.perf_counter() - t0) * 1000, visited_order