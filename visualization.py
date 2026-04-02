"""""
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
from typing import Any
import plotly.graph_objects as go
from dash import Dash, html, dcc
import dash
import main
from graph import TTCGraph, Path

APP = Dash(__name__)

SUBWAY_LINE_COLOURS = {
    "1": "rgb(248, 195, 0)",    # Yellow
    "2": "rgb(0, 146, 63)",     # Green
    "4": "rgb(162, 26, 104)",   # Purple-pink
    "5": "rgb(231, 120, 23)",   # Orange
    "6": "rgb(150, 149, 148)",  # Grey
}


def get_all_edges(vertices: set) -> tuple:
    """Get all the edges in graph."""

    edge_sub = {"1": {"lats": [], "lons": []},
                "2": {"lats": [], "lons": []},
                "4": {"lats": [], "lons": []},
                "5": {"lats": [], "lons": []},
                "6": {"lats": [], "lons": []}}
    edge_lrt = {"lats": [], "lons": []}
    edge_st = {"lats": [], "lons": []}
    scale_lat = 15
    scale_lon = -15
    for v in vertices:
        for n in v.neighbours.values():
            for x in n[1]:
                if x.edge_type == 'subway' and x.line in edge_sub:
                    # Start coord
                    edge_sub[x.line]["lats"].append(v.visual_lat * scale_lat)
                    edge_sub[x.line]["lons"].append(v.visual_lon * scale_lon)

                    # End coord
                    edge_sub[x.line]["lats"].append(n[0].visual_lat * scale_lat)
                    edge_sub[x.line]["lons"].append(n[0].visual_lon * scale_lon)

                    # Break
                    edge_sub[x.line]["lats"].append(None)
                    edge_sub[x.line]["lons"].append(None)

                elif x.edge_type == 'lrt':
                    # Lines 5 and 6 are LRT but have their own official colours
                    if x.line in edge_sub:
                        edge_sub[x.line]["lats"].append(v.visual_lat * scale_lat)
                        edge_sub[x.line]["lons"].append(v.visual_lon * scale_lon)
                        edge_sub[x.line]["lats"].append(n[0].visual_lat * scale_lat)
                        edge_sub[x.line]["lons"].append(n[0].visual_lon * scale_lon)
                        edge_sub[x.line]["lats"].append(None)
                        edge_sub[x.line]["lons"].append(None)
                    else:
                        # Start coord
                        edge_lrt["lats"].append(v.visual_lat * scale_lat)
                        edge_lrt["lons"].append(v.visual_lon * scale_lon)

                        # End coord
                        edge_lrt["lats"].append(n[0].visual_lat * scale_lat)
                        edge_lrt["lons"].append(n[0].visual_lon * scale_lon)

                        # Break
                        edge_lrt["lats"].append(None)
                        edge_lrt["lons"].append(None)

                elif x.edge_type == 'streetcar':
                    # Start coord
                    edge_st["lats"].append(v.visual_lat * scale_lat)
                    edge_st["lons"].append(v.visual_lon * scale_lon)

                    # End coord
                    edge_st["lats"].append(n[0].visual_lat * scale_lat)
                    edge_st["lons"].append(n[0].visual_lon * scale_lon)

                    # Break
                    edge_st["lats"].append(None)
                    edge_st["lons"].append(None)

    return edge_sub, edge_lrt, edge_st


def visualize_graph(graph: TTCGraph) -> go.Figure:
    """Visualize the TTC network.."""

    vertices = graph.get_all_vertex_obj()
    edge_sub, edge_lrt, edge_st = get_all_edges(vertices)

    fig = go.Figure()

    # Draw one trace per subway line, each with its own colour
    line_labels = {"1": "Line 1 Yonge–University", "2": "Line 2 Bloor–Danforth",
                   "4": "Line 4 Sheppard", "5": "Line 5 Eglinton", "6": "Line 6 Finch West"}
    for line_num, colour in SUBWAY_LINE_COLOURS.items():
        fig.add_trace(go.Scatter(
            x=edge_sub[line_num]["lats"],
            y=edge_sub[line_num]["lons"],
            mode='lines',
            line={'width': 8, 'color': colour},
            hoverinfo='none',
            name=line_labels[line_num]
        ))

    fig.add_trace(go.Scatter(
        x=edge_lrt["lats"],
        y=edge_lrt["lons"],
        mode='lines',
        line={'width': 8, 'color': 'green'},
        hoverinfo='none',
        name="LRT"
    ))
    fig.add_trace(go.Scatter(
        x=edge_st["lats"],
        y=edge_st["lons"],
        mode='lines',
        line={'width': 2, 'color': 'rgb(218, 37, 29)'},  # TTC official surface red
        hoverinfo='none',
        name="Streetcar Lines (501–512)"
    ))

    # Draw all the stations
    fig.add_trace(go.Scatter(
        x=[v.visual_lat * 15 for v in vertices],
        y=[v.visual_lon * -15 for v in vertices],
        mode='markers',
        marker={'size': 12, 'color': 'white', 'line': {'width': 2, 'color': 'black'}},
        text=[v.name for v in vertices],
        customdata=[v.vertex_id for v in vertices],
        hoverinfo="text",
        name="Station",
        showlegend=True
    ))

    # Add the legend
    fig.update_layout(
        yaxis={
            'scaleanchor': "x",
            'scaleratio': 0.65,
        },
        plot_bgcolor='white',
        showlegend=True,
        legend={
            'title': {'text': "<b>TTC Lines</b>", 'font': {'size': 13}},
            'bgcolor': "rgba(255,255,255,0.9)",
            'bordercolor': "rgba(0,0,0,0.2)",
            'borderwidth': 1,
            'x': 0.01,
            'y': 0.99,
            'xanchor': "left",
            'yanchor': "top",
            'font': {'size': 12},
            'itemsizing': "constant",
            'tracegroupgap': 4}
    )

    fig.update_xaxes(showgrid=False, zeroline=False, visible=False)
    fig.update_yaxes(showgrid=False, zeroline=False, visible=False)

    return fig


def highlight_path(fig1: go.Figure, path: Path, graph: TTCGraph) -> go.Figure:
    """Update the figure to highlight path."""

    fig = go.Figure(fig1)
    if not path.steps:
        return fig

    # Getting the edges in the path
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

    # Highlighting the path
    fig.add_trace(go.Scatter(
        x=edge["lats"],
        y=edge["lons"],
        mode='markers+lines',
        marker={'size': 15, 'color': 'red'},
        line={'width': 9, 'color': 'red'},
        hoverinfo='skip',
        name="Path"
    ))

    # Highlight the walking portion with a different colour
    fig.add_trace(go.Scatter(
        x=walk["lats"],
        y=walk["lons"],
        mode='markers+lines',
        marker={'size': 15, 'color': 'purple'},
        line={'width': 9, 'color': 'purple'},
        hoverinfo='skip',
        name="Path"
    ))

    # Highlight the starting and ending station
    fig.add_trace(go.Scatter(
        x=[v.visual_lat * 15 for v in stations],
        y=[v.visual_lon * -15 for v in stations],
        mode='markers',
        marker={'size': 15, 'color': 'white', 'line': {'width': 4, 'color': 'red'}},
        text=[v.name for v in stations],
        hoverinfo="text",
        name='Stations'
    ))

    return fig


FIGURE = visualize_graph(main.get_graph())
STATION = main.get_graph().get_all_vertex_obj()


def initialize_app() -> None:
    """Initialize the app's layout."""
    APP.layout = html.Div([
        dcc.Store("figure-data", data={}),
        dcc.Store("input-data", data={}),
        html.H1(children="TTC Delay Predictor", style={'text-align': 'center'}),
        html.Div(className='row', children=[
            html.Div(children=[
                html.Label(['From: '], style={'font-weight': 'bold'}),
                dcc.Dropdown(options=[{'label': s.name, 'value': s.vertex_id} for s in STATION],
                             id='start')], style={'width': '50%'}),
            html.Div(children=[
                html.Label(['To: '], style={'font-weight': 'bold'}),
                dcc.Dropdown(options=[{'label': s.name, 'value': s.vertex_id} for s in STATION],
                             id='end')], style={'width': '50%'})], style={'display': 'flex'}),
        html.Div(id='delay-error', style={'color': 'red', 'font-size': '15px', 'margin': '2px 0 4px 0'}),
        html.Div(className='row', children=[
            html.Div(children=[
                html.Label(['Delay from: '], style={'font-weight': 'bold'}),
                dcc.Dropdown(options=[{'label': s.name, 'value': s.vertex_id} for s in STATION],
                             id='start-dl')], style={'width': '50%'}),
            html.Div(children=[
                html.Label(['To: '], style={'font-weight': 'bold'}),
                dcc.Dropdown(options=[{'label': s.name, 'value': s.vertex_id} for s in STATION],
                             id='end-dl')], style={'width': '50%'})], style={'display': 'flex'}),
        html.Div(className='row', children=[
            html.Div(children=[
                html.Label(['Weather:']),
                dcc.Dropdown(options=["clear", "rain", "snow"], id="weather")], style={'width': '33.33%'}),
            html.Div(children=[
                html.Label(['Delay Line:']),
                dcc.Dropdown(options={1: "Line 1", 2: "Line 2", 4: "Line 4", 5: "Line 5", 6: "Line 6"}, id="line")],
                style={'width': '33.33%'}),
            html.Div(children=[
                html.Label(['Delay Type:']),
                dcc.Dropdown(options=["mechanical", "alarm", "security", "weather", "medical", "operational", "other"],
                             id="type")], style={'width': '33.33%'})], style={'display': 'flex'}),
        html.Div(children=[
            html.Button("Submit", id="submit-btn"),
            html.Button("Reset", id="reset-btn", style={'margin-left': '8px'})
        ]),
        html.Div(className="row", children=[
            html.Div(children=[
                html.Label(['Path Type:']),
                dcc.RadioItems(options=["Wait For Delay to End",
                                        "Alternate Route: No Walking",
                                        "Alternate Route: With Walking",
                                        "Alternate Route: Only Walking"], value="Wait For Delay to End", id='path-type',
                               inline=True)], style={'width': '30%'}),
            html.Div(children=[
                html.Label(['Estimated Time:']),
                html.Div(id="est-time")], style={'width': '30%'}),
            html.Div(children=[
                html.Label(['Path Instructions:']),
                html.Pre(id="path-instructions", style={'whiteSpace': 'pre-wrap', 'margin': '0'})],
                style={'width': '40%'})], id="hidden", style={'display': 'none'}),
        html.Div(id="display-area", children=[
            dcc.Graph(id="graph", style={'height': '90vh'}, figure=FIGURE)])
    ])


