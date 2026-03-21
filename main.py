
from graph import TTCGraph
import json

def add_all_vertices(graph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:

    for file in [subway_file, lrt_file, streetcar_file]:
        with open(file, "r") as s:
            data = json.load(s)

            for i_data in data.get('vertices', []):
                graph.add_vertex(i_data['id'],
                                    i_data['name'],
                                    i_data['lat'],
                                    i_data['lon'])



def add_all_edges(graph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:

    for file in [subway_file, lrt_file, streetcar_file]:
        with open(file, "r") as s:
            data = json.load(s)

            for i_data in data.get('edges', []):
                for stops in range(len(i_data)):
                    if stops.islist():
                        for i in range(stops[0], stops[1]-1):
                            graph.add_edge(i, i+1)
                    else:


