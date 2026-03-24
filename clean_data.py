"""
CSC111 Winter 2026 Project 2: Data Cleaning

Instructions (READ THIS FIRST!)
===============================
This Python module contains functions which loads the delay data and cleans it
Do not run this file, nothing will happen

Copyright and Usage Information
===============================

This file is provided solely for the personal and private use of Mahi Shah, Iman Imran, Jasmine Bui
and the TA that marks this project.

This file is Copyright (c) Mahi Shah, Iman Imran, and Jasmine Bui
"""

import csv
import openpyxl
# import random
from datetime import datetime


def load_data(file_name: str, transportation: str) -> list[list]:
    """
    Calls a helper function to load data, based on the file type, where transpotation
    is the type of public transport the user is on (subway or lrt)
    """
    if file_name[-4:] == ".csv":
        return load_csv(file_name, transportation)
    else:
        return load_xlsx(file_name, transportation)


def load_csv(file_name: str, transportation: str) -> list[list]:
    """
    Loads a delay CSV file, and returns a list of the rows, where each row is a list, with the following format:
    [station: str, code: str, category: str, is_rush_hour: bool, delay: int]
    """
    rows = []
    station_id, code_id, time_id, date_id, delay_id = 0, 0, 0, 0, 0
    with open(file_name) as file:
        reader = csv.reader(file)
        header = next(reader)

        # To accomodate files that are structured diffrently
        for i in range(len(header)):
            if header[i] == "Station":
                station_id = i
            elif header[i] == "Code":
                code_id = i
            elif header[i] == "Time":
                time_id = i
            elif header[i] == "Min Delay":
                delay_id = i
            elif header[i] == "Date":
                date_id = i

        for row in reader:
            rows.append([
                row[station_id],
                row[code_id],
                get_category(row[code_id]),
                get_rush_hour_category(row[time_id]),
                transportation,
                int(row[delay_id]),
                get_weight(row[date_id])
            ])

    return rows


def load_xlsx(file_name: str, transportation: str) -> list[list]:
    """
    Loads a delay XLSX file, and returns a list of rows, where each row is in the following format:
    [station: str, code: str, category: str, is_rush_hour: bool, delay: int]
    """
    data = []
    rows = []
    station_id, code_id, time_id, delay_id, date_id = 0, 0, 0, 0, 0
    workbook = openpyxl.load_workbook(file_name)
    sheet = workbook.active

    for row in sheet:
        data.append([cell.value for cell in row])

    header = data[0]
    for i in range(len(header)):
        if header[i] == "Station":
            station_id = i
        elif header[i] == "Code":
            code_id = i
        elif header[i] == "Time":
            time_id = i
        elif header[i] == "Min Delay":
            delay_id = i
        elif header[i] == "Date":
            date_id = i

    for row in data[1:]:
        rows.append([
            row[station_id],
            row[code_id],
            get_category(row[code_id]),
            get_rush_hour_category(str(row[time_id])),
            transportation,
            int(float(str(row[delay_id]))),
            get_weight(row[date_id])

        ])

    return rows


def get_rush_hour_category(time: str) -> str:
    """
    Returns what rush hour category the time is in.
    Rush hours are defined by the TTC as 6:00 - 9:00 AM and 3:00 - 7:00 PM, and other times
    are considered as off-peak.
    """
    hour = int(time.split(":")[0])
    if 6 <= hour < 9:
        return "morning_rush"
    elif 9 <= hour < 16:
        return "afternoon"
    elif 16 <= hour < 19:
        return "evening_rush"
    else:
        return "night"


def get_weight(date_str) -> float:
    """
    Returns a weight based on how recent the date is.
    More recent dates get higher weight.
    """
    if isinstance(date_str, str):
        date = datetime.strptime(date_str, "%Y-%m-%d")
    else:
        date = date_str  # already a datetime object
    years_ago = (datetime.today() - date).days / 365
    return 1 / (1 + years_ago)


def get_category(code: str) -> str:
    """
    Returns the category of the given code, based on commonly used prefixes
    """
    prefix = code[:2]

    # Mechanical Issues
    if prefix in ("ET", "EU", "EX", "PT", "PU", "PX"):
        return "mechanical"

    # Police at station
    elif code in ("MTPOL", "SUPOL", "SXPOL"):
        return "police"

    # Trespasser on tracks
    elif code in ("SUUT", "SXUEG"):
        return "trespasser"

    # Emergency Alarm Activated
    elif code in ("STEAS", "SUEAS", "SXEAS"):
        return "alarm"

    # Secuity Incident
    elif prefix in ("ST", "SU", "SX"):
        return "security"

    # Weather Issues
    elif code in ("MTWEA", "MUWEA", "MXWEA"):
        return "weather"

    # Medical Emergencies
    elif code in ("MUPR1", "MXPR1", "MTUI", "MTUIR", "MTUIS", "MUI", "MUIR", "MUIS", "MXI", "MXIR", "MXIRS"):
        return "medical"

    # Operational problem
    elif prefix in ("MT", "MU", "MX", "TT", "TU", "TX"):
        return "operational"

    else:
        return "other"


def calculate_average(rows: list[list]) -> dict[tuple, float]:
    """
    Calculates the average delay time for each delay category, depending on whether it is rush hour
    Returns a dictionary which maps a tuple containing the delay category and whether it's rush hour to the average
    delay time, rounded to 2 decimal points
    """
    totals = {}
    counts = {}

    for row in rows:
        key = (row[2], row[3])  # (category, is_rush_hour)
        if key not in totals:
            totals[key] = 0
            counts[key] = 0
        totals[key] += row[4]  # min_delay
        counts[key] += 1

    return {key: round(totals[key] / counts[key], 2) for key in totals}


# def split_data(rows: list[list], train_ratio: float = 0.8) -> tuple[list, list]:
#     """
#     Shuffles the rows and splits them to create a training and test dataset.
#     By default, the ratio of training to test rows are 80% to 20%
#     """
#
#     data_copy = rows.copy()
#     random.shuffle(data_copy)
#     split_index = int(len(data_copy) * train_ratio)
#     training = data_copy[:split_index]
#     testing = data_copy[split_index:]
#     return training, testing


