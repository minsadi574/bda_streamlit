from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# 1. Page setup
# --------------------------------------------------

st.set_page_config(
    page_title="Temperature Monitoring Dashboard",
    page_icon="🌡️",
    layout="wide"
)

# --------------------------------------------------
# 2. Load dataset
# --------------------------------------------------

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "sensor_data.csv"


@st.cache_data
def load_data(path):
    df = pd.read_csv(path)

    df["Timestamp"] = pd.to_datetime(
        df["Timestamp"], errors="coerce"
    )

    df["Temperature"] = pd.to_numeric(
        df["Temperature"], errors="coerce"
    )

    df = df.dropna(
        subset=["Timestamp", "Sensor_ID", "Temperature"]
    )

    return df


# --------------------------------------------------
# 3. Dashboard title
# --------------------------------------------------

st.title("🌡️ Temperature Monitoring Dashboard")

st.write(
    "This dashboard analyses temperature readings "
    "collected from different sensors over time."
)

# --------------------------------------------------
# 4. Check and load data
# --------------------------------------------------

if not DATA_PATH.exists():
    st.error("sensor_data.csv file not found.")
    st.stop()

df = load_data(DATA_PATH)

if df.empty:
    st.error("The dataset contains no valid records.")
    st.stop()

# --------------------------------------------------
# 5. Sidebar filter
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

sensors = sorted(df["Sensor_ID"].astype(str).unique())

selected_sensor = st.sidebar.selectbox(
    "Select Sensor",
    ["All Sensors"] + sensors
)

if selected_sensor == "All Sensors":
    filtered_df = df.copy()
else:
    filtered_df = df[
        df["Sensor_ID"].astype(str) == selected_sensor
    ].copy()

# --------------------------------------------------
# 6. Key performance indicators
# --------------------------------------------------

st.subheader("Temperature Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Average Temperature",
    f"{filtered_df['Temperature'].mean():.2f} °C"
)

col2.metric(
    "Maximum Temperature",
    f"{filtered_df['Temperature'].max():.2f} °C"
)

col3.metric(
    "Minimum Temperature",
    f"{filtered_df['Temperature'].min():.2f} °C"
)

col4.metric(
    "Number of Readings",
    f"{len(filtered_df)}"
)

# --------------------------------------------------
# 7. Line chart - Temperature over time
# --------------------------------------------------

st.subheader("1. Temperature Changes Over Time")

line_df = filtered_df.sort_values("Timestamp")

fig1 = px.line(
    line_df,
    x="Timestamp",
    y="Temperature",
    color="Sensor_ID",
    title="Temperature Trends Over Time",
    labels={
        "Timestamp": "Date and Time",
        "Temperature": "Temperature (°C)",
        "Sensor_ID": "Sensor"
    }
)

st.plotly_chart(fig1, use_container_width=True)

# --------------------------------------------------
# 8. Bar chart - Average temperature by sensor
# --------------------------------------------------

st.subheader("2. Average Temperature by Sensor")

average_temp = (
    df.groupby("Sensor_ID")["Temperature"]
    .mean()
    .reset_index()
)

fig2 = px.bar(
    average_temp,
    x="Sensor_ID",
    y="Temperature",
    title="Average Temperature Recorded by Each Sensor",
    labels={
        "Sensor_ID": "Sensor",
        "Temperature": "Average Temperature (°C)"
    },
    text_auto=".2f"
)

st.plotly_chart(fig2, use_container_width=True)

# --------------------------------------------------
# 9. Histogram - Temperature distribution
# --------------------------------------------------

st.subheader("3. Temperature Distribution")

fig3 = px.histogram(
    filtered_df,
    x="Temperature",
    nbins=20,
    title="Distribution of Temperature Readings",
    labels={
        "Temperature": "Temperature (°C)"
    }
)

st.plotly_chart(fig3, use_container_width=True)

# --------------------------------------------------
# 10. Box plot - Temperature comparison
# --------------------------------------------------

st.subheader("4. Temperature Variation by Sensor")

fig4 = px.box(
    filtered_df,
    x="Sensor_ID",
    y="Temperature",
    color="Sensor_ID",
    title="Temperature Variation Across Sensors",
    labels={
        "Sensor_ID": "Sensor",
        "Temperature": "Temperature (°C)"
    }
)

st.plotly_chart(fig4, use_container_width=True)

# --------------------------------------------------
# 11. Dashboard description
# --------------------------------------------------

st.subheader("Dashboard Description")

st.write("""
This dashboard provides an analysis of temperature data
collected from different sensors. It uses timestamps,
sensor IDs and temperature readings to identify patterns
and changes in temperature over time.

The line chart shows temperature trends, while the bar
chart compares the average temperature recorded by each
sensor. The histogram illustrates the distribution of
temperature readings, and the box plot highlights
variations in temperature between sensors.

The dashboard helps users understand temperature patterns
and compare the performance of different sensors.
""")

# --------------------------------------------------
# 12. Display dataset
# --------------------------------------------------

with st.expander("View Original Dataset"):
    st.dataframe(df, use_container_width=True)

st.caption("Temperature Monitoring Dashboard | Data Analysis")
