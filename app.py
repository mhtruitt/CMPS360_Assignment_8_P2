"""
Bison Campus Store: Fall 2026 Sales Dashboard

An interactive dashboard built with Python, Pandas, and Streamlit.
It reads sales_data.csv (fictional orders), turns the raw rows into
business metrics, and lets the user filter by date, store, and category.

Run it with:   streamlit run app.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA_FILE = Path(__file__).parent / "sales_data.csv"

# Must be the first Streamlit command in the script.
st.set_page_config(page_title="Bison Campus Store Dashboard", layout="wide")


# ---------------------------------------------------------------------------
# Data loading and calculations (Pandas)
# ---------------------------------------------------------------------------

@st.cache_data
def load_data(path):
    """Read the CSV and add the calculated columns (cached so it only runs once)."""
    df = pd.read_csv(path, parse_dates=["order_date"])

    # Keep text columns in a plain format that every chart library understands.
    for column in ["order_id", "store", "category", "product", "customer_type"]:
        df[column] = df[column].astype(object)

    # New columns calculated from the raw ones.
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["cost"] = df["quantity"] * df["unit_cost"]
    df["profit"] = df["revenue"] - df["cost"]
    return df


def apply_filters(df, start_date, end_date, stores, categories):
    """Keep only the rows that match the sidebar choices."""
    in_dates = (df["order_date"] >= pd.Timestamp(start_date)) & (
        df["order_date"] <= pd.Timestamp(end_date)
    )
    in_stores = df["store"].isin(stores)
    in_categories = df["category"].isin(categories)
    return df[in_dates & in_stores & in_categories]


def compute_kpis(df):
    """Calculate the key performance indicators for the filtered data."""
    total_revenue = df["revenue"].sum()
    total_profit = df["profit"].sum()
    orders = len(df)
    return {
        "total_revenue": total_revenue,
        "total_profit": total_profit,
        "profit_margin": total_profit / total_revenue * 100 if total_revenue else 0.0,
        "orders": orders,
        "units_sold": int(df["quantity"].sum()),
        "avg_order_value": total_revenue / orders if orders else 0.0,
    }


def summarize_by_category(df):
    """Revenue, profit, and profit margin for each product category."""
    summary = (
        df.groupby("category")
        .agg(revenue=("revenue", "sum"), profit=("profit", "sum"), units=("quantity", "sum"))
        .reset_index()
    )
    summary["margin_pct"] = summary["profit"] / summary["revenue"] * 100
    return summary.sort_values("revenue", ascending=False).reset_index(drop=True)


def weekly_revenue(df):
    """Total revenue for each week (weeks start on Monday)."""
    week_start = df["order_date"] - pd.to_timedelta(df["order_date"].dt.dayofweek, unit="D")
    weekly = df.assign(week_start=week_start).groupby("week_start")["revenue"].sum()
    return weekly.reset_index()


def revenue_by_store(df):
    """Total revenue for each store."""
    return df.groupby("store")["revenue"].sum().reset_index()


def build_insights(category_summary, weekly, store_totals):
    """Write plain-English takeaways from the filtered data."""
    insights = []
    total_revenue = category_summary["revenue"].sum()

    top = category_summary.iloc[0]
    insights.append(
        f"**{top['category']}** brings in the most revenue "
        f"(${top['revenue']:,.0f}, {top['revenue'] / total_revenue * 100:.0f}% of sales) "
        f"with a {top['margin_pct']:.1f}% profit margin."
    )

    best_margin = category_summary.loc[category_summary["margin_pct"].idxmax()]
    if best_margin["category"] != top["category"]:
        insights.append(
            f"**{best_margin['category']}** earns the highest margin "
            f"({best_margin['margin_pct']:.1f}%), so it is the most profitable per dollar sold."
        )

    best_week = weekly.loc[weekly["revenue"].idxmax()]
    insights.append(
        f"The strongest week started **{best_week['week_start']:%b %d}** "
        f"with ${best_week['revenue']:,.0f} in revenue."
    )

    # Comparing stores only makes sense when more than one store is shown.
    if len(store_totals) > 1:
        top_store = store_totals.loc[store_totals["revenue"].idxmax()]
        insights.append(
            f"**{top_store['store']}** generates the most revenue "
            f"({top_store['revenue'] / store_totals['revenue'].sum() * 100:.0f}% of the total)."
        )
    return insights


# ---------------------------------------------------------------------------
# Charts (Altair)
# ---------------------------------------------------------------------------

def make_weekly_chart(weekly):
    """Line chart: revenue over time."""
    return (
        alt.Chart(weekly)
        .mark_line(point=True)
        .encode(
            x=alt.X("week_start:T", title="Week starting", axis=alt.Axis(format="%b %d")),
            y=alt.Y("revenue:Q", title="Revenue ($)"),
            tooltip=[
                alt.Tooltip("week_start:T", title="Week starting", format="%b %d, %Y"),
                alt.Tooltip("revenue:Q", title="Revenue", format="$,.2f"),
            ],
        )
        .properties(height=320)
    )


def make_category_chart(category_summary):
    """Bar chart: revenue by category, colored by profit margin."""
    return (
        alt.Chart(category_summary)
        .mark_bar()
        .encode(
            x=alt.X("revenue:Q", title="Revenue ($)"),
            y=alt.Y("category:N", sort="-x", title="Category"),
            color=alt.Color(
                "margin_pct:Q", title="Profit margin (%)", scale=alt.Scale(scheme="blues")
            ),
            tooltip=[
                alt.Tooltip("category:N", title="Category"),
                alt.Tooltip("revenue:Q", title="Revenue", format="$,.2f"),
                alt.Tooltip("profit:Q", title="Profit", format="$,.2f"),
                alt.Tooltip("margin_pct:Q", title="Margin (%)", format=".1f"),
            ],
        )
        .properties(height=300)
    )


def make_store_chart(store_totals):
    """Donut chart: each store's share of revenue."""
    return (
        alt.Chart(store_totals)
        .mark_arc(innerRadius=60)
        .encode(
            theta=alt.Theta("revenue:Q", title="Revenue ($)"),
            color=alt.Color("store:N", title="Store"),
            tooltip=[
                alt.Tooltip("store:N", title="Store"),
                alt.Tooltip("revenue:Q", title="Revenue", format="$,.2f"),
            ],
        )
        .properties(height=320)
    )


