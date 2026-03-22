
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
            transit_type = "subway"
        elif file == lrt_file:
            transit_type = "lrt"
        else:
            transit_type = "streetcar"

        with open(file, "r") as s:
            data = json.load(s)

            for edge_group in data.get('edges', []):
                for line, stops in edge_group.items():

                    expanded_stops = []

                    for item in stops:
                        if isinstance(item, list):
                            expanded_stops.extend(range(item[0], item[1]+1))
                        else:
                            expanded_stops.append(item)

                    for i in range(len(expanded_stops) - 1):
                        a = expanded_stops[i]
                        b = expanded_stops[i + 1]

                        distance = graph.get_distance(a, b)

                        graph.add_edge(a, b, transit_type, distance, line)



graph = TTCGraph()
add_all_vertices(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
add_all_edges(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")

for i in range(110):
    print(f"{i} : {graph.get_neighbours_names(i)}")

for i in range(5001, 5011):
    print(f"{i} : {graph.get_neighbours_names(i)}")

speeds = {"subway": 30.0, "lrt": 20.0, "streetcar": 10.0}

all_times, prev = graph.find_shortest_path_all(1, set(), set(), speeds)
# print(all_times)
# print(prev)
destination = 5003
print(graph.reconstruct_path(prev, 1, destination))
print(graph.reconstruct_path_walk(prev, 1, destination, all_times))
print(all_times)
