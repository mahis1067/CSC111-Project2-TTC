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
import json

WALKING_TIMES = {}
with open("walking_times/walking_times.json") as file:
    data = json.load(file)
    for key, value in data.items():
        start, stop = key.split("_")
        WALKING_TIMES[(int(start), int(stop))] = value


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
     - direction: Direction in which the step is going in, walking steps have no direction

    Representation Invariants:
     - self.edge_type in ["subway", "lrt", "streetcar", "walking"]
     - self.time >= 0.0
     - if self.direction is not None self.direction in ["northbound", "southbound", "westbound", "eastbound"]
     - self.line in [1,2,4,5,6,501,503,504,505,506,507,508,509,510,511,512]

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
     - walk_time: the total time for walking in the path

     Representation Invariants:
      - self.walk_time >= 0.0

    """

    steps: list[Step]
    walk_from_id: int | None = None
    walk_to_id: int | None = None
    walk_time: float = 0.0

    def get_vertex_in_path(self, graph: TTCGraph) -> list[_Vertex]:
        # ids = []
        # for s in self.steps:
        #     ids += [graph.get_vertex_obj(s.from_id)]

        return [graph.get_vertex_obj(self.steps[0].from_id),
                graph.get_vertex_obj(self.steps[-1].to_id)]

    def get_edges_tuples(self) -> set[tuple[int, int, str | None]]:
        """Return transit edges used by this path as (from_id, to_id, line)."""
        edges = set()

        for step in self.steps:
            if step.edge_type != "walking":
                edges.add((step.from_id, step.to_id, step.line))

        return edges

    def get_edge_latlon(self, graph: TTCGraph) -> dict[str, list[float]]:
        lat = []
        lon = []

        for s in self.steps:
            lat += graph.get_vertex_coordinates(s.from_id)[0]
            lon += graph.get_vertex_coordinates(s.from_id)[1]

        return {"lats": lat, "lons": lon}

    def total_time(self) -> float:
        """
        Calculates the total time of the Path in minutes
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

    # def print_instruction(self, graph: TTCGraph) -> None:
    #     """
    #     Print the user instructions for the given path.
    #     If the edge type is walking, print a step specifying the start walking
    #     If the path is start, print starting at ___
    #     If the user gets of a subway or switches line, its specified in instructions aswell
    #     """
    #     if not self.steps:
    #         print("No path found")
    #         return
    #
    #     prev_line = None
    #     prev_step = None
    #     just_finished_walking = False
    #
    #     for i in range(len(self.steps)):
    #         s = self.steps[i]
    #         current_line = s.line
    #
    #         if s.edge_type == "walking":
    #             print(f"Walk from {graph.get_vertex_name(s.from_id)} to {graph.get_vertex_name(s.to_id)}")
    #             just_finished_walking = True
    #             continue
    #
    #         if prev_step is None or just_finished_walking:
    #             phrase = "Starting at" if not just_finished_walking else "At"
    #             print(f"{phrase} {graph.get_vertex_name(s.from_id)}, take Line {s.line} {s.edge_type} {s.direction}")
    #             just_finished_walking = False
    #
    #         elif current_line != prev_line:
    #             print(f"Keep going until {graph.get_vertex_name(prev_step.to_id)}")
    #             print(f"Transfer at {graph.get_vertex_name(s.from_id)} to Line {s.line} {s.edge_type} {s.direction}")
    #
    #         prev_line = current_line
    #         prev_step = s
    #
    #     if prev_step is not None and prev_step.edge_type != "walking":
    #         print(f"Keep going until {graph.get_vertex_name(self.steps[-1].to_id)}")

    def print_instruction(self, graph: TTCGraph) -> str:
        """
        Returns a string of directions for this path.
        Consecutive walking steps are collapsed into a single walking instruction.
        """

        if not self.steps:
            return "No path found"

        instructions = []
        current_mode: tuple[str, str | None] | None = None
        segment_start: int | None = None
        last_to_id: int | None = None

        i = 0
        while i < len(self.steps):
            step = self.steps[i]

            # Collapse contiguous walking into one instruction.
            if step.edge_type == "walking":
                walk_start = step.from_id
                walk_end = step.to_id
                i += 1
                while i < len(self.steps) and self.steps[i].edge_type == "walking":
                    walk_end = self.steps[i].to_id
                    i += 1

                instructions.append(
                    f"Walk from {graph.get_vertex_name(walk_start)} to {graph.get_vertex_name(walk_end)}"
                )
                current_mode = None
                segment_start = None
                last_to_id = walk_end
                continue

            mode = (step.edge_type, step.line)
            if current_mode is None:
                instructions.append(
                    f"Start at {graph.get_vertex_name(step.from_id)}, take Line {step.line} {step.edge_type} {step.direction}"
                )
                current_mode = mode
                segment_start = step.from_id
            elif mode != current_mode:
                if last_to_id is not None and segment_start is not None and last_to_id != segment_start:
                    instructions.append(f"Stay on until {graph.get_vertex_name(last_to_id)}")
                instructions.append(
                    f"Transfer at {graph.get_vertex_name(step.from_id)} to Line {step.line} {step.edge_type} {step.direction}"
                )
                current_mode = mode
                segment_start = step.from_id

            last_to_id = step.to_id
            i += 1

        if last_to_id is not None and segment_start is not None and last_to_id != segment_start:
            instructions.append(f"Stay on until {graph.get_vertex_name(last_to_id)}")

        return "\n".join(instructions)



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
    visual_lat: float
    visual_lon: float
    neighbours: dict[int, tuple[_Vertex, list[_Edge]]]

    def __init__(self, vertex_id: int, name: str, lat: float = 0.0, lon: float = 0.0, visual_lat: float = 0.0,
                 visual_lon: float = 0.0) -> None:
        self.vertex_id = vertex_id
        self.name = name
        self.lat = lat
        self.lon = lon
        self.neighbours = {}
        self.visual_lon = visual_lon
        self.visual_lat = visual_lat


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
        """
        Return the vertex objects of the given id in the graph
        """
        return self._vertices[id]

    def get_all_vertex_obj(self) -> set[_Vertex]:
        """
        Returns a set of all vertex objects in the graph
        """

        return {i for i in self._vertices.values()}

    def get_vertex_coordinates(self, id) -> tuple[float, float]:
        v = self._vertices[id]
        return (v.lat, v.lon)

    def get_vertex_name(self, id) -> str:
        """
        Returns the name of the vertex from given id
        """

        if id not in self._vertices:
            return "no vertex"
        return self._vertices[id].name

    def add_vertex(self, vertex_id: int,
                   name: str,
                   lat: float,
                   lon: float,
                   visual_lat: float,
                   visual_lon: float) -> None:
        """
        Add a vertex with the given item to this graph.
        The new vertex is not adjacent to any other vertices.
        """
        self._vertices[vertex_id] = _Vertex(vertex_id, name, lat, lon, visual_lat, visual_lon)

    def get_distance(self, id1: int, id2: int) -> float:
        """
        Returns the distance between two vertices in kilometers.
        """

        v1 = self._vertices[id1]
        v2 = self._vertices[id2]
        return hs.haversine((v1.lat, v1.lon), (v2.lat, v2.lon), unit=Unit.KILOMETERS)

    def add_edge(self, id1: Any, id2: Any, edge_type: str, line: str) -> None:
        """Add an edge between the two vertices with the given items in this graph. Include direction,
        line and edge type

        Raise a ValueError if id1 or id2 do not appear as vertices in this graph.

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
                d1, d2 = "towards Vaughan", "towards Finch"
            else:
                d1, d2 = "towards Finch", "towards Vaughan"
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

    def get_edge_obj(self, from_id: int, to_id: int, line: str | None) -> _Edge | None:
        """
        Return an edge object between from_id and to_id on the given line.
        Return None if no such edge exists.
        """
        if from_id not in self._vertices or to_id not in self._vertices:
            return None
        if to_id not in self._vertices[from_id].neighbours:
            return None

        for edge in self._vertices[from_id].neighbours[to_id][1]:
            if edge.line == line:
                return edge
        return None

    def find_shortest_path_all(self, start: int,
                               avoid_lines: set[str],
                               speeds: dict[str, float],
                               allow_bypass: bool = True,
                               avoid_edges: set[tuple[int, int, str | None]] | None = None) -> tuple[dict[int, float],
    dict[int, tuple[int, str, str | None, float, str | None]]]:

        """
        Finds the shortest path from start to all other vertices.
        Allows for only using the ttc, or walking (if allow_bypass = True)
        """

        avoid_edges = avoid_edges or set()

        all_times = {v: float("inf") for v in self._vertices}
        # Sets the default distance of all the vertices to infinity
        path = {}
        visited = set()
        unvisited = set(self._vertices.keys())
        all_times[start] = 0.0
        # Distance from start to start is 0

        while unvisited:
            # Find the unvisited vertex with the shortest travel time
            current_vertex = None
            min_dist = float("inf")
            for v in unvisited:
                if all_times[v] < min_dist:
                    min_dist = all_times[v]
                    current_vertex = v

            # If the closest vertex is unreacable (distance is inf) we are done
            if current_vertex is None:
                break

            current_v_obj = self._vertices[current_vertex]
            for neighbour_id, (_, edges) in current_v_obj.neighbours.items():

                # Skip neighbour if already done.
                if neighbour_id in visited:
                    continue

                # Finding fastest way to get to destination
                best_edge_time = float("inf")
                best_edge = None
                for edge in edges:
                    blocked_by_edge_delay = (
                            (current_vertex, neighbour_id, edge.line) in avoid_edges
                            or (neighbour_id, current_vertex, edge.line) in avoid_edges
                    )

                    if edge.line in avoid_lines or blocked_by_edge_delay:
                        continue
                    distance = self.get_distance(current_vertex, neighbour_id)
                    speed = speeds.get(edge.edge_type, 5.0)
                    edge_time = (distance / speed) * 60
                    if edge_time < best_edge_time:
                        best_edge_time = edge_time
                        best_edge = edge

                if best_edge_time != float("inf"):
                    if all_times[current_vertex] + best_edge_time < all_times[neighbour_id]:
                        all_times[neighbour_id] = all_times[current_vertex] + best_edge_time
                        path[neighbour_id] = (current_vertex, best_edge.edge_type,
                                              best_edge.line, best_edge_time,
                                              best_edge.direction)

                # If no transit line is available for this connection, walk optionally.
                if allow_bypass and best_edge is None:
                    station_pair = (min(current_vertex, neighbour_id), max(current_vertex, neighbour_id))
                    walk_time = WALKING_TIMES.get(station_pair, (
                                self.get_distance(current_vertex, neighbour_id) / speeds.get("walking", 5.0)) * 60)
                    if all_times[current_vertex] + walk_time < all_times[neighbour_id]:
                        all_times[neighbour_id] = all_times[current_vertex] + walk_time
                        path[neighbour_id] = (current_vertex, "walking", None, walk_time, None)

            visited.add(current_vertex)
            unvisited.remove(current_vertex)

        return all_times, path

    def check_vertex_in_graph(self, id) -> bool:
        """
        Returns True if the given vertex is in the graph.
        """
        if id in self._vertices:
            return True
        return False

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

    # def reconstruct_path_walk(self, prev: dict[int, tuple[int, str, str | None, float, str | None]], start: int,
    #                           end: int,
    #                           all_times: dict[int, float], walk_speed: float = 5.0) -> Path:
    #
    #     """Reconstruct a route and stop early if walking to destination is faster. Returns as a Path
    #     """
    #     if start == end:
    #         return Path([])
    #
    #     base_path = self.reconstruct_path(prev, start, end)
    #
    #     if base_path is None:
    #         return self.making_walking_path(start, end, walk_speed)
    #
    #     if not base_path.steps:
    #         return base_path
    #
    #     new_path = []
    #     for step in base_path.steps:
    #         new_path.append(step)
    #
    #         walk_time = (self.get_distance(step.to_id, end) / walk_speed) * 60
    #         remaining_time = all_times[end] - all_times[step.to_id]
    #
    #         if walk_time < remaining_time:
    #             new_path.append(Step(from_id=step.to_id, to_id=end, direction=None, edge_type="walking",
    #                                  line=None, time=walk_time))
    #             return Path(steps=new_path, walk_from_id=step.to_id, walk_to_id=end, walk_time=0.0)
    #
    #     return Path(steps=new_path)

    def making_walking_path(self, start_id: int, end_id: int, walk_speed: float = 5.0) -> Path:
        """
        Returns a path with one step if the user were to only walk from their start id to end id
        """

        if start_id == end_id:
            return Path([])

        walking_graph: dict[int, dict[int, float]] = {}
        for (v1, v2), t in WALKING_TIMES.items():

            # make sure v1 has a dictionary entry
            if v1 not in walking_graph:
                walking_graph[v1] = {}
            walking_graph[v1][v2] = t

            # make sure v2 has a dictionary entry
            if v2 not in walking_graph:
                walking_graph[v2] = {}
            walking_graph[v2][v1] = t

        # dijkstra over the walking graph
        dist = {start_id: 0.0}
        prev = {}
        unvisited = set(walking_graph.keys())

        while unvisited:
            current = min((v for v in unvisited if v in dist), key=lambda v: dist[v], default=None)
            if current is None or current == end_id:
                break
            unvisited.remove(current)
            for neighbour, t in walking_graph.get(current, {}).items():
                new_dist = dist[current] + t
                if new_dist < dist.get(neighbour, float("inf")):
                    dist[neighbour] = new_dist
                    prev[neighbour] = current

        if end_id in dist:
            steps = []
            current = end_id
            while current != start_id:
                previous = prev[current]
                t = WALKING_TIMES.get((min(previous, current), max(previous, current)), 0)
                steps.append(Step(from_id=previous, to_id=current, direction=None,
                                  edge_type="walking", line=None, time=t))
                current = previous
            steps.reverse()
            return Path(steps)

        # haversine estimate as a fallback
        distance = self.get_distance(start_id, end_id)
        total_time = (distance / walk_speed) * 60
        return Path([Step(from_id=start_id, to_id=end_id, direction=None,
                          edge_type="walking", line=None, time=total_time)])

    def get_nearest_non_avoided(self, station_id: int, avoid_line_vertex: dict[int, set[str]]) -> int | None:
        """
        Returns the id of the nearest neighbour of station_id where at least one line can still be
        used at the neighbour station.
        Returns None if no such neighbour exists.

        >>> g = TTCGraph()
        >>> g.add_vertex(1, 'Wilson', 43.7327, -79.4702)
        >>> g.add_vertex(2, 'Yorkdale', 43.7247, -79.4609)
        >>> g.add_vertex(3, 'Lawrence West', 43.7160, -79.4754)
        >>> g.add_edge(1, 2, 'subway', '1')
        >>> g.add_edge(2, 3, 'subway', '1')
        >>> g.get_nearest_non_avoided(2, {3: {'1'}})
        1
        >>> g.get_nearest_non_avoided(2, {1: {'1'}, 3: {'1'}}) is None
        True
        """
        vertex = self.get_vertex_obj(station_id)
        best_id = None
        best_dist = float("inf")

        for neighbour_id, neighbour_obj in vertex.neighbours.items():
            for edge in neighbour_obj[1]:
                if edge.line not in avoid_line_vertex.get(neighbour_id, set()):
                    dist = self.get_distance(station_id, neighbour_id)
                    if dist < best_dist:
                        best_dist = dist
                        best_id = neighbour_id

        return best_id

    # def plan_route(self, start: int, destination: int, avoid_stations: set[int],
    #                avoid_types: set[str], speeds: dict[str, float]) -> Path | None:
    #     """
    #     Plans a full route from start to destination, automatically handling avoided stations
    #     by walking around them. Covers three cases:
    #      - avoided start: walks to nearest non-avoided neighbour, then takes transit
    #      - avoided destination: takes transit to nearest non-avoided neighbour, then walks
    #      - avoided middle stations: Dijkstra skips them, walking fills the gap if needed
    #
    #     Returns None if no route can be found.
    #
    #     >>> g = TTCGraph()
    #     >>> g.add_vertex(1, 'Wilson', 43.7327, -79.4702)
    #     >>> g.add_vertex(2, 'Yorkdale', 43.7247, -79.4609)
    #     >>> g.add_vertex(3, 'Lawrence West', 43.7160, -79.4754)
    #     >>> g.add_vertex(4, 'Glencairn', 43.7247, -79.4500)
    #     >>> g.add_edge(1, 2, 'subway', '1')
    #     >>> g.add_edge(2, 3, 'subway', '1')
    #     >>> g.add_edge(1, 4, 'subway', '1')
    #     >>> g.add_edge(4, 3, 'subway', '1')
    #     >>> speeds = {'subway': 30.0, 'walking': 5.0}
    #     >>> p = g.plan_route(1, 3, set(), set(), speeds)
    #     >>> p.steps[0].from_id
    #     1
    #     >>> p2 = g.plan_route(1, 3, {2}, set(), speeds)
    #     >>> p2.steps[0].edge_type
    #     'subway'
    #     >>> p3 = g.plan_route(1, 3, {1}, set(), speeds)
    #     >>> p3.steps[0].edge_type
    #     'walking'
    #     >>> p3.steps[0].from_id
    #     1
    #     """
    #     actual_start = start
    #     actual_dest = destination
    #     walk_out = None
    #     walk_in = None
    #
    #     # if start is avoided, walk to nearest non-avoided neighbour first
    #     if start in avoid_stations:
    #         nearest = self.get_nearest_non_avoided(start, avoid_stations)
    #         if nearest is None:
    #             return None
    #         walk_out = self.making_walking_path(start, nearest, speeds["walking"])
    #         actual_start = nearest
    #
    #     # if destination is avoided, find nearest non-avoided neighbour to walk from at the end
    #     if destination in avoid_stations:
    #         nearest = self.get_nearest_non_avoided(destination, avoid_stations)
    #         if nearest is None:
    #             return None
    #         walk_in = self.making_walking_path(nearest, destination, speeds["walking"])
    #         actual_dest = nearest
    #
    #     # find the shortest path between adjusted start and destination
    #     all_times, prev = self.find_shortest_path_all(actual_start, avoid_stations, avoid_types, speeds)
    #     transit_path = self.reconstruct_path_walk(prev, actual_start, actual_dest, all_times, speeds["walking"])
    #
    #     if transit_path is None:
    #         return None
    #
    #     # stitch together walk_out + transit + walk_in
    #     full_steps = []
    #     if walk_out:
    #         full_steps += walk_out.steps
    #     full_steps += transit_path.steps
    #     if walk_in:
    #         full_steps += walk_in.steps
    #
    #     return Path(full_steps)
