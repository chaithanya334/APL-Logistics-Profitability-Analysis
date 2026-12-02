"""Page 3 - Product & Category Performance (Power BI style cross-filtering)."""
import html
import inspect
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import plotly.graph_objects as go
import streamlit as st

from utils import CURRENCY, apply_glass, get_data, points_of, remember

st.set_page_config(page_title="Product & Category Performance", page_icon="🛍️",
                   layout="wide", initial_sidebar_state="collapsed")
apply_glass()

st.markdown("""
<style>
.title-card { text-align: left; }
.title-card span { display: block; margin-top: 6px; line-height: 1.5; }
.sec-title { text-align: left; padding-left: 6px; }

/* ---- scrollable glass heatmap ---- */
.hm-wrap { max-height: 560px; overflow: auto; border-radius: 14px;
    border: 1px solid rgba(255,255,255,.22); background: rgba(255,255,255,.05); }
.hm-wrap::-webkit-scrollbar { width: 10px; height: 10px; }
.hm-wrap::-webkit-scrollbar-thumb { background: rgba(255,255,255,.35); border-radius: 10px; }
.hm-wrap::-webkit-scrollbar-track { background: rgba(255,255,255,.06); }
table.hm { width: 100%; border-collapse: separate; border-spacing: 3px; font-size: .92rem; }
table.hm th { position: sticky; top: 0; z-index: 3; padding: 10px 12px; text-align: center;
    background: rgba(70,52,150,.97); color: #fff; border-radius: 8px; }
table.hm td { padding: 10px 12px; text-align: center; font-weight: 600; border-radius: 8px; }
table.hm th.first, table.hm td.first { position: sticky; left: 0; z-index: 2; text-align: left;
    background: rgba(34,28,76,.97); color: #fff; min-width: 190px; }
table.hm th.first { z-index: 4; }
table.hm td.empty { background: rgba(255,255,255,.07); color: rgba(255,255,255,.35); font-weight: 400; }
</style>
""", unsafe_allow_html=True)

PINK, PURPLE = "#EC6FB6", "#C77DFF"

# Works on old and new Streamlit versions (no deprecated keyword arguments)
_CHART_FULL = ({"width": "stretch"} if "width" in inspect.signature(st.plotly_chart).parameters
               else {"use_container_width": True})
_BTN_FULL = ({"width": "stretch"} if "width" in inspect.signature(st.button).parameters
             else {"use_container_width": True})
CHART_CFG = {"displayModeBar": False}

df = get_data()

# ------------------------------------------------------------------
# state helpers
# ------------------------------------------------------------------
st.session_state.setdefault("p3_reset_n", 0)
N = st.session_state["p3_reset_n"]
K_QTY, K_PROD = f"qty_chart_{N}", f"prod_chart_{N}"


def clear_selections():
    for k in ("p3_cat", "p3_prod"):
        st.session_state[k] = []
    st.session_state["p3_reset_n"] += 1


def safe_div(a, b):
    return a / b * 100 if b else 0.0


def fmt_qty(v):
    if v >= 1e6:
        return f"{v / 1e6:,.2f}M"
    if v >= 1e5:
        return f"{v / 1e3:,.0f}K"
    if v >= 1e3:
        return f"{v / 1e3:,.2f}K"
    return f"{int(v)}"


def fmt_short(v):
    return f"{v / 1e3:.0f}K" if v >= 1e3 else f"{int(v)}"


# ------------------------------------------------------------------
# heading + KPI slot + slicers
# ------------------------------------------------------------------
st.markdown('<div class="glass title-card"><h1>Product & Category Performance</h1>'
            '<span>See which categories and products sell the most and earn the best margins. The heatmap shows '
            'category margin in every market, the column chart shows quantity sold by category and the bar chart '
            'lists the 10 most profitable products. Use the slicers, or click a category or product bar to filter '
            'every visual.</span></div>', unsafe_allow_html=True)
