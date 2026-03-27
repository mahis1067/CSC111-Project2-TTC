"""
CSC111 Winter 2026 Project 2: Visualizaiton

Instructions (READ THIS FIRST!)
===============================
This Python module contains functions that will make the GUI for the program
Do not run, nothing will happen

Copyright and Usage Information
===============================

This file is provided solely for the personal and private use of Mahi Shah, Iman Imran, Jasmine Bui
and the TA that marks this project.

This file is Copyright (c) Mahi Shah, Iman Imran, and Jasmine Bui
"""
"""
CSC111 Winter 2026 Project 2: Visualizaiton

Instructions (READ THIS FIRST!)
===============================
This Python module contains functions that will make the GUI for the program
Do not run, nothing will happen

Copyright and Usage Information
===============================

This file is provided solely for the personal and private use of Mahi Shah, Iman Imran, Jasmine Bui
and the TA that marks this project.

This file is Copyright (c) Jasmine Bui
"""

import dash
import main
import plotly.graph_objects as go
import dash_bootstrap_components as dbc
from dash import Dash, html, dcc
from graph import TTCGraph, Path

app = Dash(__name__)


def get_all_edges(vertices: set) -> tuple:
    """Get all the edges in graph."""

    edge_sub = {"lats": [], "lons": []}
    edge_lrt = {"lats": [], "lons": []}
    edge_st = {"lats": [], "lons": []}
    for v in vertices:
        for n in v.neighbours.values():
            for x in n[1]:
                if x.edge_type == 'subway':
                    # Start coord
                    edge_sub["lats"].append(v.lat)
                    edge_sub["lons"].append(v.lon)

                    # End coord
                    edge_sub["lats"].append(n[0].lat)
                    edge_sub["lons"].append(n[0].lon)

                    # Break
                    edge_sub["lats"].append(None)
                    edge_sub["lons"].append(None)

                elif x.edge_type == 'lrt':
                    # Start coord
                    edge_lrt["lats"].append(v.lat)
                    edge_lrt["lons"].append(v.lon)

                    # End coord
                    edge_lrt["lats"].append(n[0].lat)
                    edge_lrt["lons"].append(n[0].lon)

                    # Break
                    edge_lrt["lats"].append(None)
                    edge_lrt["lons"].append(None)

                elif x.edge_type == 'streetcar':
                    # Start coord
                    edge_st["lats"].append(v.lat)
                    edge_st["lons"].append(v.lon)

                    # End coord
                    edge_st["lats"].append(n[0].lat)
                    edge_st["lons"].append(n[0].lon)

                    # Break
                    edge_st["lats"].append(None)
                    edge_st["lons"].append(None)

    return edge_sub, edge_lrt, edge_st


# def get_path(vertices: dict, path: Path) -> tuple:
#     """Get the edges used in a path and the starting and ending station."""
#
#     start_end = []
#     edge = {"lats": [], "lons": []}
#     for i in range(len(path.steps)):
#         s = vertices[path.steps[i].from_id]
#         e = vertices[path.steps[i].to_id]
#
#         if i == 0:
#             start_end.append(s)
#         elif i == len(path.steps) - 1:
#             start_end.append(e)
#
#         # Start coord
#         edge["lats"].append(s.lat)
#         edge["lons"].append(s.lon)
#
#         # End coord
#         edge["lats"].append(e.lat)
#         edge["lons"].append(e.lon)
#
#         # Break
#         edge["lats"].append(None)
#         edge["lons"].append(None)
#
#     return start_end, edge


def visualize_graph(graph: TTCGraph) -> go.Figure:
    """Use plotly to visualize the TTC network, proportitionally to a station's longtitude and
    lattitude."""

    vertices = graph.get_all_vertex_obj()
    edge_sub, edge_lrt, edge_st = get_all_edges(vertices)

    # Draw all the edges
    fig = go.Figure(go.Scatter(
        x=edge_sub["lons"],
        y=edge_sub["lats"],
        mode='lines',
        line=dict(width=8, color='blue'),
        hoverinfo='none',
        name="Subway Lines"
    ))
    fig.add_trace(go.Scatter(
        x=edge_lrt["lons"],
        y=edge_lrt["lats"],
        mode='lines',
        line=dict(width=8, color='green'),
        hoverinfo='none',
        name="LRT Lines"
    ))
    fig.add_trace(go.Scatter(
        x=edge_st["lons"],
        y=edge_st["lats"],
        mode='lines',
        line=dict(width=2, color='gray'),
        hoverinfo='none',
        name="Streetcar Lines"
    ))

    # Draw all the stations
    fig.add_trace(go.Scatter(
        x=[v.lon for v in vertices],
        y=[v.lat for v in vertices],
        mode='markers',
        marker=dict(size=12, color='white', line=dict(width=2, color='black')),
        text=[v.name for v in vertices],
        customdata=[v.vertex_id for v in vertices],
        hoverinfo="text",
        name='Stations'
    ))

    fig.update_layout(
        yaxis=dict(
            scaleanchor="x",
            scaleratio=0.65,
        ),
        plot_bgcolor='white',
        clickmode='event+select',
        showlegend=False
    )

    fig.update_xaxes(showgrid=False, zeroline=False, visible=False)
    fig.update_yaxes(showgrid=False, zeroline=False, visible=False)

    return fig


