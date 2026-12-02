"""Page 4 - Discount Impact Analysis (Power BI style cross-filtering).

Self-contained: only needs get_data / apply_glass / fmt_money / CURRENCY from utils.py.
"""
import html
import inspect
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import plotly.graph_objects as go
import streamlit as st

from utils import CURRENCY, apply_glass, fmt_money, get_data

st.set_page_config(page_title="Discount Impact Analysis", page_icon="🏷️",
                   layout="wide", initial_sidebar_state="collapsed")
apply_glass()

# ------------------------------------------------------------------
# "Discount Scenario Rate" parameter  (10% = the value used in your Power BI)
# ------------------------------------------------------------------
SCENARIO_RATE = 0.10

st.markdown("""
<style>
.title-card { text-align: left; }
.title-card span { display: block; margin-top: 6px; line-height: 1.5; }
.sec-title { text-align: left; padding-left: 6px; }
.st-key-scroll_box::-webkit-scrollbar, .st-key-scroll_box *::-webkit-scrollbar { width: 10px; height: 10px; }
.st-key-scroll_box::-webkit-scrollbar-thumb, .st-key-scroll_box *::-webkit-scrollbar-thumb
    { background: rgba(255,255,255,.35); border-radius: 10px; }
.st-key-scroll_box::-webkit-scrollbar-track, .st-key-scroll_box *::-webkit-scrollbar-track
    { background: rgba(255,255,255,.06); }
</style>
""", unsafe_allow_html=True)

MKT_COLORS = {"Africa": "#3FA9FF", "Europe": "#4F6BFF", "LATAM": "#F28C5B",
              "Pacific Asia": "#C45BD8", "USCA": "#EC6FB6"}
BAND_COLOR, ACTUAL_COLOR, SCEN_COLOR = "#B15CD9", "#3FA9FF", "#F28C5B"

# Works on old and new Streamlit versions (no deprecated keyword arguments)
_CHART_FULL = ({"width": "stretch"} if "width" in inspect.signature(st.plotly_chart).parameters
               else {"use_container_width": True})
_BTN_FULL = ({"width": "stretch"} if "width" in inspect.signature(st.button).parameters
             else {"use_container_width": True})
CHART_CFG = {"displayModeBar": False}

df = get_data()
ALL_MKTS = sorted(df["market"].unique())

# ------------------------------------------------------------------
# interaction state  (Power BI behaviour)
#   p4_src : which visual holds the active selection  (None | "sc" | "band" | "cat")
#   p4_sel : the selected values of that visual
# Only ONE visual is the "source" at a time - clicking another visual replaces it.
# The source chart is never re-drawn by its own click, so click / click-again (deselect) /
# shift+click (multi-select) work natively. All other charts restart fresh (new widget key)
# and show the filtered data.
# ------------------------------------------------------------------
S = st.session_state
CHARTS = ("sc", "band", "cat")
for _k, _v in {"p4_src": None, "p4_sel": [], **{f"p4_n_{c}": 0 for c in CHARTS}}.items():
    S.setdefault(_k, _v)
KEY = {c: f"p4_{c}_{S[f'p4_n_{c}']}" for c in CHARTS}


def set_source(src, vals):
    vals = list(dict.fromkeys(vals))
    S["p4_src"], S["p4_sel"] = (src if vals else None), vals
    for c in CHARTS:
        if c != src:
            S[f"p4_n_{c}"] += 1


def pick_markets(points):
    out = []
    for p in points:
        cd = p.get("customdata")
        cd = cd[0] if isinstance(cd, (list, tuple)) and cd else cd
        if cd in ALL_MKTS:
            out.append(cd)
        elif p.get("curve_number") is not None and int(p["curve_number"]) < len(ALL_MKTS):
            out.append(ALL_MKTS[int(p["curve_number"])])
    return out


def on_chart(src, field):
    """Called by Streamlit right after the user clicks a chart."""
    pts = S[f"p4_{src}_{S[f'p4_n_{src}']}"]["selection"]["points"]
    vals = pick_markets(pts) if src == "sc" else [p[field] for p in pts if field in p]
    set_source(src, vals)


def clear_all():
    S["p4_src"], S["p4_sel"] = None, []
    for c in CHARTS:
        S[f"p4_n_{c}"] += 1


def safe_div(a, b):
    return a / b * 100 if b else 0.0