# ---------------------------------------------------------------------------
# The dashboard page (Streamlit)
# ---------------------------------------------------------------------------

def main():
    st.title("Bison Campus Store: Fall 2026 Sales Dashboard")
    st.caption(
        "Sept 1 - Nov 30, 2026. All data is fictional and was created for this class project."
    )

    # Load the data, with a clear message if the CSV is missing.
    try:
        df = load_data(str(DATA_FILE))
    except FileNotFoundError:
        st.error(f"Could not find {DATA_FILE.name}. Put it in the same folder as app.py.")
        st.stop()

    # ----- Sidebar: interactive filters -----
    st.sidebar.header("Filters")

    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()
    date_range = st.sidebar.date_input(
        "Order dates", value=(min_date, max_date), min_value=min_date, max_value=max_date
    )
    # While the user is still picking the second date, only one date is returned.
    if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
        st.sidebar.info("Pick an end date to apply the date filter.")
        st.stop()
    start_date, end_date = date_range

    all_stores = sorted(df["store"].unique())
    stores = st.sidebar.multiselect("Store", options=all_stores, default=all_stores)

    all_categories = sorted(df["category"].unique())
    categories = st.sidebar.multiselect("Category", options=all_categories, default=all_categories)

    filtered = apply_filters(df, start_date, end_date, stores, categories)
    if filtered.empty:
        st.warning("No orders match these filters. Try widening the date range or choices.")
        st.stop()

    # ----- Key performance indicators -----
    kpis = compute_kpis(filtered)
    columns = st.columns(6)
    columns[0].metric("Total revenue", f"${kpis['total_revenue']:,.2f}",
                      help="Quantity x unit price, summed over all orders.")
    columns[1].metric("Total profit", f"${kpis['total_profit']:,.2f}",
                      help="Revenue minus the cost of the items sold.")
    columns[2].metric("Profit margin", f"{kpis['profit_margin']:.1f}%",
                      help="Total profit divided by total revenue.")
    columns[3].metric("Orders", f"{kpis['orders']:,}")
    columns[4].metric("Units sold", f"{kpis['units_sold']:,}")
    columns[5].metric("Avg. order value", f"${kpis['avg_order_value']:,.2f}",
                      help="Total revenue divided by the number of orders.")

    # ----- Charts -----
    weekly = weekly_revenue(filtered)
    category_summary = summarize_by_category(filtered)
    store_totals = revenue_by_store(filtered)

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Weekly revenue")
        st.altair_chart(make_weekly_chart(weekly))
        st.caption("The first and last weeks may be partial weeks.")
    with right:
        st.subheader("Revenue share by store")
        st.altair_chart(make_store_chart(store_totals))

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Revenue by category (darker = higher profit margin)")
        st.altair_chart(make_category_chart(category_summary))
    with right:
        st.subheader("Key insights")
        for insight in build_insights(category_summary, weekly, store_totals):
            st.markdown(f"- {insight}")

    # ----- Data table -----
    st.subheader("Order data")
    st.caption(f"Showing {len(filtered):,} of {len(df):,} orders.")
    table = filtered[
        ["order_id", "order_date", "store", "category", "product", "quantity",
         "unit_price", "revenue", "profit", "customer_type"]
    ].sort_values("order_date", ascending=False)
    st.dataframe(
        table,
        hide_index=True,
        column_config={
            "order_id": "Order ID",
            "order_date": st.column_config.DateColumn("Order date", format="YYYY-MM-DD"),
            "store": "Store",
            "category": "Category",
            "product": "Product",
            "quantity": "Qty",
            "unit_price": st.column_config.NumberColumn("Unit price", format="$%.2f"),
            "revenue": st.column_config.NumberColumn("Revenue", format="$%.2f"),
            "profit": st.column_config.NumberColumn("Profit", format="$%.2f"),
            "customer_type": "Customer type",
        },
    )
    st.download_button(
        "Download filtered data (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_sales.csv",
        mime="text/csv",
    )


main()
