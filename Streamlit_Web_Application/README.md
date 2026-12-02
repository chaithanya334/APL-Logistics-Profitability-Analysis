# Customer, Product, and Profitability Performance Analysis in Supply Chain Operations – APL Logistics

An end-to-end data analytics project that analyzes customer performance, product profitability, revenue, discounts, and profit margins using Python, SQL Server, Power BI, and Streamlit.

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [Dataset](#2-dataset)
3. [Tools and Technologies](#3-tools-and-technologies)
4. [Project Approach](#4-project-approach)
5. [Dashboard Modules](#5-dashboard-modules)
6. [KPI and Measure Definitions](#6-kpi-and-measure-definitions)
7. [Key Business Insights](#7-key-business-insights)
8. [Project Structure](#8-project-structure)
9. [ Dashboard Access](#9-dashboard-access)
10. [How to Run the Project](#10-how-to-run-the-project)
11. [Troubleshooting](#11-troubleshooting)
12. [Assumptions and Limitations](#12-assumptions-and-limitations)
13. [Project Outcome](#project-outcome)
14. [Author](#author)

## 1. Problem Statement

In supply chain operations, high revenue does not necessarily translate into high profitability. Discounts, product costs, and differences in customer purchasing patterns can significantly affect overall profit margins.

The objective of this project is to analyze APL Logistics' sales and profitability data to identify high-value customers, profitable and underperforming products, market-level performance, and the impact of discounts on profitability.

The project aims to provide meaningful business insights that support better pricing decisions, customer strategies, and profitability management.

## 2. Dataset

- **Raw dataset:** `APL_Logistics.csv`, the APL Logistics project dataset provided for this analysis.
- **SQL Server table:** `dbo.Logistics` in the database `APL_Logistics_Analytics`.
- **Streamlit data file:** `dbo_logistics.csv`, an export of the `dbo.Logistics` table. It has **no header row**; the application assigns the 43 column names by position (see `utils.py`).
- **Size:** 180,519 records and 43 columns.
- **Coverage:** 20,652 customers, 50 product categories, 118 products, 5 markets, and 23 order regions.
- **Format:** CSV

### Key Columns

| Column | Description |
|---|---|
| `sales` | Gross sales revenue |
| `order_item_total` | Net order amount (after discount) |
| `order_item_discount` | Discount applied to an order item |
| `order_item_discount_rate` | Discount percentage |
| `discount_band` | Discount range of the order item (0-5%, 5-10%, 10-15%, 15-20%, 20-25%) |
| `order_profit_per_order` | Profit generated per order item |
| `order_item_profit_ratio` | Profit ratio of an order item (used for Category Margin) |
| `order_item_quantity` | Quantity of products sold |
| `customer_id` | Customer identifier |
| `customer_fname`, `customer_lname` | Customer name (combined into `customer_name`) |
| `customer_segment` | Customer segment (Consumer, Corporate, Home Office) |
| `product_name` | Product name |
| `category_name` | Product category |
| `market` | Sales market (Africa, Europe, LATAM, Pacific Asia, USCA) |
| `order_region` | Geographical order region |
| `order_status` | Order status |

## 3. Tools and Technologies

- **Python:** Data cleaning, exploratory data analysis, validation, and calculations.
- **Pandas:** Data manipulation and analysis.
- **SQL Server:** Data storage, cleaning, querying, aggregation, and analytical views.
- **Power BI:** Interactive dashboards, data modeling, DAX measures, and business reporting.
- **Streamlit:** Interactive multi-page web application with glassmorphism styling and click-to-filter dashboards.
- **Plotly:** Interactive charts and visualizations.
- **Excel:** Supporting data inspection and documentation.

## 4. Project Approach

The project was completed through the following stages:

1. **Data Understanding:** Examined the dataset structure, columns, data types, and business requirements.
2. **Data Cleaning:** Prepared the dataset by handling data quality issues and validating important fields using Python and SQL.
3. **Database Development:** Imported and organized the prepared data in SQL Server and created analytical queries and views.
4. **Exploratory Data Analysis:** Analyzed revenue, profit, discounts, customer performance, product performance, and market trends.
5. **KPI Development:** Defined business measures such as Total Revenue, Total Profit, Profit Margin, Customer Value Index, Category Margin, and Discount Impact Ratio.
6. **Power BI Development:** Created interactive dashboards using DAX measures, visualizations, and slicers.
7. **Streamlit Development:** Rebuilt the four Power BI report pages as a web application using the SQL Server data, with slicers, cross-chart filtering, and a glassmorphism design.
8. **Validation:** Compared important calculations and aggregated results across SQL Server, Power BI, and Streamlit to maintain consistency.

## 5. Dashboard Modules

The project contains four major analytical modules, available in both Power BI and Streamlit.

### 1. Revenue and Profit Overview
- **Slicers:** Order_Status, Market, Order_Region
- **KPIs:** Total Revenue, Total Profit, Profit Margin
- **Visuals:** Profit contribution by region, revenue vs. profit by market, market-wise revenue table

### 2. Customer Value Dashboard
- **Slicers:** market, customer_segment
- **KPIs:** Customer Value Index, Total Profit
- **Visuals:** Top 10 customers by profit, bottom 10 customers by profit, customer segment profit contribution (donut)

### 3. Product and Category Performance
- **Slicers:** category_name, market, product_name
- **KPIs:** Category Margin %, Product Profit Margin %, Total Quantity Sold
- **Visuals:** Category profit margin by market (heatmap matrix), quantity sold by category, top 10 products by profit

### 4. Discount Impact Analysis
- **Slicers:** Product_Name, Category_Name, Market
- **KPIs:** Discount Impact Ratio, No Discount Profit, Total Discount, Scenario Profit
- **Visuals:** Discount rate vs. profit margin by market (bubble chart), profit margin by discount band, actual vs. simulated profit by category

### Streamlit Application Features
- Four pages with the same layout as the Power BI report: heading, KPI cards, slicers, charts.
- **Cross-filtering like Power BI:** click a bar, bubble, or donut slice and the other visuals and KPI cards filter to that selection. Click again to deselect, Shift+click to select several, and use **Clear selections** to reset. Changing a slicer also clears chart selections.
- Scrollable glass-style heatmap (page 3) and scrollable category chart (page 4).
- Glassmorphism design: frosted panels, KPI cards, and transparent charts. The sidebar is hidden.
- Optional `assets/dashboard.css` for extra styling on top of the built-in theme.

## 6. KPI and Measure Definitions

| Measure | Definition | Value (all data) |
|---|---|---|
| Total Revenue | `SUM(sales)` (gross sales) | ₹36.78M |
| Total Profit | `SUM(order_profit_per_order)` | ₹3.97M |
| Profit Margin % | Total Profit ÷ Total Revenue | 10.78% |
| Customer Value Index | Total Profit ÷ number of distinct customers | ₹192.08 |
| Category Margin % | `AVG(order_item_profit_ratio)` | 12.06% |
| Product Profit Margin % | Total Profit ÷ `SUM(order_item_total)` | 12.00% |
| Total Quantity Sold | `SUM(order_item_quantity)` | 384K |
| Total Discount | `SUM(order_item_discount)` | ₹3.73M |
| No Discount Profit | Total Profit + Total Discount | ₹7.70M |
| Discount Impact Ratio | Total Discount ÷ No Discount Profit | 48.46% |
| Scenario Profit | No Discount Profit − (Total Revenue × Discount Scenario Rate) | ₹4.02M |

Notes:
- **Discount Scenario Rate** is a parameter, set to **10%** in this project. In Streamlit it is the constant `SCENARIO_RATE` at the top of `pages/4_Discount_Impact_Analysis.py`.
- **Discount Rate** in the bubble chart (page 4) is each market's share of the total discount.
- **Top / Bottom 10 customers** are ranked by total profit per customer (Top N filter on Total Profit).

## 7. Key Business Insights

The following findings are based on the validated dataset-level calculations:

1. **Revenue and Profitability:** The dataset generated total gross revenue of approximately ₹36.78 million and total profit of approximately ₹3.97 million.
2. **Profit Margin:** The overall profit margin on gross sales was approximately 10.78% (12.00% on net order amount), highlighting the importance of evaluating profitability alongside revenue.
3. **Discount Impact:** Total discounts amounted to approximately ₹3.73 million, about 10.1% of gross sales. They equal 48.46% of the ₹7.70 million profit that would have been earned without discounts, so discounts remove close to half of the potential profit.
4. **Discount Bands:** Profit margin falls as the discount band rises, from 11.74% for 0-5% discounts to 9.39% for 20-25% discounts.
5. **Market Performance:** USCA recorded the highest gross-sales-based profit margin at approximately 11.14%, while Pacific Asia recorded the lowest at approximately 10.37%. Europe and LATAM contribute the most revenue and profit.
6. **Regional Profit:** Western Europe (about ₹0.63M) and Central America (about ₹0.62M) are the largest profit contributors among the 23 regions.
7. **Customer Value:** The Customer Value Index is ₹192.08 profit per customer. The top customer (Betty Spears, ID 2641) earned about ₹2.44K profit, while the lowest (Mary Clark, ID 1428) generated a loss of about ₹3.87K. About 4,067 of 20,652 customers (roughly 20%) have negative total profit.
8. **Customer Segments:** Consumer contributes 52.27% of profit, Corporate 30.32%, and Home Office 17.42%.
9. **Products and Categories:** Volume does not equal profit. Cleats sells the most units (about 74K) but earns about ₹0.49M, while Fishing earns the highest category profit (about ₹0.76M) on only about 17K units, driven by a single product (Field & Stream Sportsman 16 Gun Fire Safe).
10. **Loss-Making Orders:** About 33,800 order lines (roughly 18.7%) have negative profit.

### Suggested Actions
- Review and cap discounts above 15%, where margins are the weakest.
- Investigate the bottom-10 loss-making customers and the categories or markets where margins are negative.
- Use market-specific pricing strategies, since margins vary across markets.

## 8. Project Structure

Adjust the folder names to match your repository.

```text
APL_Logistics_Profitability_Analysis/
├── 1_SQL_Server/                    # SQL scripts, queries, analytical views
├── 2_Python_Analysis/               # Data cleaning and EDA notebooks / scripts
├── 3_Power_BI/
│   └── APL_Logistics_Profitability.pbix
├── 4_Streamlit_Web_Application/
│   ├── app.py                       # Home / front page
│   ├── utils.py                     # Data loading, glass styling, helpers
│   ├── requirements.txt
│   ├── .streamlit/config.toml       # Theme settings
│   ├── assets/dashboard.css         # Optional extra CSS
│   ├── data/dbo_logistics.csv       # Export of dbo.Logistics
│   └── pages/
│       ├── 1_Revenue_Profit_Overview.py
│       ├── 2_Customer_Value_Dashboard.py
│       ├── 3_Product_Category_Performance.py
│       └── 4_Discount_Impact_Analysis.py
├── 5_Dataset/                       # Raw dataset (APL_Logistics.csv)
├── 6_Documentation/
│   └── Dashboard_Screenshots/
└── README.md
```

### Dashboard Modules
- Revenue and Profit Overview
- Customer Value Dashboard
- Product and Category Performance
- Discount Impact Analysis

## 9.Dashboard Access

### Live Links
- **GitHub Repository:** [APL-Logistics-Profitability-Analysis](https://github.com/chaithanya334/APL-Logistics-Profitability-Analysis/tree/main)
- **Live App:** [Open the Streamlit dashboard](https://apl-logistics-profitability-analysis-chpmunrthzuznjyrlpqtmf.streamlit.app/)


## 10. How to Run the Project

### Prerequisites

Install the following software:

- Python 3.10 or a compatible supported version
- Microsoft SQL Server
- SQL Server Management Studio (SSMS)
- Power BI Desktop
- Visual Studio Code (recommended)

### Step 1: Set Up the SQL Server Database

1. Open SQL Server Management Studio.
2. Connect to your SQL Server instance using Windows Authentication.
3. Create or select the database `APL_Logistics_Analytics`.
4. Execute the SQL scripts available in the `APL_Logistics_SQL_Analysis.sql` folder.
5. Verify that the prepared `dbo.Logistics` table is available.
6. Export the table (or the raw dataset) as `dbo_logistics.csv` for the Streamlit application, if you do not already have the file.

### Step 2: Set Up the Python Environment

Open the `4_Streamlit_Web_Application` folder in Visual Studio Code and run:

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file contains:

```text
streamlit>=1.50
plotly>=5.20
pandas>=2.0
```

### Step 3: Add the Data File

Place `dbo_logistics.csv` in the `data/` folder of the Streamlit application:

```text
4_Streamlit_Web_Application/data/dbo_logistics.csv
```

The application also finds the file if it is in the project root or in `assets/`, as long as its name contains "logistics" or starts with "dbo". If no file is found, the app shows an upload box instead.

*Optional:* to read directly from SQL Server instead of the CSV, install `pyodbc` and replace the loading code in `utils.py` with a `pandas.read_sql` query against `dbo.Logistics`.

### Step 4: Run the Streamlit Application

Navigate to the Streamlit application directory:

```bash
cd 4_Streamlit_Web_Application
```

Start the application:

```bash
python -m streamlit run app.py
```

The application will open in your default web browser. Use the page links on the home page to open the four dashboards.

### Step 5: Open the Power BI Dashboard

1. Open Power BI Desktop.
2. Open `APL_Logistics_Profitability.pbix` from the `3_Power_BI/` folder.
3. Configure the SQL Server connection if prompted.
4. Refresh the dataset to view the latest available data.

## 11. Troubleshooting

| Problem | Fix |
|---|---|
| `FileNotFoundError` for the CSV | Put `dbo_logistics.csv` in the `data/` folder, or upload it in the app. |
| `Fatal error in launcher: Unable to create process using ...venv\Scripts\python.exe` | The virtual environment was moved or copied from another folder. Delete the `venv` folder, create it again with `python -m venv venv`, reinstall the requirements, and run `python -m streamlit run app.py`. |
| `ImportError: cannot import name ... from 'utils'` | `utils.py` and the page files are from different versions. Use the matching `utils.py` that came with the pages. |
| Warning about deprecated keyword arguments in charts | Upgrade Streamlit with `python -m pip install -U streamlit`. |
| Chart clicks do not filter | Restart the app after updating files, and make sure the pages and `utils.py` are the latest versions. |

## 12. Assumptions and Limitations

- The dataset has no order-date column, so time-based trend analysis is not included.
- Different pages use different margin bases, as defined in the Power BI model: Profit Margin is based on gross sales, Product Profit Margin on net order amount, and Category Margin on the average profit ratio.
- The Discount Scenario Rate is a simulation assumption (10%) and can be changed in the code.
- The Streamlit application reads a CSV export of the SQL Server table, so it does not update automatically when the database changes.
- Customer names are built from first and last names, so two different customers can share a name. Customer IDs are shown next to the names to keep them unique.

## Project Outcome

This project demonstrates an end-to-end data analytics workflow, from data preparation and database management to business intelligence reporting and interactive web application development.

By combining Python, SQL Server, Power BI, and Streamlit, the solution provides a structured approach to understanding customer value, product performance, market profitability, and discount-related profit impact.

**The overall objective is to transform raw supply chain data into meaningful business insights that support data-driven decision-making and improved profitability management.**
