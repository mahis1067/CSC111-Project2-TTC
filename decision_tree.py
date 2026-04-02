"""
CSC111 Winter 2026 Project 2: Decision Tree

Instructions (READ THIS FIRST!)
===============================
This Python module contains functions which builds and uses a decision tree to predict delay times.
Do not run this file, nothing will happen

Copyright and Usage Information
===============================

This file is provided solely for the personal and private use of Mahi Shah, Iman Imran, Jasmine Bui
and the TA that marks this project.

This file is Copyright (c) Mahi Shah, Iman Imran, Jasmine Bui
"""
import math

# Based on the format of the rows returned by load_data
FEATURE_INDEXES = {
    "station": 0,
    "category": 2,
    "rush_hour_category": 3
}

WEATHER_MULTIPLIER = {
    "clear": 1.0,
    "rain": 1.2,
    "snow": 1.5,
}


class DecisionNode:
    """
    A node in the DecisionTree

     Instance Attributes:
     - feature: feature that the node splits on (None if it's a leaf)
     - children: dictionary mapping feature values to child DecisionNodes
     - value: the predicted delay time if the leaf is a node, or None otherwise
     - size: number of rows used to build this node

    Representation Invariants:
     - self.feature is None or self.feature in feature_index
     - self.value is None or self.value >= 0
     - self.size >= 0
    """

    feature: str | None
    children: dict
    value: float | None
    size: int

    def __init__(self, feature: str = None, value: float = None) -> None:
        self.feature = feature
        self.children = {}
        self.value = value
        self.size = 0


def average_delay(rows_data: list[list]) -> float:
    """
    Returns the weighted average delay time for the given rows, where each row's delay
    is weighted by its recency weight.
    Preconditions:
     - len(rows_data) > 0
     - all(row[6] > 0 for row in rows_data)

    >>> rows = [["A", "WILSON", "operational", "morning_rush", "subway", 10, 1.0],
    ...         ["A", "WILSON", "operational", "morning_rush", "subway", 20, 1.0]]
    >>> average_delay(rows)
    15.0
    """
    total = 0
    total_weight = 0
    for row in rows_data:
        total += row[5] * row[6]  # delay * weight
        total_weight += row[6]
    return total / total_weight


def sse(rows_data: list[list]) -> float:
    """
    Returns the sum of squared error for the given rows

    Preconditions:
     - len(rows_data) > 0
     - all(row[6] > 0 for row in rows_data)
    """
    avg = average_delay(rows_data)
    total_so_far = 0
    for row in rows_data:
        total_so_far += row[6] * (row[5] - avg) ** 2
    return total_so_far


def best_feature(rows_data: list[list], features: list[str]) -> str:
    """
    Returns the feature from features that results in the lowest total weighted SSE
    when the rows are split by that feature.

     Preconditions:
     - len(rows_data) > 0
     - len(features) > 0
     - all(f in FEATURE_INDEXES for f in features)

    """

    lowest = math.inf
    best = None

    for feature in features:
        i = FEATURE_INDEXES[feature]

        groups = {}
        for row in rows_data:
            key = row[i]
            if key not in groups:
                groups[key] = []
            groups[key].append(row)

        score_so_far = 0.0
        for key in groups:
            score_so_far += sse(groups[key])

        if score_so_far < lowest:
            lowest = score_so_far
            best = feature

    return best


def build_tree(rows_data: list[list], features: list[str],
               min_size: int = 20, max_depth: int = 4, depth: int = 0) -> DecisionNode:
    """
    Recursively builds a DecisionTree from the data in rows, and features
    """

    if len(rows_data) < min_size or depth == max_depth or features == []:
        leaf = DecisionNode(value=round(average_delay(rows_data), 2))
        leaf.size = len(rows_data)
        return leaf

    if depth == 0:
        available_features = [f for f in features if f != "station"]

    else:
        available_features = features

    feature = best_feature(rows_data, available_features)
    i = FEATURE_INDEXES[feature]

    # build the groups based on best feature
    groups = {}
    for row in rows_data:
        key = row[i]
        if key not in groups:
            groups[key] = []
        groups[key].append(row)

    # only split by station if every group has enough data (as according to min_size)
    if feature == "station" and any(len(g) < min_size for g in groups.values()):
        other_features = [f for f in features if f != "station"]
        return build_tree(rows_data, other_features, min_size, max_depth, depth)

    # create node
    node = DecisionNode(feature=feature)
    node.size = len(rows_data)
    other_features = [f for f in features if f != feature]

    for key in groups:
        node.children[key] = build_tree(
            groups[key], other_features, min_size, max_depth, depth + 1
        )

    return node


def predict(node: DecisionNode, data: dict, weather: str) -> float:
    """
    Predicts the expected delay time in minutes by traversing the decision tree using
    the given input data. If the input value is not found in the current node's children,
    falls back to a weighted average of all children's predictions.

    Preconditions:
     - node is not None
     - all(key in data for key in FEATURE_INDEXES if key != 'station')
     - weather in WEATHER_MULTIPLIER

    >>> leaf = DecisionNode(value=10.0)
    >>> leaf.size = 5
    >>> predict(leaf, {}, "clear")
    10.0
    """
    if node.value is not None:
        return node.value * WEATHER_MULTIPLIER[weather]

    feature = node.feature
    value = data[feature]

    if value in node.children:
        return predict(node.children[value], data, weather)

    total = sum(c.size for c in node.children.values())
    weighted_sum = 0
    for child in node.children.values():
        weighted_sum += (child.size / total) * predict(child, data, weather)

    return weighted_sum * WEATHER_MULTIPLIER[weather]


if __name__ == "__main__":
    import doctest
    doctest.testmod()

    # import python_ta
    #
    # python_ta.check_all(config={
    #     'extra-imports': [],  # the names (strs) of imported modules
    #     'allowed-io': [],  # the names (strs) of functions that call print/open/input
    #     'max-line-length': 120
    # })
