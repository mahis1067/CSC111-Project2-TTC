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
    scale_lat = 15
    scale_lon = -15
    for v in vertices:
        for n in v.neighbours.values():
            for x in n[1]:
                if x.edge_type == 'subway':
                    # Start coord
                    edge_sub["lats"].append(v.visual_lat*scale_lat)
                    edge_sub["lons"].append(v.visual_lon*scale_lon)

                    # End coord
                    edge_sub["lats"].append(n[0].visual_lat*scale_lat)
                    edge_sub["lons"].append(n[0].visual_lon*scale_lon)

                    # Break
                    edge_sub["lats"].append(None)
                    edge_sub["lons"].append(None)

                elif x.edge_type == 'lrt':
                    # Start coord
                    edge_lrt["lats"].append(v.visual_lat*scale_lat)
                    edge_lrt["lons"].append(v.visual_lon*scale_lon)

                    # End coord
                    edge_lrt["lats"].append(n[0].visual_lat*scale_lat)
                    edge_lrt["lons"].append(n[0].visual_lon*scale_lon)

                    # Break
                    edge_lrt["lats"].append(None)
                    edge_lrt["lons"].append(None)

                elif x.edge_type == 'streetcar':
                    # Start coord
                    edge_st["lats"].append(v.visual_lat*scale_lat)
                    edge_st["lons"].append(v.visual_lon*scale_lon)

                    # End coord
                    edge_st["lats"].append(n[0].visual_lat*scale_lat)
                    edge_st["lons"].append(n[0].visual_lon*scale_lon)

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
        x=edge_sub["lats"],
        y=edge_sub["lons"],
        mode='lines',
        line=dict(width=8, color='blue'),
        hoverinfo='none',
        name="Subway Lines"
    ))
    fig.add_trace(go.Scatter(
        x=edge_lrt["lats"],
        y=edge_lrt["lons"],
        mode='lines',
        line=dict(width=8, color='green'),
        hoverinfo='none',
        name="LRT Lines"
    ))
    fig.add_trace(go.Scatter(
        x=edge_st["lats"],
        y=edge_st["lons"],
        mode='lines',
        line=dict(width=2, color='gray'),
        hoverinfo='none',
        name="Streetcar Lines"
    ))

    # Draw all the stations
    fig.add_trace(go.Scatter(
        x=[v.visual_lat*15 for v in vertices],
        y=[v.visual_lon*-15 for v in vertices],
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
        showlegend=False
    )

    fig.update_xaxes(showgrid=False, zeroline=False, visible=False)
    fig.update_yaxes(showgrid=False, zeroline=False, visible=False)

    return fig


def highlight_path(fig1: go.Figure, path: Path, graph: TTCGraph) -> go.Figure:
    """Update the figure to highlight path."""

    fig = go.Figure(fig1)
    # fig.update_traces(hoverinfo='skip')
    if not path.steps:
        return fig

    stations = [graph.get_vertex_obj(path.steps[0].from_id), graph.get_vertex_obj(path.steps[-1].to_id)]
    edge = {"lats": [], "lons": []}
    walk = {"lats": [], "lons": []}
    for step in path.steps:
        start_station = graph.get_vertex_obj(step.from_id)
        end_station = graph.get_vertex_obj(step.to_id)
        if step.edge_type == "walking":
            walk["lats"].extend([start_station.visual_lat * 15, end_station.visual_lat * 15, None])
            walk["lons"].extend([start_station.visual_lon * -15, end_station.visual_lon * -15, None])
        else:
            edge["lats"].extend([start_station.visual_lat * 15, end_station.visual_lat * 15, None])
            edge["lons"].extend([start_station.visual_lon * -15, end_station.visual_lon * -15, None])

    fig.add_trace(go.Scatter(
        x=edge["lats"],
        y=edge["lons"],
        mode='markers+lines',
        marker=dict(size=15, color='red'),
        line=dict(width=9, color='red'),
        # text=f"Estimated time: {round(path.total_time())} min",
        hoverinfo='skip',
        name="Path"
    ))

    fig.add_trace(go.Scatter(
        x=walk["lats"],
        y=walk["lons"],
        mode='markers+lines',
        marker=dict(size=15, color='purple'),
        line=dict(width=9, color='purple'),
        # text=f"Estimated time: {round(path.total_time())} min",
        hoverinfo='skip',
        name="Path"
    ))

    fig.add_trace(go.Scatter(
        x=[v.visual_lat*15 for v in stations],
        y=[v.visual_lon*-15 for v in stations],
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
    dcc.Store("figure-data", data={}),
    dcc.Store("input-data", data={}),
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
    html.Div(children=["Input 2 different stations:"]),
    html.Div(className='row', children=[
        html.Div(children=[
            html.Label(['Delay from: '], style={'font-weight': 'bold'}),
            dcc.Dropdown(options=[{'label': s.name, 'value': s.vertex_id} for s in station],
                         id='start-dl')], style=dict(width='50%')),
        html.Div(children=[
            html.Label(['To: '], style={'font-weight': 'bold'}),
            dcc.Dropdown(options=[{'label': s.name, 'value': s.vertex_id} for s in station],
                         id='end-dl')], style=dict(width='50%'))], style=dict(display='flex')),
    html.Div(className='row', children=[
        html.Div(children=[
            html.Label(['Weather:']),
            dcc.Dropdown(options=["clear", "rain", "snow"], id="weather")], style=dict(width='33.33%')),
        html.Div(children=[
            html.Label(['Delay Line:']),
            dcc.Dropdown(options={1: "Line 1", 2: "Line 2", 4: "Line 4", 5: "Line 5", 6: "Line 6"}, id="line")],
            style=dict(width='33.33%')),
        html.Div(children=[
            html.Label(['Delay Type:']),
            dcc.Dropdown(options=["mechanical", "alarm", "security", "weather", "medical", "operational", "other"],
                         id="type")], style=dict(width='33.33%'))], style=dict(display='flex')),
    html.Button("Submit", id="submit-btn"),
    html.Div(className="row", children=[
        html.Div(children=[
            html.Label(['Path Type:']),
            dcc.RadioItems(options=["Wait For Delay to End",
                                    "Alternate Route: No Walking",
                                    "Alternate Route: With Walking",
                                    "Alternate Route: Only Walking"],
                           value="Wait For Delay to End", id='path-type', inline=True)], style=dict(width='30%')),
        html.Div(children=[
            html.Label(['Estimated Time:']),
            html.Div(id="est-time")], style=dict(width='30%')),
        html.Div(children=[
            html.Label(['Path Instructions:']),
            html.Pre(id="path-instructions", style={'whiteSpace': 'pre-wrap', 'margin': '0'})], style=dict(width='40%'))],
        id="hidden", style={'display': 'none'}),
    html.Div(id="display-area", children=[
        dcc.Graph(id="graph", style={'height': '90vh'}, figure=figure1)])
])


@app.callback(
    dash.Output('input-data', 'data'),
    dash.Input('start', 'value'),
    dash.Input('end', 'value'),
    dash.Input('start-dl', 'value'),
    dash.Input('end-dl', 'value'),
    dash.Input('weather', 'value'),
    dash.Input('line', 'value'),
    dash.Input('type', 'value'),
    dash.Input('reset-btn', 'n_clicks'),
    prevent_initial_call=True
)
def storing_data(start, end, start_dl, end_dl, weather, line, tpe, reset):
    """Update app"""
    if dash.ctx.triggered_id == "reset-btn":
        return {}
    data = {'start': start, 'end': end, 'start-dl': start_dl, 'end-dl': end_dl, 'weather': weather, 'line': line,
            'type': tpe}
    return data


@app.callback(
    dash.Output('figure-data', 'data'),
    dash.Output('display-area', 'children'),
    dash.Output('hidden', 'style'),
    dash.Output('path-type', 'value'),
    dash.Output('start', 'value'),
    dash.Output('end', 'value'),
    dash.Output('start-dl', 'value'),
    dash.Output('end-dl', 'value'),
    dash.Output('weather', 'value'),
    dash.Output('line', 'value'),
    dash.Output('type', 'value'),
    dash.Input('reset-btn', 'n_clicks'),
    dash.Input('submit-btn', 'n_clicks'),
    dash.State('input-data', 'data'),
    prevent_initial_call=True
)
def ui_update(reset_clicks, submit_clicks, stored_data):
    """Update the UI"""
    triggered = dash.ctx.triggered_id
    if triggered == "reset-btn":
        return ({},
                [dcc.Graph(id="graph", style={'height': '90vh'}, figure=figure1)],
                {'display': 'none'}, "Wait For Delay to End",
                None, None, None, None, None, None, None)
    elif triggered == "submit-btn":
        if stored_data['start-dl'] == stored_data['end-dl']:
            stored_data['end-dl'] = None
            return ({}, [dcc.Graph(id="graph", style={'height': '90vh'}, figure=figure1)],
                    {'display': 'none'}, "Wait For Delay to End",
                    dash.no_update, dash.no_update, dash.no_update, None, dash.no_update,
                    dash.no_update, dash.no_update)
        start = stored_data['start']
        end = stored_data['end']
        start_dl = stored_data['start-dl']
        end_dl = stored_data['end-dl']
        line = stored_data['line']
        weather = stored_data['weather']
        tpe = stored_data['type']

        temp = main.generate_path(main.graph, start, end, start_dl, end_dl, line)
        no_delay = temp[0]
        reroute_transit = temp[1]
        reroute_withwalk = temp[2]
        reroute_onlywalk = temp[3]
        no_delay_fig = highlight_path(figure1, no_delay, main.graph)
        reroute_transit_fig = highlight_path(figure1, reroute_transit, main.graph)
        reroute_withwalk_fig = highlight_path(figure1, reroute_withwalk, main.graph)
        reroute_onlywalk_fig = highlight_path(figure1, reroute_onlywalk, main.graph)

        path_payload = {
            'Wait For Delay to End': {
                "figure": no_delay_fig.to_plotly_json(),
                "eta": f"{round(no_delay.total_time())} min" if no_delay.steps else "No path found",
                "instructions": no_delay.print_instruction(main.graph)
            },
            'Alternate Route: No Walking': {
                "figure": reroute_transit_fig.to_plotly_json(),
                "eta": f"{round(reroute_transit.total_time())} min" if reroute_transit.steps else "No path found",
                "instructions": reroute_transit.print_instruction(main.graph)
            },
            'Alternate Route: With Walking': {
                "figure": reroute_withwalk_fig.to_plotly_json(),
                "eta": f"{round(reroute_withwalk.total_time())} min" if reroute_withwalk.steps else "No path found",
                "instructions": reroute_withwalk.print_instruction(main.graph)
            },
            'Alternate Route: Only Walking': {
                "figure": reroute_onlywalk_fig.to_plotly_json(),
                "eta": f"{round(reroute_onlywalk.total_time())} min" if reroute_onlywalk.steps else "No path found",
                "instructions": reroute_onlywalk.print_instruction(main.graph)
            }
        }

        return (path_payload,
                [dcc.Graph(id="graph", style={'height': '90vh'},
                           figure=path_payload['Wait For Delay to End']["figure"])], {'display': 'flex'},
                dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update,
                dash.no_update, dash.no_update)
    else:
        raise dash.exceptions.PreventUpdate


@app.callback(
    dash.Output('graph', 'figure'),
    dash.Output('est-time', 'children'),
    dash.Output('path-instructions', 'children'),
    dash.Input('path-type', 'value'),
    dash.Input('figure-data', 'data'),
    prevent_initial_call=True
)
def toggle_path(path_type, figure_data):
    """Update the map when the path selection changes."""
    if not figure_data or path_type not in figure_data:
        raise dash.exceptions.PreventUpdate

    return (figure_data[path_type]["figure"],
            figure_data[path_type]["eta"],
            figure_data[path_type]["instructions"])