st.write("")
kpi_slot = st.container()
st.write("")
s1, s2, s3 = st.columns(3)
with s1:
    f_cat = st.multiselect("category_name", sorted(df["category_name"].unique()), placeholder="All")
with s2:
    f_mkt = st.multiselect("market", sorted(df["market"].unique()), placeholder="All")
with s3:
    f_prod = st.multiselect("product_name", sorted(df["product_name"].unique()), placeholder="All")

base = df
if f_cat:
    base = base[base["category_name"].isin(f_cat)]
if f_mkt:
    base = base[base["market"].isin(f_mkt)]
if f_prod:
    base = base[base["product_name"].isin(f_prod)]
if base.empty:
    st.warning("No data for the selected slicers.")
    st.stop()

# ------------------------------------------------------------------
# cross-filtering
# ------------------------------------------------------------------
raw_cats = st.session_state.get("p3_cat", [])      # kept by the on_select callbacks
raw_prods = st.session_state.get("p3_prod", [])

shown_cats = set((base[base["product_name"].isin(raw_prods)] if raw_prods else base)["category_name"])
shown_prods = set((base[base["category_name"].isin(raw_cats)] if raw_cats else base)
                  .groupby("product_name")["profit"].sum().nlargest(10).index)
sel_cats = [c for c in raw_cats if c in shown_cats]
sel_prods = [p for p in raw_prods if p in shown_prods]

d_for_qty = base[base["product_name"].isin(sel_prods)] if sel_prods else base   # qty chart ignores its own clicks
d_for_top = base[base["category_name"].isin(sel_cats)] if sel_cats else base    # product chart ignores its own clicks
d_all = d_for_qty[d_for_qty["category_name"].isin(sel_cats)] if sel_cats else d_for_qty

# measures
category_margin = d_all["order_item_profit_ratio"].mean() * 100          # Category Margin % = AVG(profit ratio)
product_margin = safe_div(d_all["profit"].sum(), d_all["order_item_total"].sum())   # Product Profit Margin %
total_qty = d_all["order_item_quantity"].sum()                            # Total Quantity Sold

with kpi_slot:
    k1, k2, k3 = st.columns(3)
    for col, cls, val, lbl in [(k1, "marg", f"{category_margin:.2f}%", "Category Margin %"),
                               (k2, "prof", f"{product_margin:.2f}%", "Product Profit Margin %"),
                               (k3, "rev", fmt_qty(total_qty), "Total Quantity Sold")]:
        col.markdown(f'<div class="glass kpi {cls}"><div class="val">{val}</div>'
                     f'<div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

if sel_cats or sel_prods:
    chips = "".join(f'<span class="chip">Category: {html.escape(c)}</span>' for c in sel_cats) + \
            "".join(f'<span class="chip">Product: {html.escape(p)}</span>' for p in sel_prods)
    a, b = st.columns([5, 1])
    a.markdown(f'<div style="margin-top:10px">{chips}</div>', unsafe_allow_html=True)
    b.button("✖ Clear selections", on_click=clear_selections, **_BTN_FULL)
st.write("")


def style_fig(fig, height):
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#f1f1ff"), margin=dict(l=10, r=60, t=20, b=10), dragmode=False)
    fig.update_xaxes(gridcolor="rgba(255,255,255,.08)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,.08)", zeroline=False)
    fig.update_traces(selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=.3)))
    return fig


def idx_of(names, picked):
    return [i for i, n in enumerate(names) if n in picked] or None


# ------------------------------------------------------------------
# CARD 1 : Category profit margin by market  (scrollable heatmap matrix)
# ------------------------------------------------------------------
LOW, MID, HIGH = (214, 48, 49), (242, 140, 125), (255, 255, 255)   # red -> normal red -> white


def heat_rgb(v, lo, mid, hi):
    def lerp(c1, c2, t):
        return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))
    if v <= mid:
        return lerp(LOW, MID, 0 if mid == lo else (v - lo) / (mid - lo))
    return lerp(MID, HIGH, 0 if hi == mid else (v - mid) / (hi - mid))


