"""Page 2 - Customer Value Dashboard (Power BI style cross-filtering)."""
import inspect
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import plotly.graph_objects as go
import streamlit as st

from utils import CURRENCY, apply_glass, fmt_money, get_data, points_of, remember

st.set_page_config(page_title="Customer Value Dashboard", page_icon="👥",
                   layout="wide", initial_sidebar_state="collapsed")
apply_glass()

st.markdown("""
<style>
.title-card { text-align: left; }
.title-card span { display: block; margin-top: 6px; line-height: 1.5; }
.sec-title { text-align: left; padding-left: 6px; }   /* chart headings on the left */
</style>
""", unsafe_allow_html=True)

PINK = "#F58DC4"
SEG_COLORS = {"Consumer": (30, 144, 255), "Corporate": (168, 52, 126), "Home Office": (230, 230, 230)}

# Works on old and new Streamlit versions (no deprecated keyword arguments)
_CHART_FULL = ({"width": "stretch"} if "width" in inspect.signature(st.plotly_chart).parameters
               else {"use_container_width": True})
_BTN_FULL = ({"width": "stretch"} if "width" in inspect.signature(st.button).parameters
             else {"use_container_width": True})
CHART_CFG = {"displayModeBar": False}

df = get_data()
if "customer_label" not in df.columns:      # in case an older utils.py is still in use
    df = df.assign(customer_label=df["customer_name"] + " (" + df["customer_id"].astype(str) + ")")

# ------------------------------------------------------------------
# state helpers
# ------------------------------------------------------------------
st.session_state.setdefault("c_reset_n", 0)
N = st.session_state["c_reset_n"]
K_TOP, K_BOT, K_DON = f"top_chart_{N}", f"bot_chart_{N}", f"donut_chart_{N}"


def donut_points(key, labels):
    """Segment names clicked on the donut (label, or index fallback)."""
    out = []
    try:
        for p in st.session_state[key]["selection"]["points"]:
            if p.get("label") in labels:
                out.append(p["label"])
            else:
                i = p.get("point_index", p.get("point_number", p.get("pointNumber")))
                if i is not None and int(i) < len(labels):
                    out.append(labels[int(i)])
    except Exception:
        pass
    return out


def clear_selections():
    for k in ("p2_top", "p2_bot", "p2_don"):
        st.session_state[k] = []
    st.session_state["c_reset_n"] += 1


def fmt_k(v, d=2):
    return f"{v / 1e3:,.{d}f}K"


# ------------------------------------------------------------------
# heading + KPI slot + slicers
# ------------------------------------------------------------------
st.markdown('<div class="glass title-card"><h1>Customer Value Dashboard</h1>'
            '<span>Find out who drives your profit. This page compares the 10 most and 10 least profitable '
            'customers and shows how the Consumer, Corporate and Home Office segments contribute to total profit. '
            'Customer Value Index = total profit per customer. Use the slicers, or click a bar or donut slice '
            'to filter every visual.</span></div>',
            unsafe_allow_html=True)
st.write("")
kpi_slot = st.container()
st.write("")
s1, s2 = st.columns(2)
with s1:
    f_market = st.multiselect("market", sorted(df["market"].unique()), placeholder="All")
with s2:
    f_seg = st.multiselect("customer_segment", sorted(df["customer_segment"].unique()), placeholder="All")

base = df
if f_market:
    base = base[base["market"].isin(f_market)]
if f_seg:
    base = base[base["customer_segment"].isin(f_seg)]
if base.empty:
    st.warning("No data for the selected slicers.")
    st.stop()

# ------------------------------------------------------------------
# cross-filtering
# ------------------------------------------------------------------
seg_all = sorted(base["customer_segment"].unique())
sel_segs = [s for s in st.session_state.get("p2_don", []) if s in seg_all]

d_seg = base[base["customer_segment"].isin(sel_segs)] if sel_segs else base     # drives Top/Bottom 10

cust_profit = d_seg.groupby("customer_label")["profit"].sum()
top = cust_profit.nlargest(10).sort_values()                 # ascending -> biggest bar on top
bot = cust_profit.nsmallest(10).sort_values(ascending=False)  # most negative bar on top

shown = set(top.index) | set(bot.index)
sel_custs = [c for c in dict.fromkeys(st.session_state.get("p2_top", []) + st.session_state.get("p2_bot", [])) if c in shown]

d_all = d_seg[d_seg["customer_label"].isin(sel_custs)] if sel_custs else d_seg   # KPIs
d_don = base[base["customer_label"].isin(sel_custs)] if sel_custs else base      # donut ignores its own clicks

