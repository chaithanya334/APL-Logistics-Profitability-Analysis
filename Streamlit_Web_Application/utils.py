"""Shared helpers for every page: data loading, glass CSS, formatting."""
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
CURRENCY = "₹"

# The CSV has NO header row, so column names are assigned by position.
COLUMNS = [
    "type", "days_for_shipping_real", "days_for_shipment_scheduled",
    "benefit_per_order", "sales_per_customer", "delivery_status",
    "late_delivery_risk", "category_id", "category_name", "customer_city",
    "customer_country", "customer_fname", "customer_id", "customer_lname",
    "customer_segment", "customer_state", "customer_street", "customer_zipcode",
    "department_id", "department_name", "latitude", "longitude", "market",
    "order_city", "order_country", "order_customer_id", "order_item_discount",
    "order_item_discount_rate", "order_item_product_price",
    "order_item_profit_ratio", "order_item_quantity", "sales",
    "order_item_total", "order_profit_per_order", "order_region", "order_state",
    "order_status", "product_name", "product_price", "shipping_mode",
    "extra_1", "extra_2", "discount_band",
]


def find_data_file():
    """Looks for the Logistics CSV in: project root, data/, assets/, dataset/.
    Matches any .csv whose name contains 'logistic' or starts with 'dbo' (case-insensitive)."""
    for folder in (ROOT / "data", ROOT, ROOT / "assets", ROOT / "dataset"):
        if folder.is_dir():
            for p in sorted(folder.glob("*.csv")):
                n = p.name.lower()
                if "logistic" in n or n.startswith("dbo"):
                    return p
    return None


def _prepare(df: pd.DataFrame) -> pd.DataFrame:
    for c in ("category_name", "product_name"):          # tidy double spaces, e.g. "As Seen on  TV!"
        df[c] = df[c].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
    df["customer_name"] = df["customer_fname"].astype(str) + " " + df["customer_lname"].astype(str)
    df["customer_label"] = df["customer_name"] + " (" + df["customer_id"].astype(str) + ")"   # e.g. Betty Spears (2641)
    # Power BI measures used on page 1
    df["revenue"] = df["sales"]                  # Total Revenue = SUM(sales)
    df["profit"] = df["order_profit_per_order"]  # Total Profit  = SUM(order_profit_per_order)
    return df


def _read(src) -> pd.DataFrame:
    """Works for a path or an uploaded file; handles files with OR without a header row."""
    df = pd.read_csv(src, header=None, names=COLUMNS, encoding="utf-8-sig")
    if str(df.iloc[0]["sales"]).strip().lower() in ("sales", "nan"):   # header row was present
        df = df.iloc[1:].reset_index(drop=True)
    num = ["days_for_shipping_real", "days_for_shipment_scheduled", "benefit_per_order",
           "sales_per_customer", "late_delivery_risk", "order_item_discount",
           "order_item_discount_rate", "order_item_quantity", "sales",
           "order_item_total", "order_profit_per_order"]
    df[num] = df[num].apply(pd.to_numeric, errors="coerce")
    return _prepare(df)


@st.cache_resource(show_spinner="Loading data...")
def _load_path(path: str) -> pd.DataFrame:
    return _read(path)


@st.cache_resource(show_spinner="Loading data...")
def _load_upload(raw: bytes) -> pd.DataFrame:
    import io
    return _read(io.BytesIO(raw))


def get_data() -> pd.DataFrame:
    """Use this in every page:  df = get_data()"""
    p = find_data_file()
    if p is not None:
        return _load_path(str(p))
    st.error(f"Logistics CSV not found. Put it inside: {ROOT / 'data'}  "
             "(name must contain 'logistics', e.g. dbo_logistics.csv) - or upload it below.")
    up = st.file_uploader("Upload dbo_logistics.csv", type="csv")
    if up is None:
        st.stop()
    return _load_upload(up.getvalue())


def points_of(widget_key: str, field: str) -> list:
    """Values of `field` from the points selected in a plotly chart widget."""
    try:
        return [p[field] for p in st.session_state[widget_key]["selection"]["points"] if field in p]
    except Exception:
        return []


def sync_selection(store_key: str, extractor) -> None:
    """Keep the user's chart selection in session_state.
    Streamlit sends an EMPTY selection for a chart whenever its data is redrawn (e.g. after you click
    another chart), so empty values are ignored - a selection is replaced by a new click or removed
    with the 'Clear selections' button."""
    cur = list(dict.fromkeys(extractor()))
    if cur:
        st.session_state[store_key] = cur
    else:
        st.session_state.setdefault(store_key, [])


def remember(store_key: str, extractor):
    """Kept for older page files (pages that import `remember`). Same as sync_selection, as a callback."""
    def _cb():
        sync_selection(store_key, extractor)
    return _cb


