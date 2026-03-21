
from graph import TTCGraph
import json

def add_all_vertices(graph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:

    for file in [subway_file, lrt_file, streetcar_file]:
        with open(file, "r") as s:
            data = json.load(s)

            for vertex_group in data.get('vertices', []):
                graph.add_vertex(vertex_group['id'],
                                    vertex_group['name'],
                                    vertex_group['lat'],
                                    vertex_group['lon'])



def add_all_edges(graph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:

    for file in [subway_file, lrt_file, streetcar_file]:
        if file == subway_file:
            type = "subway"
        elif file == lrt_file:
            type = "lrt"
        else:
            type = "streetcar"

        with open(file, "r") as s:
            data = json.load(s)
            print(type)

            for edge_group in data.get('edges', []):
                prev = None
                for line, stops in edge_group.items():

                    for item in stops:
                        if isinstance(item, list):
                            for i in range(item[0], item[1]):
                                print(i)
                                print(i+1)
                                distance = graph.get_distance(i, i+1)
                                graph.add_edge(i, i+1, type, distance, line)
                                prev = i+1
                        else:
                            if prev is not None:
                                print(prev)
                                print(item)
                                distance = graph.get_distance(prev, item)
                                graph.add_edge(prev, item, type, distance, line)

                            prev = item



graph = TTCGraph()
add_all_vertices(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
add_all_edges(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")

for i in range(110):
    print(f"{i} : {graph.get_neighbours_names(i)}" )

