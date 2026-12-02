
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Sales Dashboard",
    layout="wide"
)

st.title("📊 Sales Analytics Dashboard")

# Upload CSV file
file = st.sidebar.file_uploader(
    "Upload Sales CSV",
    type=["csv"]
)

if file is not None:
    try:
        df = pd.read_csv(file)
    except Exception as exc:
        st.error(f"Could not read the CSV file: {exc}")
        st.stop()

    required_columns = {"Order Date", "Category", "Region", "Sales", "Profit"}
    missing_columns = sorted(required_columns - set(df.columns))
    if missing_columns:
        st.error(
            "The CSV is missing required columns: "
            + ", ".join(missing_columns)
        )
        st.stop()

    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        format="mixed",
        errors="coerce"
    )
    df = df.dropna(subset=["Order Date"])

    for column in ("Sales", "Profit"):
        df[column] = (
            df[column]
            .astype("string")
            .str.replace(r"[$,]", "", regex=True)
            .replace("", pd.NA)
        )
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

    df["Category"] = df["Category"].fillna("Unknown")
    df["Region"] = df["Region"].fillna("Unknown")

    if df.empty:
        st.warning("No rows with valid order dates were found.")
        st.stop()

    # Filters
    st.sidebar.header("Filters")

    categories = st.sidebar.multiselect(
        "Category",
        df["Category"].unique(),
        default=list(df["Category"].unique())
    )

    regions = st.sidebar.multiselect(
        "Region",
        df["Region"].unique(),
        default=list(df["Region"].unique())
    )

    # Filter data
    filtered = df[
        (df["Category"].isin(categories)) &
        (df["Region"].isin(regions))
    ]

    # KPI Cards
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Sales",
        f"${filtered['Sales'].sum():,.0f}"
    )

    col2.metric(
        "Total Profit",
        f"${filtered['Profit'].sum():,.0f}"
    )

    col3.metric(
        "Total Orders",
        f"{len(filtered):,}"
    )

    st.divider()

    # Monthly Sales
    st.subheader("Monthly Sales Trend")

    monthly = filtered.groupby(
        filtered["Order Date"].dt.to_period("M")
    )["Sales"].sum()

    monthly.index = monthly.index.astype(str)

    st.line_chart(monthly)

    # Category and Region charts
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Sales by Category")

        category_sales = filtered.groupby(
            "Category"
        )["Sales"].sum()

        st.bar_chart(category_sales)

    with col2:
        st.subheader("Profit by Region")

        region_profit = filtered.groupby(
            "Region"
        )["Profit"].sum()

        st.bar_chart(region_profit)

    # Data table
    st.subheader("Sales Data")

    st.dataframe(filtered, use_container_width=True)

else:
    st.info("Please upload your sales CSV file.")