# ------------------------------------------------------------------
# heading + KPI slot + slicers
# ------------------------------------------------------------------
st.markdown('<div class="glass title-card"><h1>Discount Impact Analysis</h1>'
            '<span>How much profit do discounts cost us? This page compares actual profit with the profit we '
            'would have made without discounts and with a simulated discount scenario. See how discount rate '
            'relates to profit margin in each market, which discount bands earn the best margin and how '
            'actual and scenario profit differ by category. Use the slicers, or click a bubble or bar to '
            'filter every visual.</span></div>', unsafe_allow_html=True)
st.write("")
kpi_slot = st.container()
st.write("")
s1, s2, s3 = st.columns(3)
with s1:
    f_prod = st.multiselect("Product_Name", sorted(df["product_name"].unique()), placeholder="All", on_change=clear_all)
with s2:
    f_cat = st.multiselect("Category_Name", sorted(df["category_name"].unique()), placeholder="All", on_change=clear_all)
with s3:
    f_mkt = st.multiselect("Market", ALL_MKTS, placeholder="All", on_change=clear_all)

base = df
if f_prod:
    base = base[base["product_name"].isin(f_prod)]
if f_cat:
    base = base[base["category_name"].isin(f_cat)]
if f_mkt:
    base = base[base["market"].isin(f_mkt)]
if base.empty:
    st.warning("No data for the selected slicers.")
    st.stop()

# ------------------------------------------------------------------
# cross-filter: the source visual shows everything, all other visuals are filtered
# ------------------------------------------------------------------
src, sel = S["p4_src"], S["p4_sel"]


def only(d, who):
    """Filter d by the active selection, unless `who` is the visual that holds it."""
    if src is None or src == who or not sel:
        return d
    col = {"sc": "market", "band": "discount_band", "cat": "category_name"}[src]
    return d[d[col].isin(sel)]


d_sc, d_band, d_cat = only(base, "sc"), only(base, "band"), only(base, "cat")
d_all = only(base, None)


def measures(d):
    sales, profit, disc = d["sales"].sum(), d["profit"].sum(), d["order_item_discount"].sum()
    no_disc = profit + disc                      # No Discount Profit
    scenario = no_disc - sales * SCENARIO_RATE   # Scenario Profit
    return sales, profit, disc, no_disc, scenario


sales, profit, disc, no_disc, scenario = measures(d_all)
impact_ratio = safe_div(disc, no_disc)           # Discount Impact Ratio

with kpi_slot:
    k = st.columns(4)
    for col, cls, val, lbl in [(k[0], "marg", f"{impact_ratio:.2f}%", "Discount Impact Ratio"),
                               (k[1], "rev", fmt_money(no_disc), "No Discount Profit"),
                               (k[2], "prof", fmt_money(disc), "Total Discount"),
                               (k[3], "marg", fmt_money(scenario), "Scenario Profit")]:
        col.markdown(f'<div class="glass kpi {cls}"><div class="val">{val}</div>'
                     f'<div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

if src and sel:
    label = {"sc": "Market", "band": "Discount band", "cat": "Category"}[src]
    chips = "".join(f'<span class="chip">{label}: {html.escape(str(x))}</span>' for x in sel)
    a, b = st.columns([5, 1])
    a.markdown(f'<div style="margin-top:10px">{chips}</div>', unsafe_allow_html=True)
    b.button("✖ Clear selections", on_click=clear_all, **_BTN_FULL)
st.write("")


def style_fig(fig, height):
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#f1f1ff"), margin=dict(l=10, r=70, t=20, b=10), dragmode=False)
    fig.update_xaxes(gridcolor="rgba(255,255,255,.08)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,.08)", zeroline=False)
    return fig


DIM = dict(selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=.3)))

