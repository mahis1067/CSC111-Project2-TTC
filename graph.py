from __future__ import annotations
from typing import Any
import math
import haversine as hs
from haversine import Unit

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

    direction: str
    distance: float
    type: str
    line: str

    def __init__(self, direction: str, distance: float, type: str, line: str) -> None:
        self.direction = direction
        self.distance = distance
        self.type = type
        self.line = line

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


    def add_edge(self, id1: Any, id2: Any, type: str, distance: float, line: str) -> None:
        """Add an edge between the two vertices with the given items in this graph.

        Raise a ValueError if item1 or item2 do not appear as vertices in this graph.

        Preconditions:
            - item1 != item2
        """

        if id1 in self._vertices and id2 in self._vertices:
            v1 = self._vertices[id1]
            v2 = self._vertices[id2]

            if line == "1":
                d1 = "southbound"
                d2 = "northbound"
            else:
                d1 = "westbound"
                d2 = "eastbound"

            e1 = _Edge(d1, distance, type, line)
            e2 = _Edge(d2, distance, type, line)

            # Add the new edge
            if id2 in v1.neighbours:
                v1.neighbours[id2][1].append(e1)
            else:
                v1.neighbours[id2] = (v2, [e1])

            if id1 in v2.neighbours:
                v2.neighbours[id1][1].append(e2)
            else:
                v2.neighbours[id1] = (v1, [e2])
        else:
            raise ValueError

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
                    edge_time = (edge.distance / speeds[edge.type])*60
                    if edge_time < best_edge_time:
                        best_edge_time = edge_time
                        best_edge = edge

                if best_edge_time == float("inf"):
                    continue

                new_times = all_times[current_vertex] + best_edge_time

                if new_times < all_times[neighbour_id]:   #Replace the shortest distance collected with the new distance
                    all_times[neighbour_id] = new_times
                    path[neighbour_id] = (current_vertex, best_edge.type, best_edge.line, new_times)

            visited.add(current_vertex)
            unvisited.remove(current_vertex)

        return all_times, path

    def reconstruct_path_walk(self, prev: dict[int, tuple[int, str, str, int]], start: int, end: int,
                              all_times: dict[int, float], walk_speed: float = 3.0) -> dict[str, Any]:

        """
        print details of the shortest path aswell as the walk version of the path which is done by reconstructing the path
        but instead comparing the distance last in the path compared to the distance
        between the current stop and the destination
        if the path between is shorter than wheterve was left in that shortest path
        make the alternative route to just walk the rest of the way

        this should be done recontructing the path, calculating the total
        time after each step and comparing it to the distance straight to the destination and
        somparing the walking time (3km/h)

        if the walking time is faster, stop reconstucting the path and just say (walk the rest of the way)

        """


    def print_path_details(self):
        """
        show better
        """

    def reconstruct_path(self, prev: dict[int, tuple[int, str, str]], start: int, end: int) -> tuple[list[int], float]:

        path = []
        total_time = 0
        current = end

        if end not in prev and end != start:
            return ([], total_time)

        while current != start:
            path.append(prev[current])
            if current not in prev:
                return ([], total_time)
            current = prev[current][0]
            total_time += prev[current][1]

        path.reverse()
        return (path, total_time)









