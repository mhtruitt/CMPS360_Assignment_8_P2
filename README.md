# Bison Campus Store: Fall 2026 Sales Dashboard

An interactive dashboard built with **Python, Pandas, and Streamlit**. It reads a CSV of orders, calculates key business metrics, draws three charts, shows the underlying data, and lets the user filter by date, store, and category.

All data is **fictional**. It was generated for this class project and contains no real customer information.

## Files

| File | Purpose |
|---|---|
| `app.py` | The dashboard (Pandas calculations + Streamlit page) |
| `sales_data.csv` | The dataset: 160 orders, 9 columns |
| `requirements.txt` | Packages to install |
| `generate_data.py` | Optional: recreates `sales_data.csv` (fixed random seed, so the file is identical each time) |

## Setup

You need Python 3.10 or newer (`python --version`).

```bash
python -m venv venv
# Windows:      venv\Scripts\activate
# macOS/Linux:  source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

Streamlit opens the dashboard in your browser (usually http://localhost:8501). If the `streamlit` command is not found, use `python -m streamlit run app.py`. Stop the server with Ctrl+C.

## What the dashboard includes

| Requirement | Where |
|---|---|
| Dataset with 10+ records and 5+ columns | `sales_data.csv` (160 rows, 9 columns) |
| 4+ KPIs | Six: total revenue, total profit, profit margin, orders, units sold, average order value |
| 2+ chart types | Line chart (weekly revenue), bar chart (revenue by category), donut chart (revenue share by store) |
| Table of the underlying data | "Order data" table at the bottom, with a CSV download button |
| Interactive filtering | Sidebar: order date range, store, and category |
| Meaningful title and labels | Page title, section headings, axis titles, tooltips, and a "Key insights" panel |

## Dataset

| Column | Meaning |
|---|---|
| `order_id` | Unique order number |
| `order_date` | Date of the order (2026-09-01 to 2026-11-30) |
| `store` | Main Campus, Online, or Student Union Kiosk |
| `category` | Textbooks, Apparel, Supplies, Electronics, or Snacks |
| `product` | Product name |
| `quantity` | Units in the order |
| `unit_price` | Selling price per unit ($) |
| `unit_cost` | Cost per unit ($) |
| `customer_type` | Student, Faculty/Staff, or Alumni/Guest |

Pandas adds three calculated columns when the file is loaded: `revenue` = quantity x unit price, `cost` = quantity x unit cost, and `profit` = revenue - cost.

## KPI definitions

- **Total revenue:** sum of `revenue`
- **Total profit:** sum of `profit`
- **Profit margin:** total profit / total revenue
- **Orders:** number of rows (each row is one order)
- **Units sold:** sum of `quantity`
- **Average order value:** total revenue / orders

All KPIs, charts, insights, and the table update when the filters change. If the filters match no orders, the dashboard shows a warning instead of an error.

## Troubleshooting

- **`ModuleNotFoundError: streamlit`:** activate your virtual environment and run `pip install -r requirements.txt`.
- **"Could not find sales_data.csv":** keep `app.py` and `sales_data.csv` in the same folder.
- **Charts look empty after changing filters:** check that at least one store and one category are selected.