@APP.callback(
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
def storing_data(start: int | None, end: int | None, start_dl: int | None, end_dl: int | None,
                 weather: str | None, line: str | None, tpe: str | None, _: int) -> dict:
    """Storing user inputs."""
    if dash.ctx.triggered_id == "reset-btn":
        return {}
    data = {'start': start, 'end': end, 'start-dl': start_dl, 'end-dl': end_dl, 'weather': weather, 'line': line,
            'type': tpe}
    return data


@APP.callback(
    dash.Output('figure-data', 'data'),
    dash.Output('display-area', 'children'),
    dash.Output('hidden', 'style'),
    dash.Output('path-type', 'options'),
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
def ui_update(_: int, __: int, stored_data: dict | None) -> Any:
    """Update the UI."""
    triggered = dash.ctx.triggered_id
    if triggered == "reset-btn":
        return ({},
                [dcc.Graph(id="graph", style={'height': '90vh'}, figure=FIGURE)],
                {'display': 'none'}, dash.no_update, "Wait For Delay to End",
                None, None, None, None, None, None, None)
    elif triggered == "submit-btn":
        if stored_data['start-dl'] == stored_data['end-dl'] and not stored_data['start-dl'] is None:
            stored_data['end-dl'] = None
            return ({}, [dcc.Graph(id="graph", style={'height': '90vh'}, figure=FIGURE)],
                    {'display': 'none'}, dash.no_update, "Wait For Delay to End",
                    dash.no_update, dash.no_update, dash.no_update, None, dash.no_update,
                    dash.no_update, dash.no_update)
        start = stored_data['start']
        end = stored_data['end']
        start_dl = stored_data['start-dl']
        end_dl = stored_data['end-dl']
        line = stored_data['line']
        weather = stored_data['weather']
        tpe = stored_data['type']

        temp = main.generate_path(main.get_graph(), (start, end), (start_dl, end_dl), (line, weather, tpe))
        no_delay = temp[0]
        reroute_transit = temp[1]
        reroute_withwalk = temp[2]
        reroute_onlywalk = temp[3]
        predicted_delay = temp[4]
        no_delay_fig = highlight_path(FIGURE, no_delay, main.get_graph())
        reroute_transit_fig = highlight_path(FIGURE, reroute_transit, main.get_graph())
        reroute_withwalk_fig = highlight_path(FIGURE, reroute_withwalk, main.get_graph())
        reroute_onlywalk_fig = highlight_path(FIGURE, reroute_onlywalk, main.get_graph())

        delay_entered = start_dl is not None
        delay_affects_route = predicted_delay > 0

        if no_delay.steps:
            if delay_entered and not delay_affects_route:
                wait_for_delay_eta = (f"{round(no_delay.total_time())} min "
                                      f"(Reported delay does not affect your route)")
            elif delay_affects_route:
                wait_for_delay_eta = (f"{round(no_delay.total_time() + predicted_delay)} "
                                      f"min (~{round(predicted_delay)} min delay wait)")
            else:
                wait_for_delay_eta = f"{round(no_delay.total_time())} min"
        else:
            wait_for_delay_eta = "No path found"

        path_payload = {
            "Wait For Delay to End": {
                "figure": no_delay_fig.to_plotly_json(),
                "eta": wait_for_delay_eta,
                "instructions": no_delay.print_instruction(main.get_graph())
            },
            'Alternate Route: No Walking': {
                "figure": reroute_transit_fig.to_plotly_json(),
                "eta": f"{round(reroute_transit.total_time())} min" if reroute_transit.steps else "No path found",
                "instructions": reroute_transit.print_instruction(main.get_graph())
            },
            'Alternate Route: With Walking': {
                "figure": reroute_withwalk_fig.to_plotly_json(),
                "eta": f"{round(reroute_withwalk.total_time())} min" if reroute_withwalk.steps else "No path found",
                "instructions": reroute_withwalk.print_instruction(main.get_graph())
            },
            'Alternate Route: Only Walking': {
                "figure": reroute_onlywalk_fig.to_plotly_json(),
                "eta": f"{round(reroute_onlywalk.total_time())} min" if reroute_onlywalk.steps else "No path found",
                "instructions": reroute_onlywalk.print_instruction(main.get_graph())
            }
        }

        # hides "With Walking" if it's the same route as "No Walking"
        nowalk_steps = [(s.from_id, s.to_id, s.line) for s in reroute_transit.steps]
        withwalk_steps = [(s.from_id, s.to_id, s.line) for s in reroute_withwalk.steps]
        all_options = ["Wait For Delay to End",
                       "Alternate Route: No Walking",
                       "Alternate Route: With Walking",
                       "Alternate Route: Only Walking"]
        if nowalk_steps == withwalk_steps:
            radio_options = [o for o in all_options if o != "Alternate Route: With Walking"]
        else:
            radio_options = all_options

        return (path_payload,
                [dcc.Graph(id="graph", style={'height': '90vh'},
                           figure=path_payload['Wait For Delay to End']["figure"])], {'display': 'flex'},
                radio_options, dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update,
                dash.no_update, dash.no_update, dash.no_update)
    else:
        raise dash.exceptions.PreventUpdate


@APP.callback(
    dash.Output('delay-error', 'children'),
    dash.Output('end-dl', 'value', allow_duplicate=True),
    dash.Input('start-dl', 'value'),
    dash.Input('end-dl', 'value'),
    prevent_initial_call=True
)
def validate_delay_stations(start_dl: int | None, end_dl: int | None) -> Any:
    """Show an error and clear end-dl if the user picks the same station for both delay inputs."""
    if start_dl is not None and end_dl is not None and start_dl == end_dl:
        return "Delay 'from' and 'to' must be different stations.", None
    return "", dash.no_update


@APP.callback(
    dash.Output('graph', 'figure'),
    dash.Output('est-time', 'children'),
    dash.Output('path-instructions', 'children'),
    dash.Input('path-type', 'value'),
    dash.Input('figure-data', 'data'),
    prevent_initial_call=True
)
def toggle_path(path_type: str | None, figure_data: dict | None) -> Any:
    """Update the map when the path selection changes."""
    if not figure_data or path_type not in figure_data:
        raise dash.exceptions.PreventUpdate

    return (figure_data[path_type]["figure"],
            figure_data[path_type]["eta"],
            figure_data[path_type]["instructions"])


if __name__ == "__main__":
    import python_ta

    python_ta.check_all(config={
        'max-line-length': 120,
        'disable': ['static_type_checker'],
        'extra-imports': ['dash', 'main', 'graph', 'plotly.graph_objects'],
        'max-nested-blocks': 5,
        'max-locals': 26,
        'max-args': 8,
    })
    import doctest
    doctest.testmod()
