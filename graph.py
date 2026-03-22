from __future__ import annotations
from typing import Any
import haversine as hs
from haversine import Unit
from dataclasses import dataclass

@dataclass
class Step:

    from_id: int
    to_id: int
    edge_type: str
    line: str
    time: float

@dataclass
class Path:

    steps: list[Step]
    walk_from_id: int | None = None
    walk_time: float = 0.0

    def total_time(self) -> float:
        return sum(step.time for step in self.steps) + self.walk_time

    def total_stops(self) -> int:
        return len(self.steps) + 1 if self.steps else 0

    def types_used(self) -> set[str]:
        return {step.edge_type for step in self.steps}

    def lines_used(self) -> list[str]:
        lines = []
        for step in self.steps:
            if not lines or lines[-1] != step.line:
                lines.append(step.line)
        return lines

    def num_transfers(self) -> int:
        count = 0
        for i in range(1, len(self.steps)):
            if self.steps[i].line != self.steps[i - 1].line:
                count += 1
        return count

class _Vertex:
    """
    A vertex in the graph representing stations and stops

    Instance Attributes:
        - id: The id of the vertex.
        - name: The name of the station or stop attributed with the vertex.
        - type: The type of the vertex, either subway station for street car stop.
        - neighbours: A dictionary mapping the id of another vertex to (_Vertex, _Edge)

    Representation Invariants:
        - self not in self.neighbours
        - all(self in u.neighbours for u in self.neighbours)
    """

    id: int
    name: str
    lat: float
    lon: float
    neighbours: dict[int, tuple[_Vertex, list[_Edge]]]

    def __init__(self, id: int, name: str, lat: float = 0.0, lon: float = 0.0) -> None:
        self.id = id
        self.name = name
        self.lat = lat
        self.lon = lon
        self.neighbours = {}

class _Edge:

    type: str
    line: str
    direction: str

    def __init__(self, direction: str, type: str, line: str) -> None:
        self.type = type
        self.line = line
        self.direction = direction


