"""
test_pathfinder.py
------------------
Tests for graph.py and pathfinder.py.

Run with:
    python -m pytest test_pathfinder.py -v
or:
    python -m pytest building_evacuation/test_pathfinder.py -v
"""

from __future__ import annotations

import math
import sys
import os
import pytest

# Make sure the package directory is on sys.path when tests are run
# from the project root or from inside the package directory.
sys.path.insert(0, os.path.dirname(__file__))

from graph import BuildingGraph
from pathfinder import PathResult, find_nearest_exit


# ---------------------------------------------------------------------------
# Helpers – minimal in-memory graphs
# ---------------------------------------------------------------------------

def _make_graph(nodes, edges) -> BuildingGraph:
    """Build a BuildingGraph from raw lists (no file I/O needed)."""
    return BuildingGraph.from_dict({"nodes": nodes, "edges": edges})


# ---------------------------------------------------------------------------
# BuildingGraph loading tests
# ---------------------------------------------------------------------------

class TestBuildingGraphLoading:

    def test_nodes_loaded(self):
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room",    "label": "Room 1"},
                {"id": "E1", "type": "exit",    "label": "Exit 1"},
            ],
            edges=[{"from": "R1", "to": "E1", "length": 5, "status": "open"}],
        )
        assert "R1" in g.nodes
        assert "E1" in g.nodes

    def test_exits_detected(self):
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room", "label": "Room 1"},
                {"id": "E1", "type": "exit", "label": "Exit 1"},
                {"id": "E2", "type": "exit", "label": "Exit 2"},
            ],
            edges=[],
        )
        assert g.exits == {"E1", "E2"}

    def test_open_edges_added(self):
        g = _make_graph(
            nodes=[
                {"id": "A", "type": "room", "label": "A"},
                {"id": "B", "type": "room", "label": "B"},
            ],
            edges=[{"from": "A", "to": "B", "length": 3, "status": "open"}],
        )
        assert ("B", 3.0) in g.neighbours("A")
        assert ("A", 3.0) in g.neighbours("B")  # undirected

    def test_blocked_edges_excluded(self):
        g = _make_graph(
            nodes=[
                {"id": "A", "type": "room", "label": "A"},
                {"id": "B", "type": "room", "label": "B"},
            ],
            edges=[{"from": "A", "to": "B", "length": 3, "status": "blocked"}],
        )
        assert g.neighbours("A") == []
        assert g.neighbours("B") == []

    def test_from_file_loads_buildings_json(self):
        json_path = os.path.join(os.path.dirname(__file__), "buildings.json")
        g = BuildingGraph.from_file(json_path)
        assert len(g.nodes) > 0
        assert len(g.exits) > 0


# ---------------------------------------------------------------------------
# Pathfinder tests – simple hand-crafted graphs
# ---------------------------------------------------------------------------

