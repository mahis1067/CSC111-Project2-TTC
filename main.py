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

from graph import TTCGraph, Path
from datetime import datetime
import json
import clean_data
import random #testing
from decision_tree import build_tree, predict
from clean_data import load_data

def main():
    """

    make graph
    make gui
    ask user for the following information
     - start
     - destination
     - delay type
     - delay from
     - delay to
     - line delay
     - weather

    information we collect
     - time

     delay_path = path in which the delay effects, run find_shortest path and reconstruct line from
     delay from to delay to where all other lines are excluded except the line delay, nothing in avoid vertex line

     collect all vertices in that path

     run find shortest path again this time in the avoid_vertex_line dictionary include all the vertices that we collected from delay path
     and line should be 1. weather and rush hosue will impact speeds of vehicles

     The path msut now reconstruct 4 times

    1. No delay at all
    2. Reconstruct path with the delay vertices impacted, no walking
    3. reconstruct path with delay vertices impacted, with walking
    4. Only walking

    run prediction model for time to find time it takes for delay to end around that area
    this delay time will be added to the first path with no delay

    all 4 paths will be visplayed too the user with their times, and intructions will be shown to the user

    """

    graph = TTCGraph()
    add_all_vertices(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
    add_all_edges(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")

    # rush_hour = get_current_hour_category()

    # if rush_hour:
    #     speeds = {"subway": 20, "lrt": 5, "streetcar": 5, "walking": 5}
    # else:
    #     speeds = {"subway": 30, "lrt": 10, "streetcar": 10, "walking": 5}
    #
    # current_station = 1
    # destination_station = 1
    #
    # avoid_vertex = set()
    # avoid_edge = set()

    # _, prev_NoDelay = graph.find_shortest_path_all(start, set(), speeds)
    # _, prev_Delay = graph.find_shortest_path_all(start, avoid_edge, speeds)
    #
    # NoDelay_path = graph.reconstruct_path(prev_NoDelay, start, destination)
    # Delay_path = graph.reconstruct_path(prev_Delay, start, destination)
    # DelayWalk_path = graph.reconstruct_path_walk(prev_Delay, start, destination)
    # JustWalk_path = graph.making_walking_path(current_station, destination, speeds["walking"])
    #
    # # delay_time = get from decision tree
    #
    # # wait_for_delay_time = delay_time + NoDelay_path.total_time()
    # alternate_path_time = Delay_path.total_time()
    # alternate_path_walk__time = DelayWalk_path.total_time()
    # just_walking_time = JustWalk_path.total_time()

    # no_delay_path = graph.plan_route(start, destination, set(), set(), speeds)
    # delay_path = graph.plan_route(start, destination, avoid_vertex, avoid_edge, speeds)
    # just_walk_path = graph.making_walking_path(start, destination, speeds["walking"])
    #
    # print("\n======================================================")
    # print("NO DELAY PATH")
    # no_delay_path.print_instruction(graph, False)
    # print(f"Total Time: {round(no_delay_path.total_time())} min")
    #
    # print("======================================================")
    # print("PATH AVOIDING DELAYS")
    # if delay_path is None:
    #     print("No path found")
    # else:
    #     delay_path.print_instruction(graph, True)
    #     print(f"Total Time: {round(delay_path.total_time())} min")
    #
    # print("======================================================")
    # print("JUST WALKING")
    # just_walk_path.print_instruction(graph, True)
    # print(f"Total Time: {round(just_walk_path.total_time())} min")
    # print("======================================================")


def get_current_hour_category() -> str:
    """Return whether it is in rush hour."""
    current_time = datetime.now().strftime("%H:%M")
    return clean_data.get_rush_hour_category(current_time)


def add_all_vertices(graph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:
    """
    Adds all vertices to a TTCGraph from three json files for subways, lrts and streetcars
    """

    for file in [subway_file, lrt_file, streetcar_file]:
        with open(file, "r") as s:
            data = json.load(s)

            for vertex_group in data.get('vertices', []):
                graph.add_vertex(vertex_group['id'],
                                 vertex_group['name'],
                                 vertex_group['lat'],
                                 vertex_group['lon'],
                                 vertex_group['visual_lat'],
                                 vertex_group['visual_lon'])


def add_all_edges(graph: TTCGraph, subway_file: str, lrt_file: str, streetcar_file: str) -> None:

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

                        graph.add_edge(a, b, transit_type, line)


def generate_path(graph: TTCGraph, start: int, end: int,
                  start_dl: int, end_dl: int, weather: str, line: int, tpe: str) -> tuple:
    """Generate the paths using the user inputs."""
    # TODO: Return a tuple of 3 paths - normal, smart, only walking in order so I can highlight the path in the GUI
    return ()


def testing() -> None:

    graph = TTCGraph()
    add_all_vertices(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
    add_all_edges(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")

    tpe = random.choice(["subway", "lrt"])

    if tpe == "subway":
        rows = load_data("delay_data/subway_data/subway_data_2025.csv", "subway")
        rows += load_data("delay_data/subway_data/subway_data_2024.xlsx", "subway")
    else:
        rows = load_data("delay_data/lrt_data/lrt_data.csv", "lrt")
        rows += load_data("delay_data/lrt_data/generated_lrt_data.csv", "lrt")

    tree = build_tree(rows, ["category", "rush_hour_category", "station"])

    all_ids = sorted(v.vertex_id for v in graph.get_all_vertex_obj())
    all_edge_lines = set()
    for vertex_id in all_ids:
        current_vertex = graph.get_vertex_obj(vertex_id)
        for _, (_, edges) in current_vertex.neighbours.items():
            all_edge_lines.update(edge.line for edge in edges if edge.line is not None)

    start = random.choice(all_ids)
    destination = random.choice([i for i in all_ids if i != start])
    avoid_line = set(random.sample(list(all_edge_lines), k=random.randint(0, min(4, len(all_edge_lines)))))
    avoid_edge: set[tuple[int, int, str | None]] = set()

    for _ in range(random.randint(0, 8)):
        from_id = random.choice(all_ids)
        neighbour_ids = list(graph.get_vertex_obj(from_id).neighbours.keys())
        if not neighbour_ids:
            continue
        to_id = random.choice(neighbour_ids)
        candidate_edges = graph.get_vertex_obj(from_id).neighbours[to_id][1]
        if not candidate_edges:
            continue
        delayed_edge = random.choice(candidate_edges)
        avoid_edge.add((from_id, to_id, delayed_edge.line))

    speeds = {"subway": 30.0 - 10, "lrt": 20.0, "streetcar": 10.0, "walking": 5.0}

    print(f"Start: {graph.get_vertex_name(start)}")
    print(f"Destination: {graph.get_vertex_name(destination)}")
    print(f"Avoid specific edges: {avoid_edge}")
    print(f"Avoid: {avoid_line}")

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

    # wait for the delay to clear path
    _, prev_no_delay = graph.find_shortest_path_all(start, set(), speeds, allow_bypass=False)
    no_delay_path = graph.reconstruct_path(prev_no_delay, start, destination)

    rush_hour = get_current_hour_category()
    category = random.choice(["mechanical", "police", "trespasser", "alarm", "security", "weather", "medical",
                              "operational", "other"])
    weather = random.choice(["clear", "rain", "snow"])

    data = {
        "category": category,
        "rush_hour_category": rush_hour,
        "station": graph.get_vertex_name(start)
    }

    predicted_delay = predict(tree, data, weather)
    wait_clear_time = predicted_delay + no_delay_path.total_time()

    print("WAIT FOR DELAY TO CLEAR AND THEN TAKE NORMAL ROUTE")
    print(f"type={category}, transport={tpe}, weather={weather})")
    if not no_delay_path.steps:
        print("No route found.")

    else:
        print(no_delay_path.print_instruction(graph))
        start_name = graph.get_vertex_name(start)
        print(f"Waiting for {category} delay at {start_name} to clear: {round(predicted_delay)} min")
        print(f"Total Expected Time: {round(wait_clear_time)} min")

    print("======================================================")



# while True:
#     con = input("Next?")
#     testing()
#
#
graph = TTCGraph()
add_all_vertices(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")
add_all_edges(graph, "names/subway_names.json", "names/lrt_names.json", "names/streetcar_names.json")

def testing2() -> None:
    for i in range(71):
        print(f"{graph.get_vertex_name(i)}: {graph.get_neighbours_names(i)}")

    for i in range(110):
        print(f"{i} : {graph.get_neighbours_names(i)}")

    for i in range(5001, 5011):
        print(f"{i} : {graph.get_neighbours_names(i)}")

    speeds = {"subway": 30.0-10, "lrt": 20.0, "streetcar": 10.0, "walking": 5.0}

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
#
# #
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