def highlight_path(graph: TTCGraph, fig1: go.Figure, path: Path) -> go.Figure:
    """Update the figure to highlight path."""

    fig = go.Figure(fig1)
    fig.update_traces(hoverinfo='skip')
    vertices = graph.get_all_vertex_obj()
    stations, edge = path.get_all_vertex_in_path(), path.get_edge_latlon()

    fig.add_trace(go.Scatter(
        x=edge["lons"],
        y=edge["lats"],
        mode='markers+lines',
        marker=dict(size=15, color='red'),
        line=dict(width=9, color='red'),
        text=f"Estimated time: {round(path.total_time(), 2)}",
        hoverinfo='text',
        name="Path"
    ))

    fig.add_trace(go.Scatter(
        x=[v.lon for v in stations],
        y=[v.lat for v in stations],
        mode='markers',
        marker=dict(size=15, color='white', line=dict(width=4, color='red')),
        text=[v.name for v in stations],
        hoverinfo="text",
        name='Stations'
    ))

    return fig


figure1 = visualize_graph(main.graph)
station = main.graph.get_all_vertex_obj()

app.layout = html.Div([
    dcc.Store(id="click-data", data=[]),
    html.Button("Reset", id="reset-btn"),
    html.H1(children="TTC Delay Predictor", style={'text-align': 'center'}),
    html.Div(className='row', children=[
        html.Div(children=[
            html.Label(['From: '], style={'font-weight': 'bold'}),
            dcc.Dropdown(options=[{'label': s.name, 'value': s.vertex_id} for s in station],
                         id='start')], style=dict(width='50%')),
        html.Div(children=[
            html.Label(['To: '], style={'font-weight': 'bold'}),
            dcc.Dropdown(options=[{'label': s.name, 'value': s.vertex_id} for s in station],
                         id='end')], style=dict(width='50%'))], style=dict(display='flex')),
    html.Div(children=[
        html.Label(["Stations with delay:"])]),
    html.Div(id="delay-stn", style={'border': '1px solid black', 'padding': '10px', 'margin-top': '10px'}, children=[
        "Click on the stations to select"
    ]),
    html.Div(className='row', children=[
        html.Div(children=[
            html.Label(['Weather:']),
            dcc.Dropdown(options=["clear", "rain", "snow"], id="weather")], style=dict(width='33.33%')),
        html.Div(children=[
            html.Label(['Delay Line:']),
            dcc.Dropdown(options=["Line 1", "Line 2", "Line 3", "Line 4", "Line 5"], id="line")],
            style=dict(width='33.33%')),
        html.Div(children=[
            html.Label(['Delay Type:']),
            dcc.Dropdown(options=["mechanical", "alarm", "security", "weather", "medical", "operational", "other"],
                         id="type")], style=dict(width='33.33%'))], style=dict(display='flex')),
    html.Div(id="display-area", children=[
        dcc.Graph(id="graph", style={'height': '90vh'}, figure=figure1)]),
    html.Button("Submit", id="submit-btn"),
    html.Div(className="row", children=[
        html.Div(children=[
            html.Label(['Path Type:']),
            dcc.RadioItems(options=["Normal", "With Walking", "Only Walking"], value="Normal", id='path-type')],
            style=dict(width='30%')),
        html.Div(children=[
            html.Label(['Estimated Time:']),
            html.Div(id="est-time")], style=dict(width='70%'))],
        id="hidden", style={'display': 'none'}),
])


# @app.callback(
#     dash.Input('start', 'value'),
#     dash.Input('end', 'value'),
#     dash.Input('weather', 'value'),
#     dash.Input('line', 'value'),
#     dash.Input('type', 'value'),
#     prevent_initial_call=True
# )
# def update_app():
#     """Update app"""
#     return [], None


@app.callback(
    dash.Output('click-data', 'data'),
    dash.Output('display-area', 'children'),
    dash.Output('start', 'value'),
    dash.Output('end', 'value'),
    dash.Output('delay-stn', 'children'),
    dash.Output('weather', 'value'),
    dash.Output('line', 'value'),
    dash.Output('type', 'value'),
    dash.Input('reset-btn', 'n_clicks'),
    dash.Input('graph', 'clickData'),
    prevent_initial_call=True
)
def ui_update(n_clicks):
    """Update the UI"""
    return ([dcc.Graph(id="graph", style={'height': '90vh'}, figure=figure1)], None, None,
            ["Click on the stations to select"], None, None, None)
