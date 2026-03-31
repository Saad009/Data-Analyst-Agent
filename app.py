import streamlit as st
import pandas as pd
import plotly.express as px
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from analyst import ask_dataframe

st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Data Analyst Agent")
st.caption("Edge AI — your data never leaves your machine")

# Sidebar
with st.sidebar:
    st.header("Upload Data")
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"]
    )
    st.divider()
    st.markdown("**Sample questions:**")
    st.markdown("- Which region has highest revenue?")
    st.markdown("- What is the profit margin by category?")
    st.markdown("- Show me monthly revenue trend")
    st.markdown("- Who is the top sales rep?")
    st.markdown("- Show me revenue by region on a map")
    st.markdown("- Which products have the best margins?")
    st.markdown("- Show me total summary")

# Load data
df = None

if uploaded_file:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        st.sidebar.success(f"Loaded {len(df)} rows")
    except Exception as e:
        st.error(f"Error loading file: {e}")
else:
    sample_path = "data/sample_sales.csv"
    if os.path.exists(sample_path):
        df = pd.read_csv(sample_path)
        st.info("Using sample sales data. Upload your own CSV or Excel file in the sidebar.")

def render_chart(chart):
    chart_df = pd.DataFrame(chart["data"])
    fig = None

    if chart["type"] == "bar":
        fig = px.bar(chart_df, x=chart["x"], y=chart["y"], title=chart["title"], color=chart["x"])

    elif chart["type"] == "line":
        fig = px.line(chart_df, x=chart["x"], y=chart["y"], title=chart["title"], markers=True)

    elif chart["type"] == "pie":
        fig = px.pie(chart_df, names=chart["x"], values=chart["y"], title=chart["title"])

    elif chart["type"] == "map":
        region_coords = {
            "Bayern":               {"lat": 48.7904, "lon": 11.4979},
            "NRW":                  {"lat": 51.4332, "lon": 7.6616},
            "Baden-Wuerttemberg":   {"lat": 48.6616, "lon": 9.3501},
            "Hessen":               {"lat": 50.6521, "lon": 9.1624},
            "Hamburg":              {"lat": 53.5753, "lon": 10.0153},
        }
        chart_df["lat"] = chart_df["region"].map(lambda r: region_coords.get(r, {}).get("lat"))
        chart_df["lon"] = chart_df["region"].map(lambda r: region_coords.get(r, {}).get("lon"))
        fig = px.scatter_geo(
            chart_df,
            lat="lat",
            lon="lon",
            size="revenue_eur",
            color="revenue_eur",
            hover_name="region",
            hover_data={"revenue_eur": ":,.2f", "lat": False, "lon": False},
            color_continuous_scale="Blues",
            size_max=50,
            title=chart["title"],
            scope="europe",
        )
        fig.update_geos(
            center={"lat": 51.1657, "lon": 10.4515},
            projection_scale=4,
            showland=True,
            landcolor="#f0f0f0",
            showcoastlines=True,
            coastlinecolor="gray",
            showcountries=True,
            countrycolor="gray"
        )

    if fig:
        st.plotly_chart(fig, use_container_width=True)

if df is not None:
    with st.expander("Preview Data", expanded=False):
        st.dataframe(df.head(20), use_container_width=True)
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Rows", len(df))
        col2.metric("Columns", len(df.columns))
        if "revenue_eur" in df.columns:
            col3.metric("Total Revenue", f"EUR {df['revenue_eur'].sum():,.0f}")

    st.divider()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if "chart" in msg and msg["chart"]:
                render_chart(msg["chart"])

    if question := st.chat_input("Ask a question about your data..."):
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Analysing..."):
                try:
                    result = ask_dataframe(question, df)
                    st.write(result["answer"])
                    if result["chart"]:
                        render_chart(result["chart"])
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result["answer"],
                        "chart": result["chart"]
                    })
                except Exception as e:
                    st.error(f"Error: {e}")
else:
    st.warning("No data loaded. Upload a file or make sure data/sample_sales.csv exists.")
#Show me revenue by region on a map