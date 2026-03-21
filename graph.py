from __future__ import annotations
from typing import Any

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
    neighbours: dict[int, list[_Vertex, list[_Edge]]]

    def __init__(self, id: int, name: str, lat: float = 0.0, lon: float = 0.0) -> None:
        self.id = id
        self.name = name
        self.lat = lat
        self.lon = lon
        self.neighbours = {}

class _Edge:

    direction: str
    distance: int
    type: str
    line: str

    def __init__(self, direction: str, distance: int, type: str, line: str) -> None:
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

    def get_direction(self, id1: int, id2: int, line: str) -> str:
        """Returns the direction to go from the vertex attributed to id1 to vertex attributed to id2.
        """

        v1 = self._vertices[id1]
        v2 = self._vertices[id2]

        delta_lat = v2.lat - v1.lat
        delta_lon = v2.lon - v1.lon

        if line in [1]:
            if abs(delta_lat) < abs(delta_lon):
                if delta_lat > 0:
                    return "northbound"
                else:
                    return "southbound"
            else:
                if delta_lon > 0:
                    return "eastbound"
                else:
                    return "westbound"
        else:
            if abs(delta_lat) > abs(delta_lon):
                if delta_lat > 0:
                    return "northbound"
                else:
                    return "southbound"
            else:
                if delta_lon > 0:
                    return "eastbound"
                else:
                    return "westbound"


    def get_distance(self, id1: int, id2: int) -> int:
        ...


    def add_edge(self, id1: Any, id2: Any, type: str, distance: int, line: str) -> None:
        """Add an edge between the two vertices with the given items in this graph.

        Raise a ValueError if item1 or item2 do not appear as vertices in this graph.

        Preconditions:
            - item1 != item2
        """

        if id1 in self._vertices and id2 in self._vertices:
            v1 = self._vertices[id1]
            v2 = self._vertices[id2]

            e1 = _Edge(self.get_direction(id1, id2, line), distance, type, line)
            e2 = _Edge(self.get_direction(id2, id1, line), distance, type, line)

            # Add the new edge
            if v2 in v1.neighbours and v1 in v2.neighbours:
                v1.neighbours[id2][1].append(e1)
                v2.neighbours[id1][1].append(e2)

            v1.neighbours.update({id2: [v2, [e1]]})
            v2.neighbours.update({id1: [v1, [e2]]})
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

    def find_shortest_path_all(self, start: int, avoid_vertices: set[int], avoid_types: set[str]) -> tuple[dict[int, float], dict[int, int]]:
        """
        Finds the shortest path from start to all other vertices.

        Returns:
        ({vertex id: distance from start}, {vertex id: previous vertex id})
        graph = TTCGraph()
        graph.add_vertex(10, "A")
        graph.add_vertex(20, "B")
        graph.add_vertex(30, "C")
        graph.add_vertex(40, "D")
        graph.add_vertex(50, "E")
        graph.add_vertex(60, "F")
        graph.add_edge(10, 20, "subway", 2, "W")
        graph.add_edge(10, 40, "subway", 8, "W")
        graph.add_edge(20, 50, "subway", 6, "W")
        graph.add_edge(50, 30, "subway", 9, "W")
        graph.add_edge(40, 60, "subway", 2, "W")
        graph.add_edge(60, 30, "subway", 3, "W")
        graph.add_edge(20, 40, "street", 5, "W")
        graph.add_edge(40, 50, "street", 3, "W")
        graph.add_edge(50, 60, "street", 1, "W")
        graph.find_shortest_path_all(10, set(), set())
        """

        all_distance = {v: float("inf") for v in self._vertices}
        # Sets the default distance of all the vertices to infinity

        path = {}

        visited = set()
        unvisited = set(self._vertices.keys())

        all_distance[start] = 0
        # Distance from start to start is 0

        while len(visited) < len(self._vertices):   #Go through until all vertices have been visted

            current_vertex = None    #Set current vertex as None
            min_dist = float("inf")  #default min distance is infinity

            # Find closest unvisited node
            for v in unvisited:
                if all_distance[v] < min_dist:
                    min_dist = all_distance[v]
                    current_vertex = v

            # If no reachable node remains
            if current_vertex is None:
                break

            for neighbour_id, (neighbour, edge) in self._vertices[current_vertex].neighbours.items():
                #loop through the current vertex's neighbours

                # Skip avoided nodes/types
                if neighbour_id in avoid_vertices or edge.type in avoid_types:
                    continue

                # Skip already visited nodes
                if neighbour_id in visited:
                    continue

                # Calculate new distance
                new_distance = all_distance[current_vertex] + edge.distance

                if new_distance < all_distance[neighbour_id]:   #Replace the shortest distance collected with the new distance
                    all_distance[neighbour_id] = new_distance
                    path[neighbour_id] = current_vertex

            visited.add(current_vertex)
            unvisited.remove(current_vertex)

        return all_distance, path

    def reconstruct_path(self, prev: dict[int, int], start: int, end: int) -> list[int]:
        path = []
        current = end

        if end not in prev and end != start:
            return []

        while current != start:
            path.append(current)
            if current not in prev:
                return []
            current = prev[current]

        path.append(start)
        path.reverse()
        return path









