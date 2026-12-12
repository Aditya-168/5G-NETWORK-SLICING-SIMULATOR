from dash import Dash, Input, Output, dcc, html
import pandas as pd
import plotly.express as px
from metrics.experiment_runner import ExperimentRunner, PRESETS, PROFILES

TABS = ["Live Monitor", "Latency CDF", "3GPP Comparison", "Protocol Stack", "Topology & SFC", "Stress Test"]
COLORS = {"eMBB": "#60a5fa", "URLLC": "#34d399", "mMTC": "#fbbf24"}

def graph(fig):
    fig.update_layout(template="plotly_dark", margin=dict(l=55, r=25, t=48, b=45), legend_title_text="Slice")
    return dcc.Graph(figure=fig, config={"displayModeBar": False})

def create_app(rows):
    app = Dash(__name__)
    app.title = "5G Slice Lab"
    default = PRESETS["Balanced 5G"]
    app.layout = html.Main([
        html.H1("5G Slice Lab"), html.P("Educational SDN / QoS capacity model • simulated metrics, not live network measurements"),
        html.Div([
            html.Label("Scenario preset"), dcc.Dropdown(list(PRESETS), "Balanced 5G", id="preset", clearable=False),
            *[html.Div([html.Label(label), dcc.Slider(minimum, maximum, 1, value=val, id=key, tooltip={"placement":"bottom"})])
              for label, minimum, maximum, val, key in [
                  ("eMBB reserved bandwidth (Mbps)",1,100,default[0],"embb"),
                  ("URLLC reserved bandwidth (Mbps)",1,100,default[1],"urllc"),
                  ("mMTC reserved bandwidth (Mbps)",1,100,default[2],"mmtc"),
                  ("Additional offered traffic (%)",0,100,default[3],"congestion")]],
        ], className="controls"),
        dcc.Store(id="rows", data=rows), dcc.Tabs(id="tabs", value=TABS[0], children=[dcc.Tab(label=t,value=t) for t in TABS]),
        html.Div(id="content"), html.P("The per-slice capacity reservations model isolation by construction; this does not establish isolation in a real 5G system.")
    ])
    @app.callback(Output("embb","value"),Output("urllc","value"),Output("mmtc","value"),Output("congestion","value"),Input("preset","value"))
    def preset(name):
        return PRESETS[name]
    @app.callback(Output("rows","data"),Input("embb","value"),Input("urllc","value"),Input("mmtc","value"),Input("congestion","value"))
    def simulate(a,b,c,d):
        return ExperimentRunner(a,b,c,d).run_standard(ticks=60)
    @app.callback(Output("content","children"),Input("tabs","value"),Input("rows","data"),Input("embb","value"),Input("urllc","value"),Input("mmtc","value"),Input("congestion","value"))
    def display(tab, records, a,b,c,d):
        df = pd.DataFrame(records)
        if tab == "Live Monitor":
            return [graph(px.line(df,x="time_s",y=metric,color="slice",color_discrete_map=COLORS,title=title))
                    for metric,title in [("throughput_mbps","Delivered throughput (Mbps)"),("latency_ms","Estimated latency (ms)"),("jitter_ms","Latency variation (ms)"),("loss_pct","Unserved demand (%)")]]
        if tab == "Latency CDF":
            return graph(px.ecdf(df,x="latency_ms",color="slice",color_discrete_map=COLORS,title="Empirical CDF of simulated latency"))
        if tab == "3GPP Comparison":
            grouped = df.groupby("slice").agg(mean_latency=("latency_ms","mean"),demo_sla=("sla_ms","first"),sla_fraction=("sla_met","mean")).reset_index()
            return [html.P("These are illustrative slice latency budgets, not a certification test. IMT-2020 peak data rate and device-density targets cannot be measured by this model."),
                    graph(px.bar(grouped,x="slice",y=["mean_latency","demo_sla"],barmode="group",title="Estimated latency vs illustrative SLA (ms)")),
                    graph(px.bar(grouped,x="slice",y="sla_fraction",title="Fraction of ticks meeting illustrative SLA"))]
        if tab == "Protocol Stack":
            return html.Div([html.H2("Conceptual 5G user-plane stack"),
                *[html.Div([html.Strong(layer),html.P(role)],className="panel") for layer,role in [
                    ("SDAP","Maps QoS flows to data radio bearers."),("PDCP","Header compression and security processing."),("RLC","Segmentation and retransmission as configured."),("MAC","Scheduling and multiplexing."),("PHY","Radio modulation and transmission.")]],
                html.P("Per-layer delays are not modeled independently.")])
        if tab == "Topology & SFC":
            return html.Div([html.H2("Conceptual topology"),html.Pre("Traffic profiles → SDN reservation policy → separate slice queues → metrics\nVirtual firewall → load balancer → application (illustrative service chain)"),html.P("NFV/service-chain topology is conceptual; no virtual network functions are deployed.")])
        runner=ExperimentRunner(a,b,c,d)
        base=pd.DataFrame(runner.run_standard(60)); stress=pd.DataFrame(runner.run_standard(60,embb_multiplier=10))
        comp=pd.concat([base.assign(scenario="Baseline"),stress.assign(scenario="10× eMBB traffic")])
        mean=comp.groupby(["slice","scenario"],as_index=False)[["latency_ms","loss_pct"]].mean()
        return [html.P("Reserved URLLC and mMTC capacity does not change in this model."),
                graph(px.bar(mean,x="slice",y="latency_ms",color="scenario",barmode="group",title="Mean estimated latency under stress")),
                graph(px.bar(mean,x="slice",y="loss_pct",color="scenario",barmode="group",title="Mean unserved demand under stress"))]
    return app
