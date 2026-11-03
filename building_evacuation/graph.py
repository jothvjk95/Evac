"""
graph.py
--------
Loads buildings.json and builds an undirected weighted graph.

Graph representation
--------------------
- adjacency: dict[str, list[tuple[str, float]]]
    node_id -> list of (neighbour_id, length) for every OPEN edge.
- nodes:     dict[str, dict]  – raw node metadata keyed by id.
- exits:     set[str]         – ids whose type == "exit".
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class BuildingGraph:
    """Undirected graph loaded from a buildings.json file."""

    def __init__(self) -> None:
        self.nodes: dict[str, dict[str, Any]] = {}
        self.exits: set[str] = set()
        # adjacency[node] = list of (neighbour, weight)
        self.adjacency: dict[str, list[tuple[str, float]]] = {}

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    @classmethod
    def from_file(cls, path: str | Path) -> "BuildingGraph":
        """Load a BuildingGraph from a JSON file path."""
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BuildingGraph":
        """Load a BuildingGraph from an already-parsed dict."""
        g = cls()

        for node in data["nodes"]:
            nid = node["id"]
            g.nodes[nid] = node
            g.adjacency[nid] = []
            if node.get("type") == "exit":
                g.exits.add(nid)

        for edge in data["edges"]:
            if edge.get("status") != "open":
                continue  # skip blocked / closed edges
            src = edge["from"]
            dst = edge["to"]
            length = float(edge["length"])
            g.adjacency[src].append((dst, length))
            g.adjacency[dst].append((src, length))  # undirected

        return g

    # ------------------------------------------------------------------
    # Convenience helpers
    # ------------------------------------------------------------------

    def neighbours(self, node_id: str) -> list[tuple[str, float]]:
        """Return open neighbours of *node_id* as (neighbour_id, length)."""
        return self.adjacency.get(node_id, [])

    def node_type(self, node_id: str) -> str:
        """Return the type string of a node, or '' if unknown."""
        return self.nodes.get(node_id, {}).get("type", "")