# ------------------------------------------------------------------
# CARD 1 : Discount rate vs profit margin by market  (bubble / scatter)
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Discount Rate vs Profit Margin by Market</div>', unsafe_allow_html=True)
    g = d_sc.groupby("market").agg(s=("sales", "sum"), p=("profit", "sum"), d=("order_item_discount", "sum"))
    tot_d = g["d"].sum()
    sizeref = 2.0 * max(g["s"].max(), 1) / (62 ** 2)
    fig1 = go.Figure()
    for mk in ALL_MKTS:        # one trace per market -> coloured legend and stable curve numbers
        if mk in g.index:
            x, y = safe_div(g.loc[mk, "d"], tot_d), safe_div(g.loc[mk, "p"], g.loc[mk, "s"])
            fig1.add_trace(go.Scatter(
                x=[x], y=[y], mode="markers+text", name=mk, customdata=[[mk]],
                text=[f"{y:.2f}%"], textposition="top center", textfont=dict(color="#FFFFFF", size=12),
                marker=dict(size=[g.loc[mk, "s"]], sizemode="area", sizeref=sizeref, sizemin=10,
                            color=MKT_COLORS.get(mk, "#aaa"), opacity=0.92,
                            line=dict(color="rgba(255,255,255,.7)", width=1.5)),
                selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=.25)),
                hovertemplate=f"{mk}<br>Discount Rate: %{{x:.2f}}%<br>Profit Margin: %{{y:.2f}}%<extra></extra>"))
        else:
            fig1.add_trace(go.Scatter(x=[], y=[], name=mk, customdata=[], mode="markers",
                                      marker=dict(color=MKT_COLORS.get(mk, "#aaa"), size=10)))
    style_fig(fig1, 540)
    fig1.update_layout(legend=dict(orientation="h", y=1.08, x=0, font=dict(color="#FFFFFF", size=13)))
    fig1.update_xaxes(title="Discount Rate (%)", ticksuffix="%", rangemode="tozero")
    fig1.update_yaxes(title="Profit Margin(%)", ticksuffix="%")
    st.plotly_chart(fig1, key=KEY["sc"], on_select=lambda: on_chart("sc", None),
                    selection_mode="points", config=CHART_CFG, **_CHART_FULL)

st.write("")

# ------------------------------------------------------------------
# CARD 2 : Profit margin (%) by discount band  (clustered column)
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Profit Margin (%) by discount_band</div>', unsafe_allow_html=True)
    gb = d_band.groupby("discount_band").agg(s=("sales", "sum"), p=("profit", "sum"))
    bands = sorted(gb.index, reverse=True)      # same order as your Power BI (use sorted(gb.index) for 0-5% first)
    vals = [safe_div(gb.loc[b_, "p"], gb.loc[b_, "s"]) for b_ in bands]
    fig2 = go.Figure(go.Bar(
        x=bands, y=vals, name="Profit Margin (%)",
        marker=dict(color=BAND_COLOR, line=dict(color="rgba(255,255,255,.5)", width=1)),
        text=[f"{v:.2f}%" for v in vals], textposition="outside", textfont=dict(size=13), cliponaxis=False,
        hovertemplate="%{x}<br>Profit Margin: %{y:.2f}%<extra></extra>", **DIM))
    style_fig(fig2, 460)
    fig2.update_xaxes(title="discount_band")
    fig2.update_yaxes(title="Profit Margin (%)", ticksuffix="%", rangemode="tozero")
    st.plotly_chart(fig2, key=KEY["band"], on_select=lambda: on_chart("band", "x"),
                    selection_mode="points", config=CHART_CFG, **_CHART_FULL)

st.write("")

# ------------------------------------------------------------------
# CARD 3 : Actual vs simulated profit by category  (scrollable)
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Actual vs Simulated Profit by Category</div>', unsafe_allow_html=True)
    gc = d_cat.groupby("category_name").agg(s=("sales", "sum"), p=("profit", "sum"), d=("order_item_discount", "sum"))
    gc["scen"] = gc["p"] + gc["d"] - gc["s"] * SCENARIO_RATE
    gc = gc.sort_values("p", ascending=True)          # biggest category on top
    cats = list(gc.index)
    fig3 = go.Figure()
    for nm, col, colr in [("Scenario Profit", "scen", SCEN_COLOR), ("Total profit", "p", ACTUAL_COLOR)]:
        fig3.add_bar(
            y=cats, x=gc[col], orientation="h", name=nm,
            marker=dict(color=colr, line=dict(color="rgba(255,255,255,.45)", width=1)),
            text=[f"{CURRENCY} {v / 1e6:.2f}M" for v in gc[col]], textposition="outside",
            textfont=dict(size=12), cliponaxis=False,
            hovertemplate="%{y}<br>" + nm + ": " + CURRENCY + "%{x:,.2f}<extra></extra>", **DIM)
    style_fig(fig3, 90 + 46 * len(cats))
    fig3.update_layout(barmode="group", bargap=.25,
                       legend=dict(orientation="h", y=1.0, x=0, traceorder="reversed",
                                   font=dict(color="#FFFFFF", size=13)),
                       margin=dict(l=10, r=90, t=60, b=10))
    fig3.update_xaxes(tickprefix=CURRENCY + " ", side="top")
    fig3.update_yaxes(automargin=True, tickfont=dict(size=12))
    with st.container(height=540, border=False, key="scroll_box"):      # scroll inside the card
        st.plotly_chart(fig3, key=KEY["cat"], on_select=lambda: on_chart("cat", "y"),
                        selection_mode="points", config=CHART_CFG, **_CHART_FULL)