"""
CSC111 Winter 2026 Project 2: Graph Entities

Instructions (READ THIS FIRST!)
===============================
This Python module contains class and methods for the TTC program
 - _Vertex
 - _Edge
 - Step
 - Path
 - TTCGraph

Do not run this file, nothing will happeen

Copyright and Usage Information
===============================

This file is provided solely for the personal and private use of Mahi Shah, Iman Imran, Jasmine Bui
and the TA that marks this project.

This file is Copyright (c) Mahi Shah, Iman Imran, and Jasmine Bui
"""

from __future__ import annotations
from typing import Any
from haversine import Unit
from dataclasses import dataclass
import haversine as hs



@dataclass
class Step:
    """
    Holds infromation about each step of the shortest route found

    Instance Attributes:
     - from_id: id of the vertex in which the step is coming from
     - to_id: id of the vertex in which the step is going to
     - edge_type: the method of transport
     - line: line number
     - time: Time in which that step takes in minutes

    Representation Invariants:
     - self.edge_type in ["subway", "lrt", "streetcar", "walking"]
     - self.time >= 0.0

    """

    from_id: int
    to_id: int
    edge_type: str
    line: str | None
    time: float
    direction: str | None


@dataclass
class Path:
    """
    Holds information about the shortest route found

    Instance Attributes:
     - steps: list of all Steps
     - walk_from_id: the id in which the route should start walking
     - walk_to_id: the id in which the route should walk until

    """

    steps: list[Step]
    walk_from_id: int | None = None
    walk_to_id: int | None = None
    walk_time: float = 0.0

    def total_time(self) -> float:
        """
        Calculates the total time of the Path in minutes

        Preconditions:
         - self.steps is not None
        """
        return sum(step.time for step in self.steps) + self.walk_time

    def total_stops(self) -> int:
        """
        Calculates the total stops of the Path
        """
        if self.steps:
            return len(self.steps) + 1
        else:
            return 0

    def types_used(self) -> set[str]:
        """
        Returns a set of all modes of transportations used
        """
        return {step.edge_type for step in self.steps}

    def lines_used(self) -> list[str]:
        """
        Returns a list of all lines used in order
        """
        lines = []
        for step in self.steps:
            if step.line is not None and (not lines or lines[-1] != step.line):
                lines.append(step.line)
        return lines

    def num_transfers(self) -> int:
        """
        Return the number of line or mode of transport transfers
        """
        count = 0
        for i in range(1, len(self.steps)):
            if self.steps[i].line != self.steps[i - 1].line:
                count += 1
        return count

    def print_instruction(self, graph: TTCGraph, walk: bool) -> None:

        if not self.steps:
            print("No alternate path found")
            return

        prev_line = None
        prev_step = None

        for i in range(len(self.steps)):
            s = self.steps[i]
            current_line = s.line

            if s.edge_type == "walking":
                print(f"Walk from {graph.get_vertex_name(s.from_id)} to {graph.get_vertex_name(s.to_id)}")
                continue

            if walk and self.walk_from_id is not None and s.to_id == self.walk_from_id:

                if prev_step is not None:
                    print(f"Keep going until {graph.get_vertex_name(s.to_id)}")

                if self.walk_to_id is not None:
                    dest_id = self.walk_to_id
                else:
                    dest_id = self.steps[-1].to_id


                print(f"Start walking from {graph.get_vertex_name(self.walk_from_id)} until {graph.get_vertex_name(dest_id)}")
                return

            if prev_step is None:
                print(f"Starting at {graph.get_vertex_name(s.from_id)}, go {s.direction}")

            elif current_line != prev_line:
                print(f"Keep going until {graph.get_vertex_name(prev_step.to_id)}")
                print(f"Switch to the {s.line} {s.edge_type} at {graph.get_vertex_name(s.from_id)}, go {s.direction}")

            prev_line = current_line
            prev_step = s

        if prev_step is None:
            return

        print(f"Keep going until {graph.get_vertex_name(self.steps[-1].to_id)}")


class _Vertex:
    """
    A vertex in the graph representing stations and stops

    Instance Attributes:
        - id: The id of the vertex.
        - name: The name of the station or stop attributed with the vertex.
        - lat: The latitude of the vertex.
        - lon: The longitude of the vertex.
        - neighbours: A dictionary mapping the id of another vertex to (_Vertex, [_Edge])

    Representation Invariants:
        - self not in self.neighbours
        - all(self in u.neighbours for u in self.neighbours)
    """

    vertex_id: int
    name: str
    lat: float
    lon: float
    neighbours: dict[int, tuple[_Vertex, list[_Edge]]]

    def __init__(self, vertex_id: int, name: str, lat: float = 0.0, lon: float = 0.0) -> None:
        self.vertex_id = vertex_id
        self.name = name
        self.lat = lat
        self.lon = lon
        self.neighbours = {}


class _Edge:
    """
        Represents the connection from one vertex to another in a graph

        Instance Attributes:
            - edge_type: mode of transportation type
            - line: line number
            - direction: direction of the connection

        Representation Invariants:
            - self.edge_type in ["subway", "lrt", "streetcar", "walking"]
            - self.direction in ["northbound", "southbound", "eastbound", "westbound", None]
        """

    edge_type: str
    line: str | None
    direction: str | None

    def __init__(self, direction: str | None, edge_type: str, line: str | None) -> None:
        self.edge_type = edge_type
        self.line = line
        self.direction = direction


