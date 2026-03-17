from __future__ import annotations
from typing import Any

class _Vertex:
    """
    A vertex in the graph representing stations and stops

    Instance Attributes:
        - id: The id of the vertex.
        - name: The name of the station or stop attributed with the vertex.
        - type: The type of the vertex, either subway station for street car stop.
        - neighbours: A dictionary mapping the id of another vertex to (_Vertex, distance, type, direction)

    Representation Invariants:
        - self not in self.neighbours
        - all(self in u.neighbours for u in self.neighbours)
        - type == "subway" or type == "street car"
    """

    id: int
    name: str
    type: str
    neighbours: dict[int, tuple[_Vertex, int, str, str]]

    def __init__(self, id: int, name: str, type: str) -> None:
        self.id = id
        self.name = name
        self.type = type
        self.neighbours = {}

class TTCGraph:
    """
    A graph mapping all TTC subway and stree car routes.

        Representation Invariants:
            - all(item == self._vertices[item].item for item in self._vertices)
        """
    # Private Instance Attributes:
    #     - _vertices:
    #         A collection of the vertices contained in this graph.
    #         Maps item to _Vertex object.

    _vertices: dict[int, _Vertex]

    def __init__(self) -> None:
        self._vertices = {}

    def add_vertex(self, id: int, name: str, type: str) -> None:
        """Add a vertex with the given item to this graph.

        The new vertex is not adjacent to any other vertices.
        """
        self._vertices[id] = _Vertex(id, name, type)

    def add_edge(self, id1: Any, id2: Any, type: str, id1_id2_direction: str, distance: int) -> None:
        """Add an edge between the two vertices with the given items in this graph.

        Raise a ValueError if item1 or item2 do not appear as vertices in this graph.

        Preconditions:
            - item1 != item2
        """

        if id1_id2_direction == "W":
            id2_id1_direction = "E"
        elif id1_id2_direction == "S":
            id2_id1_direction = "N"
        elif id1_id2_direction == "N":
            id2_id1_direction = "S"
        elif id1_id2_direction == "E":
            id2_id1_direction = "W"
        else:
            id2_id1_direction = None

        if id1 in self._vertices and id2 in self._vertices:
            v1 = self._vertices[id1]
            v2 = self._vertices[id2]

            # Add the new edge
            v1.neighbours.update({id1: (v2, distance, type, id1_id2_direction)})
            v2.neighbours.update({id1: (v1, distance, type, id2_id1_direction)})
        else:
            raise ValueError

    def get_neighbours_names(self, id: Any) -> set:
        """Return a set of the neighbours of the given item.

        Note that the *items* are returned, not the _Vertex objects themselves.

        Raise a ValueError if item does not appear as a vertex in this graph.
        """
        if id in self._vertices:
            v = self._vertices[id]
            return {info[0].name for _, info in v.neighbours.values()}
        else:
            raise ValueError

    def find_shortest_path_all(self, start: int, visited, unvisited) -> tuple[dict[int, float], dict[int, int]]:

        """
        Finds the shortest path
        Output will be
        ({vertex id: distance from start}, {next vertex id: previous vertex id})

        """

        all_distance = {v: float("inf") for v in self._vertices}
        # collects a dictionary all of all the stations in the graph, as placeholder keeping infinity as the current unknown shortest distance

        path = {}
        visited = set()
        unvisited = {v for v in self._vertices}

        all_distance[start] = 0
        # distance between start and start is 0

        while len(visited) < len(self._vertices):   # while the length of visited is less than the number of vertices

            current_vertex = None
            min_dist = float("inf")

            for v in unvisited:
                assert v not in visited
                if all_distance[v] < min_dist:
                    min_dist = all_distance[v]
                    current_vertex = v

            if current_vertex is None:
                break
            # find the closest neighbour to current

            visited.add(current_vertex)
            unvisited.remove(current_vertex)

            for neighbour_id, (neighbour, distance, type, _) in curr