class TTCGraph:
    """
    A graph mapping all TTC subway and stree car routes.

        Representation Invariants:
            - all(v_id == self._vertices[v_id].id for v_id in self._vertices)
        """
    # Private Instance Attributes:
    #     - _vertices:
    #         A collection of the vertices contained in this graph.
    #         Maps item to _Vertex object.

    _vertices: dict[int, _Vertex]

    def __init__(self) -> None:
        self._vertices = {}

    def add_vertex(self, id: int, name: str, lat: float, lon: float) -> None:
        """Add a vertex with the given item to this graph.

        The new vertex is not adjacent to any other vertices.
        """
        self._vertices[id] = _Vertex(id, name, lat, lon)

    def get_distance(self, id1: int, id2: int) -> float:

        v1 = self._vertices[id1]
        v2 = self._vertices[id2]
        return hs.haversine((v1.lat, v1.lon), (v2.lat, v2.lon), unit=Unit.KILOMETERS)

    def add_edge(self, id1: Any, id2: Any, type: str, line: str) -> None:
        """Add an edge between the two vertices with the given items in this graph.

        Raise a ValueError if item1 or item2 do not appear as vertices in this graph.

        Preconditions:
            - item1 != item2
        """

        if id1 not in self._vertices or id2 not in self._vertices:
            raise ValueError

        v1 = self._vertices[id1]
        v2 = self._vertices[id2]

        if line == "1":
            d1, d2 = "southbound", "northbound"
        else:
            d1, d2 = "westbound", "eastbound"

        e1 = _Edge(d1, type, line)
        e2 = _Edge(d2, type, line)

        # Add the new edge
        if id2 in v1.neighbours:
            v1.neighbours[id2][1].append(e1)
        else:
            v1.neighbours[id2] = (v2, [e1])

        if id1 in v2.neighbours:
            v2.neighbours[id1][1].append(e2)
        else:
            v2.neighbours[id1] = (v1, [e2])

    def get_neighbours_names(self, id: Any) -> list[tuple]:
        """Return a set of the neighbours of the given item.

        Note that the *items* are returned, not the _Vertex objects themselves.

        Raise a ValueError if item does not appear as a vertex in this graph.
        """
        if id in self._vertices:
            v = self._vertices[id]
            return [(n[0].name, e.direction, e.line) for n in v.neighbours.values() for e in n[1]]
        else:
            return []

    def find_shortest_path_all(self, start: int, avoid_vertices: set[int], avoid_types: set[str], speeds: dict[str, float]) -> tuple[dict[int, float], dict[int, tuple[int, str, str, int]]]:
        """
        Finds the shortest path from start to all other vertices.
        """

        all_times = {v: float("inf") for v in self._vertices}
        # Sets the default distance of all the vertices to infinity

        path = {}

        visited = set()
        unvisited = set(self._vertices.keys())

        all_times[start] = 0
        # Distance from start to start is 0

        while len(visited) < len(self._vertices):   #Go through until all vertices have been visted

            current_vertex = None    #Set current vertex as None
            min_dist = float("inf")  #default min distance is infinity

            # Find closest unvisited node
            for v in unvisited:
                if all_times[v] < min_dist:
                    min_dist = all_times[v]
                    current_vertex = v

            # If no reachable node remains
            if current_vertex is None:
                break

            for neighbour_id, (_, edges) in self._vertices[current_vertex].neighbours.items():
                #loop through the current vertex's neighbours

                # Skip avoided nodes
                if neighbour_id in avoid_vertices:
                    continue

                # Skip already visited nodes
                if neighbour_id in visited:
                    continue

                # Calculate best travel time among all allowed edge types
                best_edge_time = float("inf")
                best_edge = None
                for edge in edges:
                    if edge.type in avoid_types:
                        continue

                    distance = self.get_distance(current_vertex, neighbour_id)
                    edge_time = (distance / speeds[edge.type])*60

                    if edge_time < best_edge_time:
                        best_edge_time = edge_time
                        best_edge = edge

                if best_edge_time == float("inf"):
                    continue

                new_times = all_times[current_vertex] + best_edge_time

                if new_times < all_times[neighbour_id]:   #Replace the shortest distance collected with the new distance
                    all_times[neighbour_id] = new_times
                    path[neighbour_id] = (current_vertex, best_edge.type, best_edge.line, best_edge_time)

            visited.add(current_vertex)
            unvisited.remove(current_vertex)

        return all_times, path

    def reconstruct_path(self, prev: dict[int, tuple[int, str, str, float]], start: int,
                         end: int) -> Path:
        """Reconstruct the shortest path from start to end.

        Return (path, total_time), where path is a list of
        (from_id, to_id, type, line, step_time_minutes).
        """
        if end == start or end not in prev:
            return Path([])


        steps = []
        current = end

        while current != start:
            if current not in prev:
                return Path([])

            previous, edge_type, line, edge_time = prev[current]

            steps.append(Step(previous, current, edge_type, line, edge_time))
            current = previous

        steps.reverse()
        return Path(steps)

    def reconstruct_path_walk(self, prev: dict[int, tuple[int, str, str, float]], start: int, end: int,
                              all_times: dict[int, float], walk_speed: float = 5.0) -> Path:

        """Reconstruct a route and stop early if walking to destination is faster.

        Return a dictionary with:
            - path: list of (from_id, to_id, type, line, time_minutes)
            - walk_from: stop id where walking should begin (or None)
            - walk_time: walking time in minutes after walk_from (or 0.0)
            - total_time: total time in minutes including walking if used
        """

        base_path = self.reconstruct_path(prev, start, end)

        if not base_path.steps:
            return Path([])

        new_path = []
        total_time = 0.0

        for step in base_path.steps:
            new_path.append(step)
            total_time += step.time

            remaining_time = all_times[end] - total_time
            walk_time = (self.get_distance(step.to_id, end)/walk_speed)*60

            if walk_time < remaining_time:
                return Path(steps=new_path, walk_from_id=step.to_id, walk_time=walk_time)

        return Path(steps=new_path)








