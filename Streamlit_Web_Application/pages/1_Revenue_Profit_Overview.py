"""Page 1 - Revenue & Profit Overview (Power BI style cross-filtering)."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import inspect

import plotly.graph_objects as go
import streamlit as st

from utils import CURRENCY, apply_glass, fmt_money, get_data

st.set_page_config(page_title="Revenue & Profit Overview", page_icon="📊",
                   layout="wide", initial_sidebar_state="collapsed")
apply_glass()

# glass table + row-button styling (page specific)
st.markdown("""
<style>
.th, .td { min-height: 40px; display: flex; align-items: center; justify-content: flex-end;
    padding: 0 12px; font-size: .95rem; }
.th { font-weight: 700; background: rgba(127,90,240,.35); border-radius: 10px; min-height: 42px; }
.td { background: rgba(255,255,255,.06); border-radius: 10px; }
.td.sel { background: rgba(127,90,240,.35); }
.th.l { justify-content: flex-start; }
/* market-name buttons inside the table look like glass cells */
div[class*="st-key-row_"] button { width: 100%; justify-content: flex-start; min-height: 40px;
    background: rgba(255,255,255,.06) !important; border: none !important; border-radius: 10px !important;
    color: #f1f1ff !important; font-weight: 600; }
div[class*="st-key-row_"] button:hover { background: rgba(127,90,240,.45) !important; }
div[class*="st-key-row_"] button[data-testid="stBaseButton-primary"] { background: rgba(127,90,240,.55) !important; }
</style>
""", unsafe_allow_html=True)

PURPLE, GREEN = "#B57BFF", "#6EF0A0"

# Works on old and new Streamlit versions (no deprecated keyword arguments)
_CHART_FULL = ({"width": "stretch"} if "width" in inspect.signature(st.plotly_chart).parameters
               else {"use_container_width": True})
_BTN_FULL = ({"width": "stretch"} if "width" in inspect.signature(st.button).parameters
             else {"use_container_width": True})
CHART_CFG = {"displayModeBar": False}
df = get_data()

# ------------------------------------------------------------------
# state helpers  (clicks live in st.session_state)
# ------------------------------------------------------------------
st.session_state.setdefault("reset_n", 0)
N = st.session_state["reset_n"]
K_REG, K_MKT, K_TBL = f"reg_chart_{N}", f"mkt_chart_{N}", f"tbl_sel_{N}"
st.session_state.setdefault(K_TBL, [])


def chart_points(key: str, field: str) -> list:
    try:
        return [p[field] for p in st.session_state[key]["selection"]["points"] if field in p]
    except Exception:
        return []


def clear_selections():
    st.session_state["reset_n"] += 1


def toggle_market(mk: str):
    cur = st.session_state[K_TBL]
    st.session_state[K_TBL] = [x for x in cur if x != mk] if mk in cur else cur + [mk]


def safe_div(a, b):
    return a / b * 100 if b else 0.0


# ------------------------------------------------------------------
# header + slicers
# ------------------------------------------------------------------
st.markdown('<div class="glass title-card"><h1>Revenue & Profit Overview</h1>'
            '<span>Snapshot of total revenue, profit and profit margin across markets and regions - '
            'filter with the slicers or click any bar / market to explore.</span></div>',
            unsafe_allow_html=True)
st.write("")
kpi_slot = st.container()          # KPI cards are drawn here (below heading) once filters are known
st.write("")
s1, s2, s3 = st.columns(3)
with s1:
    f_status = st.multiselect("Order_Status", sorted(df["order_status"].unique()), placeholder="All")
with s2:
    f_market = st.multiselect("Market", sorted(df["market"].unique()), placeholder="All")
with s3:
    f_region = st.multiselect("Order_Region", sorted(df["order_region"].unique()), placeholder="All")

base = df
if f_status:
    base = base[base["order_status"].isin(f_status)]
if f_market:
    base = base[base["market"].isin(f_market)]
if f_region:
    base = base[base["order_region"].isin(f_region)]

if base.empty:
    st.warning("No data for the selected slicers.")
    st.stop()

tbl_base = base.groupby("market").agg(rev=("revenue", "sum"), prf=("profit", "sum"))
tbl_base["m"] = tbl_base["prf"] / tbl_base["rev"]
table_order = list(tbl_base.sort_values("m", ascending=False).index)

# ------------------------------------------------------------------
# cross-filter selections (Power BI behaviour)
# ------------------------------------------------------------------
sel_regions = list(dict.fromkeys(chart_points(K_REG, "y")))
sel_markets = list(dict.fromkeys(chart_points(K_MKT, "x") + st.session_state[K_TBL]))

d_all = base
if sel_regions:
    d_all = d_all[d_all["order_region"].isin(sel_regions)]
if sel_markets:
    d_all = d_all[d_all["market"].isin(sel_markets)]
d_for_region = base[base["market"].isin(sel_markets)] if sel_markets else base
d_for_market = base[base["order_region"].isin(sel_regions)] if sel_regions else base

rev, prf = d_all["revenue"].sum(), d_all["profit"].sum()
margin = safe_div(prf, rev)

# ------------------------------------------------------------------
# KPI cards (rendered in kpi_slot, right under the heading)
# ------------------------------------------------------------------
with kpi_slot:
    c1, c2, c3 = st.columns(3)
    for col, cls, val, lbl in [(c1, "rev", fmt_money(rev), "Total Revenue"),
                               (c2, "prof", fmt_money(prf), "Total Profit"),
                               (c3, "marg", f"{margin:.2f}%", "Profit Margin (%)")]:
        col.markdown(f'<div class="glass kpi {cls}"><div class="val">{val}</div>'
                     f'<div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

if sel_regions or sel_markets:
    chips = "".join(f'<span class="chip">Region: {r}</span>' for r in sel_regions) + \
            "".join(f'<span class="chip">Market: {m}</span>' for m in sel_markets)
    a, b = st.columns([5, 1])
    a.markdown(f'<div style="margin-top:10px">{chips}</div>', unsafe_allow_html=True)
    b.button("✖ Clear selections", on_click=clear_selections, **_BTN_FULL)
st.write("")


def style_fig(fig, height):
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#f1f1ff"), margin=dict(l=10, r=40, t=10, b=10),
                      dragmode=False, legend=dict(orientation="h", y=1.08, x=0))
    fig.update_xaxes(gridcolor="rgba(255,255,255,.08)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,.08)", zeroline=False)
    fig.update_traces(selected=dict(marker=dict(opacity=1)),
                      unselected=dict(marker=dict(opacity=.3)))
    return fig


def idx_of(names, picked):
    return [i for i, n in enumerate(names) if n in picked] or None


# ------------------------------------------------------------------
# CARD 1 : Profit contribution by region  (full width)
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Profit Contribution by Region</div>', unsafe_allow_html=True)
    order_reg = list(base.groupby("order_region")["profit"].sum().sort_values().index)
    reg = d_for_region.groupby("order_region")["profit"].sum().reindex(order_reg).dropna()
    reg = reg[reg != 0]
    fig1 = go.Figure(go.Bar(
        x=reg.values, y=reg.index, orientation="h",
        marker=dict(color=PURPLE, line=dict(color="rgba(255,255,255,.5)", width=1)),
        text=[f"{CURRENCY} {v / 1e6:.2f}M" for v in reg.values],
        textposition="outside", cliponaxis=False,
        hovertemplate="%{y}<br>Profit: " + CURRENCY + "%{x:,.0f}<extra></extra>",
        selectedpoints=idx_of(list(reg.index), sel_regions),
    ))
    style_fig(fig1, 640)
    fig1.update_xaxes(tickprefix=CURRENCY + " ")
    fig1.update_yaxes(automargin=True)
    st.plotly_chart(fig1, key=K_REG, on_select="rerun",
                    selection_mode="points", config=CHART_CFG, **_CHART_FULL)

st.write("")

# ------------------------------------------------------------------
# CARD 2 : Revenue v/s Profit by market  (full width)
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Revenue v/s Profit by Market</div>', unsafe_allow_html=True)
    m = d_for_market.groupby("market").agg(total_revenue=("revenue", "sum"),
                                           total_profit=("profit", "sum"))
    m = m.reindex(list(tbl_base.sort_values("rev", ascending=False).index)).dropna()
    m = m[m["total_revenue"] != 0]
    sp = idx_of(list(m.index), sel_markets)
    fig2 = go.Figure()
    fig2.add_bar(x=m.index, y=m["total_revenue"], name="Total Revenue", selectedpoints=sp,
                 marker=dict(color=GREEN, line=dict(color="rgba(255,255,255,.5)", width=1)),
                 text=[f"{CURRENCY} {v / 1e6:.1f}M" for v in m["total_revenue"]], textposition="outside")
    fig2.add_bar(x=m.index, y=m["total_profit"], name="Total Profit", selectedpoints=sp,
                 marker=dict(color=PURPLE, line=dict(color="rgba(255,255,255,.5)", width=1)),
                 text=[f"{CURRENCY} {v / 1e6:.1f}M" for v in m["total_profit"]], textposition="outside")
    fig2.update_layout(barmode="group", bargap=.3)
    style_fig(fig2, 460)
    fig2.update_yaxes(tickprefix=CURRENCY + " ")
    st.plotly_chart(fig2, key=K_MKT, on_select="rerun",
                    selection_mode="points", config=CHART_CFG, **_CHART_FULL)

st.write("")

# ------------------------------------------------------------------
# CARD 3 : Market-wise revenue table  (glass, click a market to filter)
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Market-wise Revenue</div>', unsafe_allow_html=True)
    g = d_for_market.groupby("market").agg(rv=("revenue", "sum"), pf=("profit", "sum")).reindex(table_order).fillna(0)
    W = [1.3, 1.6, 1.6, 1.2]
    hdr = st.columns(W, vertical_alignment="center")
    for col, txt, left in zip(hdr, ["market", "Total Revenue", "Total profit", "Profit Margin (%)"],
                              [True, False, False, False]):
        col.markdown(f'<div class="th {"l" if left else ""}">{txt}</div>', unsafe_allow_html=True)
    for mk in table_order:
        r = st.columns(W, vertical_alignment="center")
        is_sel = mk in sel_markets
        sel_cls = "sel" if is_sel else ""
        r[0].button(mk, key=f"row_{mk}", on_click=toggle_market, args=(mk,), **_BTN_FULL,
                    type="primary" if is_sel else "secondary")
        r[1].markdown(f'<div class="td {sel_cls}">{CURRENCY} {g.loc[mk, "rv"]:,.2f}</div>', unsafe_allow_html=True)
        r[2].markdown(f'<div class="td {sel_cls}">{CURRENCY} {g.loc[mk, "pf"]:,.2f}</div>', unsafe_allow_html=True)
        r[3].markdown(f'<div class="td {sel_cls}">{safe_div(g.loc[mk, "pf"], g.loc[mk, "rv"]):.2f}%</div>',
                      unsafe_allow_html=True)