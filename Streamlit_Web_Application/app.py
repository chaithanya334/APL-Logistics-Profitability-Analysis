
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="APL Logistics | Profitability Analytics",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "assets" / "style.css"

# =====================================================
# HIDE SIDEBAR
# =====================================================

st.markdown("""
<style>
section[data-testid="stSidebar"],
div[data-testid="stSidebar"],
div[data-testid="stSidebarNav"],
button[data-testid="stSidebarCollapseButton"],
div[data-testid="collapsedControl"],
div[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
    width: 0 !important;
}
</style>
""", unsafe_allow_html=True) 


# =====================================================
# 2. LOAD CSS
# =====================================================

if not CSS_PATH.exists():
    st.error(f"CSS file not found: {CSS_PATH}")
    st.stop()

css = CSS_PATH.read_text(encoding="utf-8")


# =====================================================
# DASHBOARD PAGE CONNECTION
# =====================================================

dashboard_routes = {
    "revenue": "pages/1_Revenue_Profit_Overview.py",
    "customer": "pages/2_Customer_Value.py",
    "product": "pages/3_Product_Category.py",
    "discount": "pages/4_Discount_Analyzer.py"
}

selected_dashboard = st.query_params.get("dashboard")

if selected_dashboard in dashboard_routes:
    st.switch_page(dashboard_routes[selected_dashboard])


# =====================================================
# 3. HIDE STREAMLIT DEFAULT ELEMENTS
# =====================================================