class LinkedSelection:
    """Power BI-style cross-filtering for a page.

    * Only ONE visual is the "source" at a time - clicking another visual replaces it.
    * The source visual is never redrawn by its own click, so click / click-again (deselect) /
      shift+click (multi-select) work natively.
    * Every other visual restarts fresh (new widget key) so it shows no stale highlight.
    """

    def __init__(self, prefix: str, charts):
        self.p, self.charts, self.S = prefix, list(charts), st.session_state
        self.S.setdefault(f"{prefix}_src", None)
        self.S.setdefault(f"{prefix}_sel", [])
        for c in self.charts:
            self.S.setdefault(f"{prefix}_n_{c}", 0)

    @property
    def src(self):
        return self.S[f"{self.p}_src"]

    @property
    def sel(self) -> list:
        return self.S[f"{self.p}_sel"]

    def key(self, chart: str) -> str:
        """Widget key of a chart - pass it as key= to st.plotly_chart."""
        return f"{self.p}_{chart}_{self.S[f'{self.p}_n_{chart}']}"

    def selected(self, chart: str) -> list:
        """Values selected in `chart` (empty if another visual is the source)."""
        return self.sel if self.src == chart else []

    def set_source(self, chart, vals):
        vals = list(dict.fromkeys(vals))
        self.S[f"{self.p}_src"], self.S[f"{self.p}_sel"] = (chart if vals else None), vals
        for c in self.charts:
            if c != chart:
                self.S[f"{self.p}_n_{c}"] += 1

    def on_select(self, chart: str, extractor):
        """Pass as on_select= to st.plotly_chart. extractor(widget_key) -> list of selected values."""
        def _cb():
            self.set_source(chart, extractor(self.key(chart)))
        return _cb

    def clear(self):
        self.S[f"{self.p}_src"], self.S[f"{self.p}_sel"] = None, []
        for c in self.charts:
            self.S[f"{self.p}_n_{c}"] += 1


def fmt_money(v: float) -> str:
    if abs(v) >= 1e6:
        return f"{CURRENCY} {v / 1e6:,.2f}M"
    if abs(v) >= 1e3:
        return f"{CURRENCY} {v / 1e3:,.2f}K"
    return f"{CURRENCY} {v:,.2f}"


def apply_glass() -> None:
    """Glassmorphism theme + hides the sidebar / sidebar nav completely."""
    st.markdown(
        """
<style>
/* ---- no sidebar ---- */
[data-testid="stSidebar"], [data-testid="stSidebarNav"],
[data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapseButton"] { display: none !important; }

/* ---- background ---- */
.stApp {
    background: radial-gradient(circle at 15% 20%, #7f5af0 0%, transparent 40%),
                radial-gradient(circle at 85% 15%, #2cb67d 0%, transparent 35%),
                radial-gradient(circle at 70% 90%, #ff6ac1 0%, transparent 40%),
                linear-gradient(135deg, #0f0c29, #1b1840 50%, #24243e);
    background-attachment: fixed;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.2rem; max-width: 1500px; }
html, body, label, p, .stMarkdown { color: #f1f1ff; }

/* ---- glass ---- */
.glass, div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,.08) !important;
    backdrop-filter: blur(16px) saturate(160%);
    -webkit-backdrop-filter: blur(16px) saturate(160%);
    border: 1px solid rgba(255,255,255,.22) !important;
    border-radius: 20px !important;
    box-shadow: 0 8px 32px rgba(0,0,0,.35);
}
/* nested bordered containers should not stack glass layers */
div[data-testid="stVerticalBlockBorderWrapper"] div[data-testid="stVerticalBlockBorderWrapper"] {
    background: transparent !important; backdrop-filter: none; box-shadow: none; border: none !important;
}

.title-card { padding: 20px 26px; }
.title-card h1 { margin: 0; font-size: 1.9rem; font-style: italic; font-weight: 800;
    background: linear-gradient(90deg,#fff,#c7b8ff); -webkit-background-clip: text;
    -webkit-text-fill-color: transparent; }
.title-card span { font-size: .8rem; opacity: .7; }

.kpi { padding: 18px 22px; transition: transform .25s, box-shadow .25s; }
.kpi:hover { transform: translateY(-4px); box-shadow: 0 14px 40px rgba(127,90,240,.45); }
.kpi .val { font-size: 2rem; font-weight: 800; }
.kpi .lbl { font-size: .78rem; opacity: .75; text-transform: uppercase; letter-spacing: 1.5px; }
.kpi.rev .val { color: #7CFFB2; } .kpi.prof .val { color: #D6A8FF; } .kpi.marg .val { color: #FFD479; }

/* slicers */
div[data-baseweb="select"] > div {
    background: rgba(255,255,255,.10) !important;
    border: 1px solid rgba(255,255,255,.25) !important; border-radius: 12px !important;
}
span[data-baseweb="tag"] { background: rgba(127,90,240,.65) !important; }
.stMultiSelect label p { font-style: italic; font-weight: 600; }

.sec-title { text-align: center; font-weight: 700; font-size: 1.02rem; margin-bottom: 2px; }
.hint { text-align: center; font-size: .72rem; opacity: .55; }

/* insight banner */
.insight { padding: 14px 20px; }
.pill { display: inline-block; margin: 4px 8px 4px 0; padding: 6px 14px; border-radius: 999px;
    background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.25); font-size: .85rem; }
.pill b { color: #FFD479; }
.chip { display: inline-block; margin-right: 6px; padding: 3px 12px; border-radius: 999px;
    background: rgba(127,90,240,.55); font-size: .8rem; }

/* buttons */
.stButton > button { background: rgba(255,255,255,.12); color: #fff; border-radius: 12px;
    border: 1px solid rgba(255,255,255,.3); }
.stButton > button:hover { background: rgba(127,90,240,.55); border-color: #fff; }
</style>
""",
        unsafe_allow_html=True,
    )
    extra = ROOT / "assets" / "dashboard.css"      # your own CSS, applied on top
    if extra.exists():
        st.markdown(f"<style>{extra.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)