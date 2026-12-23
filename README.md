# TTC Delay Predictor

A Python web app that estimates how long a TTC delay will add to your trip and compares it with alternate routes on an interactive map.

Built for CSC111 (Winter 2026) at the University of Toronto by Mahi Shah, Iman Imran and Jasmine Bui.

![TTC Delay Predictor showing a route on the network map](Example%20Screenshots/1.png)

## Features

Enter your start, destination, the delayed section, the line, the delay type and the weather. The app then shows:

| Route option | What it does |
|---|---|
| Wait for delay to end | Fastest normal route, plus the predicted delay if it affects your trip |
| Alternate route: no walking | Fastest transit route that avoids the delayed section |
| Alternate route: with walking | Also allows walking between stations (hidden if identical to the transit-only route) |
| Alternate route: only walking | Walks the whole trip |

Each option includes an estimated time, step-by-step instructions and a highlighted path on the map.

## Getting started

Requires Python 3.10 or newer.

```bash
git clone https://github.com/mahis1067/CSC111-Project2-TTC.git
cd CSC111-Project2-TTC
pip install -r requirements.txt
python main.py
```

Then open http://127.0.0.1:8072, fill in every field and click **Submit**. Run the command from the project root, since data files are loaded by relative path.

## How it works

**Route finding.** The network is a weighted graph: stations and stops are vertices, and connections are edges. Dijkstra's algorithm finds the fastest path, using distance and an average speed for each mode.

| Mode | Off-peak (km/h) | Rush hour (km/h) |
|---|---|---|
| Subway | 20 | 15 |
| LRT | 15 | 10 |
| Streetcar | 10 | 8 |
| Walking | 5 | 5 |

Rush hour is 6:00–9:00 and 16:00–19:00, based on your computer's clock.

**Delay prediction.** A regression decision tree splits past delays by delay category, time of day and station, choosing the split with the lowest weighted squared error. Recent incidents carry more weight. The result is scaled for weather: clear ×1.0, rain ×1.2, snow ×1.5.

## Project structure

| Path | Contents |
|---|---|
| `main.py` | Entry point and route generation |
| `graph.py` | Transit graph, paths and Dijkstra's algorithm |
| `decision_tree.py` | Delay prediction model |
| `clean_data.py` | Loading and categorizing delay records |
| `visualization.py` | Dash interface and Plotly map |
| `delay_data/` | Subway and LRT delay records and delay codes |
| `names/` | Station, stop and connection data (JSON) |
| `walking_times/` | Walking times between stations |
| `Example Screenshots/` | Sample app output |

## Limitations

- Delay prediction covers subway Lines 1, 2 and 4 and LRT Lines 5 and 6, not streetcars.
- The LRT data includes generated records (`generated_lrt_data.csv`), so Line 5 and 6 predictions are illustrative.
- Travel times are estimates from average speeds, not live TTC data.
- Weather multipliers are fixed assumptions rather than learned from the data.
