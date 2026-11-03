"""
pathfinder.py
-------------
Shortest-path algorithm to find the nearest exit in a BuildingGraph.

Algorithm
---------
Dijkstra's algorithm from the *start* node.  The search stops as soon as
the nearest exit is settled (extracted from the priority queue), so we
avoid exploring the entire graph when an exit is found early.

Return value
------------
``find_nearest_exit`` returns a ``PathResult`` named-tuple:

    path     : list[str]  – ordered node ids from start to exit (inclusive).
                            Empty list if no reachable exit exists.
    distance : float      – total length of the path, or infinity.
    exit_id  : str | None – id of the reached exit node, or None.
"""

from __future__ import annotations

import heapq
import math
from typing import NamedTuple

from graph import BuildingGraph


class PathResult(NamedTuple):
    path: list[str]
    distance: float
    exit_id: str | None


def find_nearest_exit(graph: BuildingGraph, start: str) -> PathResult:
    """Return the shortest path from *start* to the nearest exit node.

    Parameters
    ----------
    graph : BuildingGraph
        A fully loaded building graph.
    start : str
        The id of the node from which evacuation begins.

    Returns
    -------
    PathResult
        ``path`` is empty and ``distance`` is ``math.inf`` when no reachable
        exit exists (e.g. all routes are blocked, or *start* is isolated).

    Raises
    ------
    KeyError
        If *start* is not a node in the graph.
    """
    if start not in graph.nodes:
        raise KeyError(f"Node '{start}' not found in graph.")

    if not graph.exits:
        return PathResult(path=[], distance=math.inf, exit_id=None)

    # Special case: starting node is itself an exit.
    if start in graph.exits:
        return PathResult(path=[start], distance=0.0, exit_id=start)

    # dist[node] = best known distance from start
    dist: dict[str, float] = {start: 0.0}
    # prev[node] = predecessor on the best path
    prev: dict[str, str | None] = {start: None}

    # min-heap: (tentative_distance, node_id)
    heap: list[tuple[float, str]] = [(0.0, start)]

    while heap:
        current_dist, current = heapq.heappop(heap)

        # Stale entry – already settled with a shorter path.
        if current_dist > dist.get(current, math.inf):
            continue

        # Reached an exit – reconstruct and return.
        if current in graph.exits:
            path = _reconstruct(prev, current)
            return PathResult(path=path, distance=current_dist, exit_id=current)

        for neighbour, length in graph.neighbours(current):
            tentative = current_dist + length
            if tentative < dist.get(neighbour, math.inf):
                dist[neighbour] = tentative
                prev[neighbour] = current
                heapq.heappush(heap, (tentative, neighbour))

    # Heap exhausted without finding an exit.
    return PathResult(path=[], distance=math.inf, exit_id=None)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _reconstruct(prev: dict[str, str | None], end: str) -> list[str]:
    """Walk the predecessor map backwards to build the full path."""
    path: list[str] = []
    node: str | None = end
    while node is not None:
        path.append(node)
        node = prev.get(node)
    path.reverse()
    return path
