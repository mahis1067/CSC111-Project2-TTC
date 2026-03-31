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

from graph import TTCGraph
from datetime import datetime
import json
import clean_data
import random
from decision_tree import build_tree, predict
from clean_data import load_data
import visualization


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
                            expanded_stops.extend(range(item[0], item[1]+1))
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

    _, prev_reroutedelay_withwalk = graph.find_shortest_path_all(start, set(), speeds, True, avoid_edges)
    reroute_withwalk_path = ttcgraph.reconstruct_path(prev_reroutedelay_withwalk, start, end)
    reroute_onlywalk_path = ttcgraph.making_walking_path(start, end, speeds["walking"])

    # predicted delay
    if tpe == "subway":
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
    print(predicted_delay)
    print(weather)

    return nodelay_path, reroute_nowalk_path, reroute_withwalk_path, reroute_onlywalk_path, predicted_delay


def testing() -> None:

    ttcgraph = TTCGraph()
    add_all_vertices(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
    add_all_edges(ttcgraph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")

    tpe = random.choice(["subway", "lrt"])

    if tpe == "subway":
        rows = load_data("delay_data/subway_data/subway_data_2025.csv", "subway")
        rows += load_data("delay_data/subway_data/subway_data_2024.xlsx", "subway")
    else:
        rows = load_data("delay_data/lrt_data/lrt_data.csv", "lrt")
        rows += load_data("delay_data/lrt_data/generated_lrt_data.csv", "lrt")

    tree = build_tree(rows, ["category", "rush_hour_category", "station"])

    all_ids = sorted(v.vertex_id for v in ttcgraph.get_all_vertex_obj())
    all_edge_lines = set()
    for vertex_id in all_ids:
        current_vertex = ttcgraph.get_vertex_obj(vertex_id)
        for _, (_, edges) in current_vertex.neighbours.items():
            all_edge_lines.update(edge.line for edge in edges if edge.line is not None)

    start = random.choice(all_ids)
    destination = random.choice([i for i in all_ids if i != start])
    avoid_line = set(random.sample(list(all_edge_lines), k=random.randint(0, min(4, len(all_edge_lines)))))
    avoid_edge: set[tuple[int, int, str | None]] = set()

    for _ in range(random.randint(0, 8)):
        from_id = random.choice(all_ids)
        neighbour_ids = list(ttcgraph.get_vertex_obj(from_id).neighbours.keys())
        if not neighbour_ids:
            continue
        to_id = random.choice(neighbour_ids)
        candidate_edges = ttcgraph.get_vertex_obj(from_id).neighbours[to_id][1]
        if not candidate_edges:
            continue
        delayed_edge = random.choice(candidate_edges)
        avoid_edge.add((from_id, to_id, delayed_edge.line))

    speeds = {"subway": 30.0 - 10, "lrt": 20.0, "streetcar": 10.0, "walking": 5.0}

    print(f"Start: {ttcgraph.get_vertex_name(start)}")
    print(f"Destination: {ttcgraph.get_vertex_name(destination)}")
    print(f"Avoid specific edges: {avoid_edge}")
    print(f"Avoid: {avoid_line}")

    _, prev_no_walk = ttcgraph.find_shortest_path_all(start, avoid_line, speeds, allow_bypass=False,
                                                      avoid_edges=avoid_edge)
    print("NORMAL PATH NO WALKING")
    normal_path = ttcgraph.reconstruct_path(prev_no_walk, start, destination)
    if not normal_path.steps:
        print("No route is available that only uses the subway.")
    else:
        print(normal_path.print_instruction(ttcgraph))
        print(f"Total Time: {round(normal_path.total_time())} min")

    print("======================================================")

    _, prev_with_walk = ttcgraph.find_shortest_path_all(start, avoid_line, speeds, allow_bypass=True,
                                                        avoid_edges=avoid_edge)
    print("PATH WITH WALKING")
    smart_path = ttcgraph.reconstruct_path(prev_with_walk, start, destination)
    print(smart_path.print_instruction(ttcgraph))
    print(f"Total Time: {round(smart_path.total_time())} min")

    print("======================================================")

    only_walk_path = ttcgraph.making_walking_path(start, destination, speeds["walking"])
    print("PATH ONLY WALKING")
    print(only_walk_path.print_instruction(ttcgraph))
    print(f"Total Time: {round(only_walk_path.total_time())} min")

    print("======================================================")

    # wait for the delay to clear path
    _, prev_no_delay = ttcgraph.find_shortest_path_all(start, set(), speeds, allow_bypass=False)
    no_delay_path = ttcgraph.reconstruct_path(prev_no_delay, start, destination)

    rush_hour = get_current_hour_category()
    category = random.choice(["mechanical", "police", "trespasser", "alarm", "security", "weather", "medical",
                              "operational", "other"])
    weather = random.choice(["clear", "rain", "snow"])

    data = {
        "category": category,
        "rush_hour_category": rush_hour,
        "station": ttcgraph.get_vertex_name(start)
    }

    predicted_delay = predict(tree, data, weather)
    wait_clear_time = predicted_delay + no_delay_path.total_time()

    print("WAIT FOR DELAY TO CLEAR AND THEN TAKE NORMAL ROUTE")
    print(f"type={category}, transport={tpe}, weather={weather})")
    if not no_delay_path.steps:
        print("No route found.")

    else:
        print(no_delay_path.print_instruction(ttcgraph))
        start_name = ttcgraph.get_vertex_name(start)
        print(f"Waiting for {category} delay at {start_name} to clear: {round(predicted_delay)} min")
        print(f"Total Expected Time: {round(wait_clear_time)} min")

    print("======================================================")


def testing2() -> None:
    for i in range(71):
        print(f"{graph.get_vertex_name(i)}: {graph.get_neighbours_names(i)}")

    for i in range(110):
        print(f"{i} : {graph.get_neighbours_names(i)}")

    for i in range(5001, 5011):
        print(f"{i} : {graph.get_neighbours_names(i)}")

    rush_hour = get_current_hour_category()
    if rush_hour:
        speeds = {"subway": 20, "lrt": 5, "streetcar": 5, "walking": 5}
    else:
        speeds = {"subway": 30, "lrt": 10, "streetcar": 10, "walking": 5}

    while True:
        start = int(input("Start of the shortest route found: "))
        destination = int(input("Destination: "))

        avoid_line = set()
        avoid_edge = set()
        v = None

        while v != "STOP":
            v = input("Enter delayed edge start station id (or STOP): ")
            if v != "STOP":
                from_id = int(v)
                to_id = int(input("Enter delayed edge end station id: "))
                line = input("Enter affected line on that edge: ")
                edge_obj = graph.get_edge_obj(from_id, to_id, line)
                if edge_obj is None:
                    print("That edge does not exist. Skipping.")
                else:
                    avoid_edge.add((from_id, to_id, line))

        v = None
        while v != "STOP":
            v = input("Enter line to avoid (Enter STOP to stop): ")
            if v != "STOP":
                avoid_line.add(v)

            print("\n--- Delay Prediction Details ---")
            category = input("Enter delay type (e.g., mechanical, police, medical): ").lower()
            weather = input("Enter weather (clear, rain, snow): ").lower()
            rush_hour = get_current_hour_category()

            _, prev_no_walk = graph.find_shortest_path_all(start, avoid_line, speeds, allow_bypass=False,
                                                           avoid_edges=avoid_edge)
            print("NORMAL PATH NO WALKING")
            normal_path = graph.reconstruct_path(prev_no_walk, start, destination)
            if not normal_path.steps:
                print("No route is available that only uses the subway.")
            else:
                print(normal_path.print_instruction(graph))
                print(f"Total Time: {round(normal_path.total_time())} min")

            print("======================================================")

            _, prev_with_walk = graph.find_shortest_path_all(start, avoid_line, speeds, allow_bypass=True,
                                                             avoid_edges=avoid_edge)
            print("PATH WITH WALKING")
            smart_path = graph.reconstruct_path(prev_with_walk, start, destination)
            print(smart_path.print_instruction(graph))
            print(f"Total Time: {round(smart_path.total_time())} min")

            print("======================================================")

            only_walk_path = graph.making_walking_path(start, destination, speeds["walking"])
            print("PATH ONLY WALKING")
            print(only_walk_path.print_instruction(graph))
            print(f"Total Time: {round(only_walk_path.total_time())} min")

            print("======================================================")

            if avoid_edge:
                delay_station_id = next(iter(avoid_edge))[0]
                delay_station_name = graph.get_vertex_name(delay_station_id)
            else:
                delay_station_id = start
                delay_station_name = graph.get_vertex_name(start)

            tpe = input("Enter transport type (subway, lrt): ").lower()

            if tpe == "subway":
                rows = load_data("delay_data/subway_data/subway_data_2025.csv", "subway")
                rows += load_data("delay_data/subway_data/subway_data_2024.xlsx", "subway")
            else:
                rows = load_data("delay_data/lrt_data/lrt_data.csv", "lrt")
                rows += load_data("delay_data/lrt_data/generated_lrt_data.csv", "lrt")

            tree = build_tree(rows, ["category", "rush_hour_category", "station"])

            _, prev_no_delay = graph.find_shortest_path_all(start, set(), speeds, allow_bypass=False)
            no_delay_path = graph.reconstruct_path(prev_no_delay, start, destination)
            path_to_delay = graph.reconstruct_path(prev_no_delay, start, delay_station_id)
            time_to_delay_station = path_to_delay.total_time()

            data = {
                "category": category,
                "rush_hour_category": rush_hour,
                "station": delay_station_name
            }
            predicted_delay = predict(tree, data, weather)
            wait_and_ride_time = time_to_delay_station + predicted_delay + (
                        no_delay_path.total_time() - time_to_delay_station)

            print("WAIT FOR DELAY TO CLEAR, THEN TAKE NORMAL ROUTE")
            if not no_delay_path.steps:
                print("No route found. (delay clear)")
            else:
                print(no_delay_path.print_instruction(graph))
                print(f"Wait at {delay_station_name} for delay to clear:  {round(predicted_delay)} min")

                print(f"Total Time:                              {round(wait_and_ride_time)} min")

            print("======================================================")
#     # print("NORMAL PATH")
#     # print(f"Stops: {[i.to_id for i in normal_path.steps]}")
#     # print(f"Lines used: {normal_path.lines_used()}")
#     # print(f"Number of transfers: {normal_path.num_transfers()}")
#     # print(f"Total time: {normal_path.total_time()}")
#     #
#     # print("-------------")
#     # print("WALKING PATH")
#     # print(f"Stops: {[i.to_id for i in walk_path.steps]}")
#     # print(f"Lines used: {walk_path.lines_used()}")
#     # print(f"Number of transfers: {walk_path.num_transfers()}")
#     # print(f"Total time: {walk_path.total_time()}")
#     # print(f"Start walking from: {walk_path.walk_from_id}")
#     # print(f"Walking time: {walk_path.walk_time}")


graph = TTCGraph()
add_all_vertices(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
add_all_edges(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")


if __name__ == "__main__":
<<<<<<< HEAD

    visualization.app.run()

    import python_ta

    python_ta.check_all(config={
        'max-line-length': 120,
        'disable': ['static_type_checker']
    })
=======
    visualization.app.run(port=8021)
>>>>>>> 916aa6b68af81ccf059b2f72c124da82a14508cc
