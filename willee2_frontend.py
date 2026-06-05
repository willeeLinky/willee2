# -*- coding: utf-8 -*-
# import serial  ##000
# import time
# from datetime import date as Date
# from datetime import timedelta
# # import datetime as dt
# from datetime import datetime as dt
# import sqlite3
import os
# import logging
import sqlite3
import willee2_backend as feedDB
import numpy as np
# import matplotlib.pyplot as plt
import dash
from dash.dependencies import Input, Output
import dash_html_components as html
import dash_core_components as dcc

import plotly.graph_objects as go

def serve_layout():
    layout = html.Div([html.H4(id='TitreAvantFig2_BASE'),
                       html.Div([
                    dcc.Graph(
                        id='daily_mean_power_figure_BASE',
                        #figure=fig_mean_power
                    )], className='nine columns', style={'border': '3px solid white'}
                )],)
    return layout

app = dash.Dash(__name__ )
app.layout = serve_layout
app.title = 'WILLEE2'

def readTable_willee2(sqliteConnection, tableName):
    """read the database"""
    sqlite_select_query = "SELECT * FROM " + tableName
    if tableName == "BASE_daily_mean_power":
        sqlite_select_query = "SELECT instant, power_hpleines, power_hcreuses FROM " + tableName + " ORDER BY instant"
    cursor = sqliteConnection.cursor()
    cursor = cursor.execute(sqlite_select_query)
    return cursor.fetchall()

@app.callback(
    Output('daily_mean_power_figure_BASE', 'figure'),
    [Input('TitreAvantFig2_BASE', 'start_date')]
    )
def update_mean_power_figure_BASE(start_date):
    sqliteConnection = feedDB.connectToDatabase(database)
    records = readTable_willee2(sqliteConnection, tableName)
    # time_raw = [records[ind][0] for ind in range(len(records))]
    h_pleines_raw = np.array([records[ind][1] for ind in range(len(records))])
    h_creuses_raw = np.array([records[ind][2] for ind in range(len(records))])

    h_pleines = (h_pleines_raw[1:] - h_pleines_raw[0:-1]) / 1000
    h_creuses = (h_creuses_raw[1:] - h_creuses_raw[0:-1]) / 1000

    abscisse = [feedDB.convertFromTimestampToDatetime(tuple[0]) for tuple in records]
    # df = pd.DataFrame({'time': abscisse[:-1], 'h_pleines': h_pleines, 'h_creuses': h_creuses})

    fig = go.Figure([go.Bar(x=abscisse[:-1], y=h_pleines+h_creuses, name="HP+HC")])
    fig.add_trace(go.Bar(x=abscisse[:-1], y=h_creuses, name="HC"))
    fig.update_layout(barmode="overlay",
                      bargap=0.1,
                      showlegend=True,
                      xaxis_title="Jour",
                      yaxis_title="Consommation (kWh)")
                      
                      
    #import numpy
    #print("h_pleines")
    #print(h_pleines)
    #print(h_pleines[-1]-h_pleines[0])
    #print(np.sum(h_pleines))
    #print("--- \n h_creuses")
    #print(h_creuses)
    #print(h_creuses[-1]-h_creuses[0])
    #print(np.sum(h_creuses))
    return fig

if __name__ == '__main__':
    # https://plotly.com/python/histograms/

    database = os.path.dirname(os.path.realpath(__file__)) + '/DataBase.db'
    # database = 'DataBase.db'
    tableName = "BASE_daily_mean_power"


    app.run_server(debug=True, host='0.0.0.0', port=8050)