class TTCGraph:
    """
    A graph mapping all TTC subway and stree car routes.

        Representation Invariants:
            - all(v_id == self._vertices[v_id].vertex_id for v_id in self._vertices)
        """
    # Private Instance Attributes:
    #     - _vertices:
    #         A collection of the vertices contained in this graph.
    #         Maps item to _Vertex object.

    _vertices: dict[int, _Vertex]

    def __init__(self) -> None:
        self._vertices = {}

    def get_vertex_obj(self, id: int) -> _Vertex:
        return self._vertices[id]

    def get_all_vertex_obj(self) -> set[_Vertex]:
        return {i for i in self._vertices.values()}

    def get_vertex_name(self, id) -> str:

        if id not in self._vertices:
            return "no vertex"
        return self._vertices[id].name

    def add_vertex(self, vertex_id: int, name: str, lat: float, lon: float) -> None:
        """Add a vertex with the given item to this graph.

        The new vertex is not adjacent to any other vertices.
        """
        self._vertices[vertex_id] = _Vertex(vertex_id, name, lat, lon)

    def get_distance(self, id1: int, id2: int) -> float:
        """
        Returns the distance between two vertices in kilometers.
        """

        v1 = self._vertices[id1]
        v2 = self._vertices[id2]
        return hs.haversine((v1.lat, v1.lon), (v2.lat, v2.lon), unit=Unit.KILOMETERS)

    def add_edge(self, id1: Any, id2: Any, edge_type: str, line: str) -> None:
        """Add an edge between the two vertices with the given items in this graph.

        Raise a ValueError if item1 or item2 do not appear as vertices in this graph.

        Preconditions:
            - item1 != item2
        """

        if id1 not in self._vertices or id2 not in self._vertices:
            raise ValueError

        v1 = self._vertices[id1]
        v2 = self._vertices[id2]

        if edge_type == "walking":
            d1, d2 = None, None
        elif line == "1":
            if 1 <= id1 <= 22 and 1 <= id2 <= 22:
                d1, d2 = "southbound", "northbound"
            else:
                d1, d2 = "northbound", "southbound"
        else:
            d1, d2 = "eastbound", "westbound"

        e1 = _Edge(d1, edge_type, line)
        e2 = _Edge(d2, edge_type, line)

        if id2 in v1.neighbours:
            v1.neighbours[id2][1].append(e1)
        else:
            v1.neighbours[id2] = (v2, [e1])

        if id1 in v2.neighbours:
            v2.neighbours[id1][1].append(e2)
        else:
            v2.neighbours[id1] = (v1, [e2])

    def get_neighbours_names(self, vertex_id: Any) -> list[tuple]:
        """
        Return a set of the neighbours of the given item.
        """
        if vertex_id in self._vertices:
            v = self._vertices[vertex_id]
            return [(n[0].name, e.direction, e.line) for n in v.neighbours.values() for e in n[1]]
        else:
            return []

    def find_shortest_path_all(self, start: int,
                               avoid_vertices: set[int],
                               avoid_types: set[str],
                               speeds: dict[str, float]) -> tuple[dict[int, float],
                                                                  dict[int, tuple[int, str, str | None, float, str | None]]]:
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

                    if edge.edge_type in avoid_types:
                        continue

                    distance = self.get_distance(current_vertex, neighbour_id)
                    speed = speeds.get(edge.edge_type, 5.0)
                    edge_time = (distance / speed)*60

                    if edge_time < best_edge_time:
                        best_edge_time = edge_time
                        best_edge = edge

                if best_edge_time == float("inf"):
                    continue

                new_times = all_times[current_vertex] + best_edge_time

                if new_times < all_times[neighbour_id]:   #Replace the shortest distance collected with the new distance
                    all_times[neighbour_id] = new_times
                    path[neighbour_id] = (current_vertex, best_edge.edge_type, best_edge.line, best_edge_time, best_edge.direction)

            visited.add(current_vertex)
            unvisited.remove(current_vertex)

        return all_times, path

    @staticmethod
    def reconstruct_path(prev: dict[int, tuple[int, str, str | None, float, str | None]], start: int,
                         end: int) -> Path | None:
        """
        Reconstruct the shortest path, returns as Path if a path is found, an empty path if the
        user is already there, and None if no path exists.
        """

        if end == start:
            return Path([])

        elif end not in prev:
            return Path([])

        steps = []
        current = end

        while current != start:
            if current not in prev:
                return Path([])

            previous, edge_type, line, edge_time, direction = prev[current]
            steps.append(Step(previous, current, edge_type, line, edge_time, direction))
            current = previous

        steps.reverse()
        return Path(steps)

    def reconstruct_path_walk(self, prev: dict[int, tuple[int, str, str | None, float, str | None]], start: int, end: int,
                              all_times: dict[int, float], walk_speed: float = 5.0) -> Path:

        """Reconstruct a route and stop early if walking to destination is faster. Returns as a Path
        """
        if start == end:
            return Path([])

        base_path = self.reconstruct_path(prev, start, end)

        if base_path is None:
            return self.making_walking_path(start, end, walk_speed)

        if not base_path.steps:
            return base_path

        new_path = []
        for step in base_path.steps:
            new_path.append(step)

            walk_time = (self.get_distance(step.to_id, end) / walk_speed) * 60
            remaining_time = all_times[end] - all_times[step.to_id]

            if walk_time < remaining_time:
                new_path.append(Step(from_id=step.to_id, to_id=end, direction=None, edge_type="walking",
                                     line=None, time=walk_time))
                return Path(steps=new_path, walk_from_id=step.to_id, walk_to_id=end, walk_time=0.0)

        return Path(steps=new_path)

    def making_walking_path(self, start_id: int, end_id: int, walk_speed: float = 5.0) -> Path:

        distance = self.get_distance(start_id, end_id)
        total_time = (distance/walk_speed)*60

        step = Step(from_id=start_id, to_id=end_id, direction=None, edge_type="walking", line=None, time=total_time)

        return Path([step])