total_profit = d_all["profit"].sum()
n_cust = d_all["customer_id"].nunique()
cvi = total_profit / n_cust if n_cust else 0.0               # Customer Value Index = profit per customer

with kpi_slot:
    k1, k2 = st.columns(2)
    for col, cls, val, lbl in [(k1, "marg", f"{CURRENCY} {cvi:,.2f}", "Customer Value Index"),
                               (k2, "prof", fmt_money(total_profit), "Total Profit")]:
        col.markdown(f'<div class="glass kpi {cls}"><div class="val">{val}</div>'
                     f'<div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

if sel_segs or sel_custs:
    chips = "".join(f'<span class="chip">Segment: {s}</span>' for s in sel_segs) + \
            "".join(f'<span class="chip">Customer: {c}</span>' for c in sel_custs)
    a, b = st.columns([5, 1])
    a.markdown(f'<div style="margin-top:10px">{chips}</div>', unsafe_allow_html=True)
    b.button("✖ Clear selections", on_click=clear_selections, **_BTN_FULL)
st.write("")


def style_fig(fig, height):
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#f1f1ff"), margin=dict(l=10, r=50, t=10, b=10), dragmode=False)
    fig.update_xaxes(gridcolor="rgba(255,255,255,.08)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,.08)", zeroline=False)
    fig.update_traces(selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=.3)),
                      selector=dict(type="bar"))
    return fig


def idx_of(names, picked):
    return [i for i, n in enumerate(names) if n in picked] or None


def customer_bar(series, key, store, height, negative=False):
    names = list(series.index)
    fig = go.Figure(go.Bar(
        x=series.values, y=names, orientation="h",
        marker=dict(color=PINK, line=dict(color="rgba(255,255,255,.5)", width=1)),
        text=[fmt_k(v, 2) for v in series.values], textposition="outside", cliponaxis=False,
        hovertemplate="%{y}<br>Total Profit: " + CURRENCY + "%{x:,.2f}<extra></extra>",
        selectedpoints=idx_of(names, sel_custs)))
    style_fig(fig, height)
    fig.update_xaxes(tickprefix=CURRENCY + " ")
    if negative:   # zero on the right, customer names on the left
        fig.update_xaxes(range=[series.min() * 1.25, 0])
        fig.update_yaxes(anchor="free", position=0, automargin=True)
    else:
        fig.update_yaxes(automargin=True)
    st.plotly_chart(fig, key=key, on_select=remember(store, lambda: points_of(key, "y")), selection_mode="points",
                    config=CHART_CFG, **_CHART_FULL)


# ------------------------------------------------------------------
# CARD 1 : Top 10 customers by profit
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Top 10 Customers by Profit</div>', unsafe_allow_html=True)
    customer_bar(top, K_TOP, "p2_top", 460)
st.write("")

# ------------------------------------------------------------------
# CARD 2 : Bottom 10 customers by profit
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Bottom 10 Customers by Profit</div>', unsafe_allow_html=True)
    customer_bar(bot, K_BOT, "p2_bot", 460, negative=True)
st.write("")

# ------------------------------------------------------------------
# CARD 3 : Customer segment profit contribution (donut)
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Customer Segment Profit Contribution</div>', unsafe_allow_html=True)
    sg = d_don.groupby("customer_segment")["profit"].sum().reindex(seg_all).fillna(0)
    sg = sg.clip(lower=0) if (sg < 0).any() else sg      # a donut can't draw negative slices
    colors = []
    for s in seg_all:
        r, g_, b_ = SEG_COLORS.get(s, (150, 150, 255))
        dim = bool(sel_segs) and s not in sel_segs
        colors.append(f"rgba({r},{g_},{b_},{0.3 if dim else 1})")
    fig3 = go.Figure(go.Pie(
        labels=seg_all, values=sg.values, hole=0.6, sort=False,
        marker=dict(colors=colors, line=dict(color="rgba(255,255,255,.55)", width=1.5)),
        pull=[0.06 if s in sel_segs else 0 for s in seg_all],
        textinfo="percent", textposition="outside", textfont=dict(color="#FFFFFF", size=13),
        hovertemplate="%{label}<br>Total Profit: " + CURRENCY + "%{value:,.2f}<extra></extra>"))
    fig3.update_layout(height=460, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                       font=dict(color="#f1f1ff"), margin=dict(l=10, r=10, t=20, b=20),
                       legend=dict(orientation="v", y=0.5, x=1.0, font=dict(color="#FFFFFF", size=14)))
    st.plotly_chart(fig3, key=K_DON, on_select=remember("p2_don", lambda: donut_points(K_DON, sorted(df["customer_segment"].unique()))), selection_mode="points",
                    config=CHART_CFG, **_CHART_FULL)