st.markdown(
    """
    <style>
        [data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="stHeader"],
        #MainMenu,
        footer {
            display: none !important;
        }

        .block-container {
            padding: 0 !important;
            max-width: 100% !important;
        }

        iframe {
            border: none !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# =====================================================
# 4. COMPLETE HTML CONTENT
# =====================================================

html_content = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<style>
""" + css + """

html, body {
    margin: 0;
    padding: 0;
    width: 100%;
    min-height: 100%;
    overflow-x: hidden;
}

body {
    font-family: Arial, sans-serif;
    background: #17145b;
}

* {
    box-sizing: border-box;
}

</style>
</head>

<body>

<!-- =================================================
     TOP NAVIGATION
================================================== -->

<div class="top-nav">

    <div class="brand-section">

        <div class="brand-symbol">
            <svg viewBox="0 0 48 48">
                <path d="M7 39L22 7L29 7L43 39H32L25 21L17 39Z"
                      fill="currentColor"/>
                <path d="M7 39L17 39L23 27L18 27Z"
                      fill="#8be7ff"/>
            </svg>
        </div>

        <div class="brand-text">
            <div class="brand-name">APL LOGISTICS</div>
            <div class="brand-sub">INTELLIGENCE PLATFORM</div>
        </div>

    </div>

    <div class="nav-links">

        <div class="nav-link active">
            <span>⌂</span> HOME
        </div>

        <div class="nav-link">ANALYTICS</div>
        <div class="nav-link">INSIGHTS</div>

    </div>

    <div class="portal-status">
        <span class="status-dot"></span>
        ANALYTICS PORTAL
    </div>

</div>


<!-- =================================================
     HERO SECTION
================================================== -->

<section class="hero-section">

    <div class="hero-background-glow"></div>

    <div class="hero-content">

        <div class="hero-eyebrow">
            <span class="eyebrow-star">✦</span>
            GLOBAL SUPPLY CHAIN INTELLIGENCE
        </div>

        <div class="hero-title">

            APL LOGISTICS

            <div class="gradient-title">
                PROFITABILITY<br>
                ANALYTICS
            </div>

        </div>

        <p class="hero-description">
            Drive Growth with data<br>
            Uncover Insights,Optimize performance and Maximize Profitability
        </p>

        <div class="hero-button">
            EXPLORE ANALYTICS
            <span>➜</span>
        </div>

        <div class="hero-features">

            <div class="hero-feature">
                <span></span>
            </div>

            <div class="hero-feature">
                <span></span>
            </div>

            <div class="hero-feature">
                <span></span>
            </div>

            <div class="hero-feature">
                <span></span>
            </div>

        </div>

    </div>


    <!-- GLOBAL NETWORK VISUAL -->

    <div class="world-map-area">

        <div class="world-map">

            <div class="map-grid"></div>
            <div class="map-glow"></div>

            <div class="map-node node-one"></div>
            <div class="map-node node-two"></div>
            <div class="map-node node-three"></div>
            <div class="map-node node-four"></div>
            <div class="map-node node-five"></div>

            <div class="map-route route-one"></div>
            <div class="map-route route-two"></div>
            <div class="map-route route-three"></div>

            <div class="map-label label-one">EUROPE</div>
            <div class="map-label label-two">ASIA</div>
            <div class="map-label label-three">AMERICA</div>

            <div class="map-center-globe">
                <span>◎</span>
            </div>

        </div>


        <div class="logistics-scene">

            <div class="port-crane crane-one"></div>
            <div class="port-crane crane-two"></div>

            <div class="container-stack">
                <span></span>
                <span></span>
                <span></span>
                <span></span>
                <span></span>
                <span></span>
            </div>

            <div class="cargo-ship">
                <div class="ship-containers"></div>
                <div class="ship-body"></div>
            </div>

            <div class="water-reflection"></div>

        </div>

    </div>

    <div class="hero-bottom-line"></div>

</section>


<!-- =================================================
     DASHBOARD CARDS
     EACH CARD CONNECTS TO ITS STREAMLIT PAGE
================================================== -->

<section class="dashboard-grid">


    <!-- CARD 01: REVENUE & PROFIT -->

    <a href="/?dashboard=revenue"
   target="_blank"
   class="dashboard-card card-purple"
   style="
       display:block;
       text-decoration:none !important;
       color:inherit;
       cursor:pointer;
   ">

        <div class="dashboard-icon">

            <svg viewBox="0 0 48 48">
                <path d="M7 38V25h8v13M20 38V17h8v21M33 38V7h8v31"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="3"
                      stroke-linecap="round"/>

                <path d="M7 19l12-8 9 3L41 3"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="3"
                      stroke-linecap="round"/>
            </svg>

        </div>

        <div class="card-main">

            <h3>Revenue &amp; Profit Overview</h3>

            <p>
                Total revenue, profit and market performance
                at a glance.
            </p>

            <div class="explore-label">
                Explore <span>➜</span>
            </div>

        </div>

        <div class="mini-chart bar-chart">
            <span style="height:25%"></span>
            <span style="height:38%"></span>
            <span style="height:48%"></span>
            <span style="height:42%"></span>
            <span style="height:65%"></span>
            <span style="height:78%"></span>
            <span style="height:95%"></span>
        </div>

    </a>


    <!-- CARD 02: CUSTOMER VALUE -->
     <a href="/?dashboard=customer"
   target="_blank"
   class="dashboard-card card-blue"
   style="
       display:block;
       text-decoration:none !important;
       color:inherit;
       cursor:pointer;
   ">
    

        <div class="dashboard-icon">

            <svg viewBox="0 0 48 48">
                <circle cx="24" cy="15" r="8"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="3"/>

                <path d="M8 39c0-9 7-15 16-15s16 6 16 15"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="3"
                      stroke-linecap="round"/>
            </svg>

        </div>

        <div class="card-main">

            <h3>Customer Value Dashboard</h3>

            <p>
                Discover valuable customers and customer
                segment contribution.
            </p>

            <div class="explore-label">
                Explore <span>➜</span>
            </div>

        </div>

        <div class="donut-chart">
            <div class="donut-inner"></div>
        </div>

    </a>


    <!-- CARD 03: PRODUCT & CATEGORY -->

    <a href="/?dashboard=product"
   target="_blank"
   class="dashboard-card card-violet"
   style="
       display:block;
       text-decoration:none !important;
       color:inherit;
       cursor:pointer;
   ">

        <div class="dashboard-icon">

            <svg viewBox="0 0 48 48">
                <path d="M24 5L42 15v19L24 44 6 34V15L24 5Z"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="3"
                      stroke-linejoin="round"/>

                <path d="M6 15l18 11 18-11M24 26v18"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="3"/>
            </svg>

        </div>

        <div class="card-main">

            <h3>Product &amp; Category Performance</h3>

            <p>
                Track product profitability and category
                margin performance.
            </p>

            <div class="explore-label">
                Explore <span>➜</span>
            </div>

        </div>

        <div class="mini-chart bar-chart product-chart">
            <span style="height:30%"></span>
            <span style="height:50%"></span>
            <span style="height:42%"></span>
            <span style="height:68%"></span>
            <span style="height:82%"></span>
            <span style="height:100%"></span>
        </div>

    </a>


    <!-- CARD 04: DISCOUNT ANALYZER -->
     
    <a href="/?dashboard=discount"
   target="_blank"
   class="dashboard-card card-cyan"
   style="
       display:block;
       text-decoration:none !important;
       color:inherit;
       cursor:pointer;
   ">
    

        <div class="dashboard-icon percent-icon">
            %
        </div>

        <div class="card-main">

            <h3>Discount Impact Analyzer</h3>

            <p>
                Analyze discount impact and profitability
                under different scenarios.
            </p>

            <div class="explore-label">
                Explore <span>➜</span>
            </div>

        </div>

        <div class="line-chart">

            <svg viewBox="0 0 180 85"
                 preserveAspectRatio="none">

                <defs>
                    <linearGradient id="chartFill"
                                    x1="0" y1="0"
                                    x2="0" y2="1">

                        <stop offset="0%"
                              stop-color="#65d9ff"
                              stop-opacity=".45"/>

                        <stop offset="100%"
                              stop-color="#65d9ff"
                              stop-opacity="0"/>

                    </linearGradient>
                </defs>

                <path d="M0 75 C20 70 22 40 45 48
                         S70 65 90 32 S120 48 140 18
                         S165 22 180 5 L180 85 L0 85Z"
                      fill="url(#chartFill)"/>

                <path d="M0 75 C20 70 22 40 45 48
                         S70 65 90 32 S120 48 140 18
                         S165 22 180 5"
                      fill="none"
                      stroke="#8be7ff"
                      stroke-width="3"/>

            </svg>

        </div>

    </a>

</section>

</body>
</html>
"""

# =====================================================
# 5. RENDER HTML COMPONENT
# =====================================================

components.html(
    html_content,
    height=750,
    scrolling=False
)
