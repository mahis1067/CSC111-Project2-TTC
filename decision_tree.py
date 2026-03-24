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

from clean_data import load_data, split_data
from dataclasses import dataclass

# Based on the format of the rows returned by load_data
feature_indexes = {
    "station": 0,
    "category": 2,
    "rush_hour_category": 3
}

# TODO: should we change these? too hard to base on acc data
weather_multiplier = {
    "clear": 1.0,
    "rain": 1.2,
    "snow": 1.5,
}


@dataclass
class DecisionNode:
    """
    A node in the DecisionTree

     Instance Attributes:
     - feature: feature thatg the node splits on (None if it's a leaf)
     - children: dictionary mapping feature values to child DecisionNodes
     - value: the predicted delay time if the leaf is a node, or None otherwise
     - size: number of rows used to build this node

    Representation Invariants:
     - self.feature is None or self.feature in feature_index
     - self.value is None or self.value >= 0
     - self.size >= 0
    """

    def __init__(self, feature: str = None, value: float = None) -> None:
        self.feature = feature
        self.children = {}
        self.value = value
        self.size = 0


def average_delay(rows: list[list]) -> float:
    """
    Returns the average delay time for the given rows
    """
    total_so_far = 0
    for row in rows:
        # Add the delay time (rows[5] is the delay time)
        total_so_far += rows[5]

    return total_so_far / len(rows)


def sse(rows: list[list]) -> float:
    """
    Returns the sum of squared error for the given rows
    """
    avg = average_delay(rows)
    total_so_far = 0

    for row in rows:
        total_so_far += (row[5] - avg) ** 2

    return total_so_far


def best_feature(rows: list[list], features: list[str]) -> str:
    """
    Return the feature that results in the lowest total SSE when splitting the data (delays
    as similar as possible)
    """

    lowest = math.inf
    best = None

    for feature in features:
        i = feature_indexes[feature]

        groups = {}
        for row in rows:
            key = row[i]
            if key not in groups:
                groups[key] = []
            groups[key].append(row)

        score_so_far = 0
        for key in groups:
            score_so_far += sse(groups[key])

        if score_so_far < lowest:
            lowest = score_so_far
            best = feature

    return best

def build_tree(rows: list[list], features: list[str],
               min_size: int = 20, max_depth: int = 4, depth: int = 0) -> DecisionNode:

    """
    Recursively builds a DecisionTree from the data in rows, and features
    """

    if len(rows) < min_size or depth == max_depth or features == []:
        leaf = DecisionNode(value=round(average_delay(rows), 2))
        leaf.size = len(rows)
        return leaf

    feature = best_feature(rows, features)
    i = feature_indexes[feature]

    # build the groups based on best feature
    groups = {}
    for row in rows:
        key = row[i]
        if key not in groups:
            groups[key] = []
        groups[key].append(row)

    # only split by station if every group has enough data (as according to min_size)
     if feature == "station":
        if any(len(g) < min_size for g in groups.values()):
            other_features = [f for f in features if f != "station"]
            return build_tree(rows, other_features, min_size, max_depth, depth)

    # create node
    node = DecisionNode(feature=feature)
    node.size = len(rows)
    other_features = [f for f in features if f != feature]

    for key in groups:
        node.children[key] = build_tree(
            groups[key], other_features, min_size, max_depth, depth + 1
        )

    return node