class TestFindNearestExit:

    # --- basic cases --------------------------------------------------------

    def test_direct_connection_to_exit(self):
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room", "label": "Room 1"},
                {"id": "E1", "type": "exit", "label": "Exit 1"},
            ],
            edges=[{"from": "R1", "to": "E1", "length": 10, "status": "open"}],
        )
        result = find_nearest_exit(g, "R1")
        assert result.exit_id == "E1"
        assert result.distance == 10.0
        assert result.path == ["R1", "E1"]

    def test_start_is_exit(self):
        g = _make_graph(
            nodes=[{"id": "E1", "type": "exit", "label": "Exit 1"}],
            edges=[],
        )
        result = find_nearest_exit(g, "E1")
        assert result.exit_id == "E1"
        assert result.distance == 0.0
        assert result.path == ["E1"]

    def test_no_exit_in_graph(self):
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room", "label": "Room 1"},
                {"id": "R2", "type": "room", "label": "Room 2"},
            ],
            edges=[{"from": "R1", "to": "R2", "length": 5, "status": "open"}],
        )
        result = find_nearest_exit(g, "R1")
        assert result.exit_id is None
        assert result.distance == math.inf
        assert result.path == []

    def test_no_path_to_exit_due_to_blocked_edges(self):
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room", "label": "Room 1"},
                {"id": "E1", "type": "exit", "label": "Exit 1"},
            ],
            edges=[{"from": "R1", "to": "E1", "length": 5, "status": "blocked"}],
        )
        result = find_nearest_exit(g, "R1")
        assert result.exit_id is None
        assert result.distance == math.inf

    # --- shortest path selection --------------------------------------------

    def test_chooses_nearest_exit(self):
        """
        R1 --(5)--> E1  (near)
        R1 --(3)--> C1 --(2)--> E2  (total 5, tie — either is valid)
        R1 --(20)--> E3 (far)
        Nearest is E1 or E2 (both distance 5); E3 must not be chosen.
        """
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room",    "label": "Room 1"},
                {"id": "C1", "type": "corridor", "label": "Corridor"},
                {"id": "E1", "type": "exit",    "label": "Exit 1"},
                {"id": "E2", "type": "exit",    "label": "Exit 2"},
                {"id": "E3", "type": "exit",    "label": "Exit 3"},
            ],
            edges=[
                {"from": "R1", "to": "E1", "length": 5,  "status": "open"},
                {"from": "R1", "to": "C1", "length": 3,  "status": "open"},
                {"from": "C1", "to": "E2", "length": 2,  "status": "open"},
                {"from": "R1", "to": "E3", "length": 20, "status": "open"},
            ],
        )
        result = find_nearest_exit(g, "R1")
        assert result.distance == 5.0
        assert result.exit_id in {"E1", "E2"}

    def test_detour_around_blocked_segment(self):
        """
        R1 --(2)--> C1 --(blocked)--> E1
        R1 --(2)--> C2 --(4)-------> E1
        Only the detour via C2 is passable; total distance = 6.
        """
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room",     "label": "Room 1"},
                {"id": "C1", "type": "corridor",  "label": "Corridor 1"},
                {"id": "C2", "type": "corridor",  "label": "Corridor 2"},
                {"id": "E1", "type": "exit",      "label": "Exit 1"},
            ],
            edges=[
                {"from": "R1", "to": "C1", "length": 2, "status": "open"},
                {"from": "C1", "to": "E1", "length": 1, "status": "blocked"},
                {"from": "R1", "to": "C2", "length": 2, "status": "open"},
                {"from": "C2", "to": "E1", "length": 4, "status": "open"},
            ],
        )
        result = find_nearest_exit(g, "R1")
        assert result.exit_id == "E1"
        assert result.distance == 6.0
        assert result.path == ["R1", "C2", "E1"]

    def test_multi_hop_path(self):
        """R1 -> C1 -> S1 -> E1 (distance 3+4+5 = 12)."""
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room",    "label": "Room 1"},
                {"id": "C1", "type": "corridor", "label": "Corridor"},
                {"id": "S1", "type": "stairs",  "label": "Stairs"},
                {"id": "E1", "type": "exit",    "label": "Exit 1"},
            ],
            edges=[
                {"from": "R1", "to": "C1", "length": 3, "status": "open"},
                {"from": "C1", "to": "S1", "length": 4, "status": "open"},
                {"from": "S1", "to": "E1", "length": 5, "status": "open"},
            ],
        )
        result = find_nearest_exit(g, "R1")
        assert result.path == ["R1", "C1", "S1", "E1"]
        assert result.distance == 12.0

    # --- path integrity -----------------------------------------------------

    def test_path_starts_at_start_node(self):
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room", "label": "Room"},
                {"id": "E1", "type": "exit", "label": "Exit"},
            ],
            edges=[{"from": "R1", "to": "E1", "length": 7, "status": "open"}],
        )
        result = find_nearest_exit(g, "R1")
        assert result.path[0] == "R1"

    def test_path_ends_at_exit_node(self):
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room", "label": "Room"},
                {"id": "E1", "type": "exit", "label": "Exit"},
            ],
            edges=[{"from": "R1", "to": "E1", "length": 7, "status": "open"}],
        )
        result = find_nearest_exit(g, "R1")
        assert result.path[-1] == result.exit_id

    def test_consecutive_nodes_are_connected(self):
        """Every hop in the returned path must correspond to an actual edge."""
        g = _make_graph(
            nodes=[
                {"id": "R1", "type": "room",     "label": "Room 1"},
                {"id": "C1", "type": "corridor",  "label": "Corridor"},
                {"id": "S1", "type": "stairs",   "label": "Stairs"},
                {"id": "E1", "type": "exit",     "label": "Exit"},
            ],
            edges=[
                {"from": "R1", "to": "C1", "length": 2, "status": "open"},
                {"from": "C1", "to": "S1", "length": 3, "status": "open"},
                {"from": "S1", "to": "E1", "length": 4, "status": "open"},
            ],
        )
        result = find_nearest_exit(g, "R1")
        path = result.path
        for i in range(len(path) - 1):
            neighbours = {n for n, _ in g.neighbours(path[i])}
            assert path[i + 1] in neighbours, (
                f"No open edge between {path[i]} and {path[i+1]}"
            )

    # --- error handling -----------------------------------------------------

    def test_unknown_start_raises_key_error(self):
        g = _make_graph(
            nodes=[{"id": "E1", "type": "exit", "label": "Exit"}],
            edges=[],
        )
        with pytest.raises(KeyError):
            find_nearest_exit(g, "UNKNOWN")

    # --- integration: real buildings.json -----------------------------------

    def test_integration_buildings_json(self):
        """Smoke test: every non-exit node in buildings.json either finds a
        reachable exit or returns a valid 'no path' result."""
        json_path = os.path.join(os.path.dirname(__file__), "buildings.json")
        g = BuildingGraph.from_file(json_path)
        for node_id, node in g.nodes.items():
            if node["type"] == "exit":
                continue
            result = find_nearest_exit(g, node_id)
            # Either a valid path or a proper 'no path' result.
            if result.exit_id is not None:
                assert result.path[0] == node_id
                assert result.path[-1] == result.exit_id
                assert result.distance < math.inf
            else:
                assert result.path == []
                assert result.distance == math.inf

    def test_integration_known_nodes(self):
        """R1 can reach E3 via C1->C2->E3 (5+10+3=18) or other paths;
        verify the distance is finite and path is valid."""
        json_path = os.path.join(os.path.dirname(__file__), "buildings.json")
        g = BuildingGraph.from_file(json_path)
        result = find_nearest_exit(g, "R1")
        assert result.distance < math.inf
        assert result.exit_id is not None
        assert result.path[0] == "R1"
        assert result.path[-1] == result.exit_id
