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
from graph import TTCGraph, Path
import clean_data
from decision_tree import build_tree, predict
from clean_data import load_data

GRAPH = None


def get_current_hour_category() -> str:
    """Returns the rush hour category for the current time of day.
    Uses the current time and classifies it as
    one of: 'morning_rush', 'afternoon', 'evening_rush', or 'night'."""
    current_time = datetime.now().strftime("%H:%M")
    return clean_data.get_rush_hour_category(current_time)


def add_all_vertices(ttcgraph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:
    """
    Adds all vertices to a TTCGraph from three JSON files for subways, LRTs, and streetcars.
    Each vertex represents a station or stop, and is stored with its name, location coordinates,
    and visual coordinates.
    """

    for file in [subway_file, lrt_file, streetcar_file]:
        with open(file, "r") as s:
            data = json.load(s)

            for vertex_group in data.get('vertices', []):
                ttcgraph.add_vertex(vertex_group['id'], vertex_group['name'], (vertex_group['lat'],
                                    vertex_group['lon']),
                                    (vertex_group['visual_lon'],
                                    vertex_group['visual_lat']))


def _expand(stops: list, transit_type: str, ttcgraph: TTCGraph, line: str) -> None:
    """Helper function for add_all_edges()."""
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


def _load_add_edge(transit_type: str, file: str, ttcgraph: TTCGraph) -> None:
    """Helper function for all_all_edges()."""
    with open(file, "r") as s:
        data = json.load(s)

        for edge_group in data.get('edges', []):
            for line, stops in edge_group.items():

                _expand(stops, transit_type, ttcgraph, line)


def add_all_edges(ttcgraph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:
    """
    Adds all edges to a TTCGraph from three JSON files for subways, LRTs, and streetcars.
    Each edge represents a direct connection between two adjacent stations on a given line.
    """

    for file in [subway_file, lrt_file, streetcar_file]:
        if file == subway_file:
            transit_type = "subway"
        elif file == lrt_file:
            transit_type = "lrt"
        else:
            transit_type = "streetcar"

        _load_add_edge(transit_type, file, ttcgraph)


def initialize_graph(ttcgraph: TTCGraph) -> None:
    """
    Initializes the given TTCGraph by adding all vertices and edges from the
    subway, LRT, and streetcar JSON files.
    """
    add_all_vertices(ttcgraph, "names/subway_names.json",
                     "names/lrt_names.json", "names/streetcar_names.json")
    add_all_edges(ttcgraph, "names/subway_names.json",
                  "names/lrt_names.json", "names/streetcar_names.json")


def get_speeds(rush_hour: str) -> dict[str, int]:
    """
    Returns a dictionary mapping each transit type to its average speed in km/h,
    adjusted based on whether it is currently rush hour. During rush hour, speeds
    are reduced to reflect higher congestion and more frequent stops
    """
    if rush_hour in ["evening_rush", "morning_rush"]:
        return {"subway": 15, "lrt": 10, "streetcar": 8, "walking": 5}
    else:
        return {"subway": 20, "lrt": 15, "streetcar": 10, "walking": 5}


def generate_nodelay_path(ttcgraph: TTCGraph, start: int, end: int, speeds: dict) -> Path:
    """
    Returns the shortest path from start to end assuming no delays, using Dijkstra's
    algorithm. This path represents the route the user would take if they waited for
    the delay to end and service resumed normally.

    Preconditions:
     - start and end are valid vertex IDs in ttcgraph
    """
    _, prev = ttcgraph.find_shortest_path_all(start, set(), speeds, False, set())
    return ttcgraph.reconstruct_path(prev, start, end)


def generate_delay_path(ttcgraph: TTCGraph, start_dl: int, end_dl: int,
                        line: str | None, speeds: dict) -> set:
    """
    Returns a set of edge tuples representing the edges affected by the delay on the
    given line between start_dl and end_dl. These edges will be avoided when generating
    alternate reroute paths. Returns an empty set if no line is specified.

    Preconditions:
     - start_dl and end_dl are valid vertex IDs in ttcgraph
     - line is None or line in {'1', '2', '4', '5', '6'}
    """
    if line is None:
        return set()

    non_delay_lines = {i for i in ["1", "2", "4", "5", "6"] if i != str(line)}

    _, prev = ttcgraph.find_shortest_path_all(start_dl, non_delay_lines,
                                              speeds, False, set())
    delay_path = ttcgraph.reconstruct_path(prev, start_dl, end_dl)
    return delay_path.get_edges_tuples()


def generate_reroute_nowalk(ttcgraph: TTCGraph, start: int, end: int, speeds: dict, avoid_edges: set) -> Path:
    """
    Returns the shortest alternate path from start to end that avoids the delayed edges,
    using only public transit and no walking.

    Preconditions:
     - start and end are valid vertex IDs in ttcgraph
    """
    _, prev = ttcgraph.find_shortest_path_all(start, set(), speeds, False, avoid_edges)
    return ttcgraph.reconstruct_path(prev, start, end)


def generate_reroute_withwalk(ttcgraph: TTCGraph, start: int, end: int, speeds: dict, avoid_edges: set) -> Path:
    """
    Returns the shortest alternate path from start to end that avoids the delayed edges,
    allowing the user to walk between stations where necessary.

    Preconditions:
     - start and end are valid vertex IDs in ttcgraph
    """
    _, prev = ttcgraph.find_shortest_path_all(start, set(), speeds, True, avoid_edges)
    return ttcgraph.reconstruct_path(prev, start, end)


def generate_walk_only(ttcgraph: TTCGraph, start: int, end: int, walking_speed: int) -> Path:
    """
    Returns a path consisting entirely of walking from start to end, with no
    use of public transit.
    Preconditions:
     - start and end are valid vertex IDs in ttcgraph
     - walking_speed > 0
    """
    return ttcgraph.making_walking_path(start, end, walking_speed)


def generate_path(ttcgraph: TTCGraph, start_end: tuple[int, int],
                  start_end_dl: tuple[int, int], delay_info: tuple[str | int, str, str]) -> tuple:

    """Generates all four route options for the user given their start, destination, delay
    location, and delay information."""

    start, end = start_end
    start_dl, end_dl = start_end_dl
    line, weather, tpe = delay_info

    initialize_graph(ttcgraph)

    rush_hour = get_current_hour_category()
    speeds = get_speeds(rush_hour)

    # Paths
    nodelay_path = generate_nodelay_path(ttcgraph, start, end, speeds)
    avoid_edges = generate_delay_path(ttcgraph, start_dl, end_dl, line, speeds)

    reroute_nowalk = generate_reroute_nowalk(ttcgraph, start, end, speeds, avoid_edges)
    reroute_withwalk = generate_reroute_withwalk(ttcgraph, start, end, speeds, avoid_edges)
    walk_only = generate_walk_only(ttcgraph, start, end, speeds["walking"])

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

    return nodelay_path, reroute_nowalk, reroute_withwalk, walk_only, predicted_delay


def get_graph() -> TTCGraph:
    """Returns the global graph, initializing it if necessary."""
    global GRAPH
    if GRAPH is None:
        GRAPH = TTCGraph()
        add_all_vertices(GRAPH, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
        add_all_edges(GRAPH, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
    return GRAPH


if __name__ == "__main__":
    import python_ta

    python_ta.check_all(config={
        'max-line-length': 120,
        'disable': ['static_type_checker'],
        'extra-imports': ['json', 'datetime', 'graph', 'clean_data', 'decision_tree', 'visualization'],
        'allowed-io': ['_load_add_edge', 'add_all_vertices'],
        'max-nested-blocks': 5,
        'max-locals': 26,
    })
    import visualization
    visualization.initialize_app()
    visualization.APP.run(port=8072)
