from __future__ import annotations
from typing import Any

class _Vertex:
    """
    A vertex in the graph representing stations and stops

    Instance Attributes:
        - id: The id of the vertex.
        - name: The name of the station or stop attributed with the vertex.
        - type: The type of the vertex, either subway station for street car stop.
        - neighbours: A dictionary mapping (distance between vertices: (type of connection, direction)) to another vertex

    Representation Invariants:
        - self not in self.neighbours
        - all(self in u.neighbours for u in self.neighbours)
        - type == "subway" or type == "street car"
    """

    id: int
    name: str
    type: str
    neighbours: dict[tuple[int, tuple[str, str]], _Vertex]

    def __init__(self, id: int, name: str, type: str) -> None:
        self.id = id
        self.name = name
        self.type = type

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