with st.container(border=True):
    st.markdown('<div class="sec-title">Category Profit Margin by Market</div>', unsafe_allow_html=True)
    mx = (d_all.groupby(["category_name", "market"])["order_item_profit_ratio"].mean() * 100).unstack()
    mx = mx.sort_index()
    vals = mx.stack()
    if vals.empty:
        st.info("No data for this selection.")
    else:
        lo, mid, hi = vals.min(), vals.median(), vals.max()
        head = '<th class="first">category_name</th>' + "".join(
            f"<th>{html.escape(str(c))}</th>" for c in mx.columns)
        rows = []
        for cat, r in mx.iterrows():
            cells = [f'<td class="first">{html.escape(str(cat))}</td>']
            for v in r:
                if v != v:      # NaN -> no sales for this category in this market
                    cells.append('<td class="empty">–</td>')
                else:
                    R, G, B = heat_rgb(v, lo, mid, hi)
                    txt = "#2b2140" if (0.299 * R + 0.587 * G + 0.114 * B) > 150 else "#ffffff"
                    cells.append(f'<td style="background:rgb({R},{G},{B});color:{txt}">{v:.2f}%</td>')
            rows.append("<tr>" + "".join(cells) + "</tr>")
        st.markdown(f'<div class="hm-wrap"><table class="hm"><thead><tr>{head}</tr></thead>'
                    f'<tbody>{"".join(rows)}</tbody></table></div>', unsafe_allow_html=True)

st.write("")

# ------------------------------------------------------------------
# CARD 2 : Quantity sold by category  (clustered column)
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Quantity Sold by Category</div>', unsafe_allow_html=True)
    q = d_for_qty.groupby("category_name")["order_item_quantity"].sum().sort_values(ascending=False)
    names = list(q.index)
    fig2 = go.Figure(go.Bar(
        x=names, y=q.values, name="Total Quantity Sold",
        marker=dict(color=PINK, line=dict(color="rgba(255,255,255,.5)", width=1)),
        text=[fmt_short(v) for v in q.values], textposition="outside", textfont=dict(size=11),
        cliponaxis=False,
        hovertemplate="%{x}<br>Total Quantity Sold: %{y:,}<extra></extra>",
        selectedpoints=idx_of(names, sel_cats)))
    style_fig(fig2, 520)
    fig2.update_xaxes(tickangle=-90, automargin=True, tickfont=dict(size=11))
    st.plotly_chart(fig2, key=K_QTY, on_select=remember("p3_cat", lambda: points_of(K_QTY, "x")), selection_mode="points",
                    config=CHART_CFG, **_CHART_FULL)

st.write("")

# ------------------------------------------------------------------
# CARD 3 : Top 10 products by profit  (clustered bar)
# ------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Top 10 Product by Profit</div>', unsafe_allow_html=True)
    t = d_for_top.groupby("product_name")["profit"].sum().nlargest(10).sort_values()
    pn = list(t.index)
    fig3 = go.Figure(go.Bar(
        x=t.values, y=pn, orientation="h", name="Total Profit",
        marker=dict(color=PURPLE, line=dict(color="rgba(255,255,255,.5)", width=1)),
        text=[f"{CURRENCY} {v / 1e6:.2f}M" for v in t.values], textposition="outside", cliponaxis=False,
        hovertemplate="%{y}<br>Total Profit: " + CURRENCY + "%{x:,.2f}<extra></extra>",
        selectedpoints=idx_of(pn, sel_prods)))
    style_fig(fig3, 480)
    fig3.update_xaxes(tickprefix=CURRENCY + " ")
    fig3.update_yaxes(automargin=True)
    st.plotly_chart(fig3, key=K_PROD, on_select=remember("p3_prod", lambda: points_of(K_PROD, "y")), selection_mode="points",
                    config=CHART_CFG, **_CHART_FULL)