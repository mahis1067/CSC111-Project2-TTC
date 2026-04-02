"""
CSC111 Winter 2026 Project 2: Main

Instructions (READ THIS FIRST!)
===============================
This Python module contains functions to run the entire program.
The start the project, simply run this file

Copyright and Usage Information
===============================

This file is provided solely for the personal and private use of Mahi Shah, Iman Imran, Jasmine Bui
and the TA that marks this project.

This file is Copyright (c) Mahi Shah, Iman Imran, and Jasmine Bui
"""
import json
from datetime import datetime
from graph import TTCGraph
import clean_data
from decision_tree import build_tree, predict
from clean_data import load_data

GRAPH = None


def get_current_hour_category() -> str:
    """Return whether it is in rush hour."""
    current_time = datetime.now().strftime("%H:%M")
    return clean_data.get_rush_hour_category(current_time)


def add_all_vertices(ttcgraph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:
    """
    Adds all vertices to a TTCGraph from three json files for subways, lrts and streetcars
    """

    for file in [subway_file, lrt_file, streetcar_file]:
        with open(file, "r") as s:
            data = json.load(s)

            for vertex_group in data.get('vertices', []):
                ttcgraph.add_vertex(vertex_group['id'], vertex_group['name'], vertex_group['lat'],
                                    vertex_group['lon'],
                                    vertex_group['visual_lat'],
                                    vertex_group['visual_lon'])


def add_all_edges(ttcgraph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:
    """
    Adds all edges to a TTCgraph from three json files for subways, lrts and streetcars
    """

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
                            expanded_stops.extend(range(item[0], item[1] + 1))
                        else:
                            expanded_stops.append(item)

                    for i in range(len(expanded_stops) - 1):
                        a = expanded_stops[i]
                        b = expanded_stops[i + 1]

                        ttcgraph.add_edge(a, b, transit_type, line)


def generate_path(ttcgraph: TTCGraph, start: int, end: int,
                  start_dl: int, end_dl: int, line: str | int | None, weather: str, tpe: str) -> tuple:
    """Generate the paths using the user inputs."""

    add_all_vertices(ttcgraph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
    add_all_edges(ttcgraph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")

    rush_hour = get_current_hour_category()

    if rush_hour == "evening_rush" or rush_hour == "morning_rush":
        speeds = {"subway": 20, "lrt": 10, "streetcar": 8, "walking": 5}
    else:
        speeds = {"subway": 20, "lrt": 15, "streetcar": 10, "walking": 5}

    line_str = str(line) if line is not None else None
    non_delay_lines = {i for i in ["1", "2", "4", "5", "6"] if i != line_str} if line_str else set()

    # no delay path
    _, prev_nodelay = ttcgraph.find_shortest_path_all(start, set(), speeds, False, set())
    nodelay_path = ttcgraph.reconstruct_path(prev_nodelay, start, end)

    avoid_edges = set()

    if line_str is not None:
        _, prev_delay = ttcgraph.find_shortest_path_all(start_dl, non_delay_lines, speeds, False, set())
        delay_path = ttcgraph.reconstruct_path(prev_delay, start_dl, end_dl)
        avoid_edges = delay_path.get_edges_tuples()

    _, prev_reroutedelay = ttcgraph.find_shortest_path_all(start, set(), speeds, False, avoid_edges)
    reroute_nowalk_path = ttcgraph.reconstruct_path(prev_reroutedelay, start, end)

    _, prev_reroutedelay_withwalk = ttcgraph.find_shortest_path_all(start, set(), speeds, True, avoid_edges)
    reroute_withwalk_path = ttcgraph.reconstruct_path(prev_reroutedelay_withwalk, start, end)
    reroute_onlywalk_path = ttcgraph.making_walking_path(start, end, speeds["walking"])

    if line in {"1", "2", "4"}:
        rows = load_data("delay_data/subway_data/subway_data_2025.csv", "subway")
        rows += load_data("delay_data/subway_data/subway_data_2024.xlsx", "subway")
    else:
        rows = load_data("delay_data/lrt_data/lrt_data.csv", "lrt")
        rows += load_data("delay_data/lrt_data/generated_lrt_data.csv", "lrt")

    tree = build_tree(rows, ["category", "rush_hour_category", "station"])
    sample = {
        "category": tpe,
        "rush_hour_category": rush_hour,
        "station": ttcgraph.get_vertex_name(start_dl)
    }
    predicted_delay = predict(tree, sample, weather)

    station_ids_on_route = {step.from_id for step in nodelay_path.steps} | {step.to_id for step in nodelay_path.steps}
    if start_dl not in station_ids_on_route:
        predicted_delay = 0

    return nodelay_path, reroute_nowalk_path, reroute_withwalk_path, reroute_onlywalk_path, predicted_delay


def get_graph() -> TTCGraph:
    """Returns the global graph, initializing it if necessary."""
    global GRAPH
    if GRAPH is None:
        GRAPH = TTCGraph()
        add_all_vertices(GRAPH, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
        add_all_edges(GRAPH, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
    return GRAPH


if __name__ == "__main__":
    # import python_ta
    #
    # python_ta.check_all(config={
    #     'max-line-length': 120,
    #     'disable': ['static_type_checker']
    # })
    import visualization
    visualization.initialize_app()
    visualization.APP.run(port=8072)
