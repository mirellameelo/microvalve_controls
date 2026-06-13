import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

def plot_data(data, var1=None, var2=None, var3=None):
    plot_data = []
    colors = ['#FFC0CB', '#FFB6C1', '#FF1493']

    if var1:
        plot_data.append(
            go.Scatter(
                x=data['time'],
                y=data[var1],
                mode='lines+markers',
                marker=dict(color=colors[0] if colors else '#FF1493'),
                name=var1
            )
        )

    if var2:
        plot_data.append(
            go.Scatter(
                x=data['time'],
                y=data[var2],
                mode='lines+markers',
                marker=dict(color=colors[1] if colors else '#FFB6C1'),
                name=var2
            )
        )

    if var3:
        plot_data.append(
            go.Scatter(
                x=data['time'],
                y=data[var3],
                mode='lines+markers',
                marker=dict(color=colors[2] if colors else '#630763'),
                name=var3
            )
        )

    fig = make_subplots()
    for trace in plot_data:
        fig.add_trace(trace)

    fig.update_layout(
        title="title",
        legend=dict(x=0, y=1),
        yaxis_title='Volume (mL)'
    )

    fig.show()


df = pd.read_csv("./data/19894_volume.log", header=None)

# Extracting necessary columns: timestamp, 'Vol In:' and the action ('ASPIRATE', 'DISPENSE', etc.)
df = df[[0, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24]]

df.columns = ["time", "Expctd Vol (pump)", "Pnuematic Vol (pump)", 
              "Curr Tube Vol (comp vis)", "Tube Offset Vol", 
              "Accum Vol", "Estimated Vol (comp vis)", "Error (Expctd-Estimtd)", "Feedback Retry", "Feedback ACTION", "Image", "Tube Index"]

df["time"] = pd.to_datetime(df["time"])

plot_data(df, "Expctd Vol (pump)", "Estimated Vol (comp vis)", "Curr Tube Vol (comp vis)")