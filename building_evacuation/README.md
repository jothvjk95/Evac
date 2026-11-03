# Building Evacuation Pathfinder

Finds the **shortest evacuation path** from any room, corridor, or stairwell to the **nearest exit** in a building modelled as a weighted graph.

---

## Project Structure

```
building_evacuation/
├── buildings.json      # Building data: nodes + edges
├── graph.py            # Loads JSON → BuildingGraph
├── pathfinder.py       # find_nearest_exit() using Dijkstra
├── test_pathfinder.py  # pytest test suite
└── README.md
```

---

## buildings.json Schema

```jsonc
{
  "nodes": [
    { "id": "R1", "type": "room",     "label": "Office 101" },
    { "id": "C1", "type": "corridor", "label": "Corridor 1F" },
    { "id": "S1", "type": "stairs",   "label": "Stairwell A" },
    { "id": "E1", "type": "exit",     "label": "Main Exit"   }
  ],
  "edges": [
    { "from": "R1", "to": "C1", "length": 5, "status": "open"    },
    { "from": "C1", "to": "E1", "length": 8, "status": "blocked" }
  ]
}
```

| Field    | Values                              | Notes                              |
|----------|-------------------------------------|------------------------------------|
| `type`   | `room` `corridor` `stairs` `exit`   | Nodes whose type is `exit` are evacuation targets |
| `status` | `open` `blocked`                    | Blocked edges are excluded from the graph |
| `length` | positive number                     | Interpreted as the edge weight     |

---

## Usage

```python
from graph import BuildingGraph
from pathfinder import find_nearest_exit

g = BuildingGraph.from_file("buildings.json")

result = find_nearest_exit(g, start="R1")

print(result.path)      # ['R1', 'C1', 'C2', 'E3']
print(result.distance)  # 18.0
print(result.exit_id)   # 'E3'
```

`find_nearest_exit` returns a `PathResult` named-tuple:

| Field      | Type            | Description                                 |
|------------|-----------------|---------------------------------------------|
| `path`     | `list[str]`     | Ordered node IDs from start → exit          |
| `distance` | `float`         | Total edge-length of the path               |
| `exit_id`  | `str \| None`   | ID of the reached exit, or `None` if none   |

When no reachable exit exists, `path=[]`, `distance=math.inf`, `exit_id=None`.

---

## Algorithm

Dijkstra's single-source shortest-path algorithm.  
- Starts at the given node.  
- Explores neighbours via the **min-heap** priority queue.  
- **Stops immediately** when the first exit node is settled — this is guaranteed to be the nearest exit because Dijkstra settles nodes in non-decreasing distance order.  
- Blocked edges are excluded at load time; they never appear in the adjacency list.

Time complexity: **O((V + E) log V)** where V = nodes, E = open edges.

---

## Running Tests

```bash
# from the project root
pip install pytest
python -m pytest building_evacuation/test_pathfinder.py -v
```

### Test Coverage

| Test class / test                        | What it checks                                    |
|------------------------------------------|---------------------------------------------------|
| `TestBuildingGraphLoading`               |                                                   |
| `test_nodes_loaded`                      | All nodes present after load                      |
| `test_exits_detected`                    | Exit nodes collected into `g.exits`               |
| `test_open_edges_added`                  | Open edges appear in both directions              |
| `test_blocked_edges_excluded`            | Blocked edges are absent from adjacency           |
| `test_from_file_loads_buildings_json`    | Real file loads without error                     |
| `TestFindNearestExit`                    |                                                   |
| `test_direct_connection_to_exit`         | Single-hop path                                   |
| `test_start_is_exit`                     | Zero-distance path when already at exit           |
| `test_no_exit_in_graph`                  | Returns `inf` when no exit node exists            |
| `test_no_path_to_exit_due_to_blocked`    | Returns `inf` when all edges to exit are blocked  |
| `test_chooses_nearest_exit`              | Picks shortest among multiple exits               |
| `test_detour_around_blocked_segment`     | Routes around a blocked segment                   |
| `test_multi_hop_path`                    | Correct 3-hop path and distance                   |
| `test_path_starts_at_start_node`         | `path[0] == start`                                |
| `test_path_ends_at_exit_node`            | `path[-1] == exit_id`                             |
| `test_consecutive_nodes_are_connected`   | Every hop in path is a real open edge             |
| `test_unknown_start_raises_key_error`    | `KeyError` on unknown start node                  |
| `test_integration_buildings_json`        | Smoke-tests all nodes in the real JSON            |
| `test_integration_known_nodes`           | `R1` finds a finite-distance exit                 |
