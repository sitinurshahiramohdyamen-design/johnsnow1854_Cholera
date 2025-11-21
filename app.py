import streamlit as st
import pandas as pd
import folium
from folium.plugins import HeatMap
from streamlit_folium import st_folium

st.set_page_config(page_title="John Snow Cholera Map", layout="wide")

st.title("John Snow Cholera Map")
st.write("Interactive dashboard showing deaths & pump locations.")

# Load data
death_df = pd.read_csv("deaths.csv")
pump_df = pd.read_csv("pumps.csv")

# Rename columns
death_df["lat"] = death_df["X coordinate"]
death_df["lon"] = death_df["Y coordinate"]

pump_df["lat"] = pump_df["X coordinate"]
pump_df["lon"] = pump_df["Y coordinate"]

# Sidebar controls
show_points = st.sidebar.checkbox("Show death points", True)
show_heat = st.sidebar.checkbox("Show heatmap", True)
show_pumps = st.sidebar.checkbox("Show pump markers", True)

# Center map
center_lat = death_df["lat"].mean()
center_lon = death_df["lon"].mean()

# Create map (POSItron = default basemap)
m = folium.Map(location=[center_lat, center_lon], zoom_start=16, tiles="CartoDB Positron")

# Death points
from folium.plugins import MarkerCluster

# Death points with cluster & popup
if show_points and death_df is not None:
    cluster = MarkerCluster(name="Deaths (cluster)")
    for idx, row in death_df.iterrows():
        popup_text = f"<b>Index:</b> {idx}<br><b>Death:</b> {row.get('Death','')}<br>"
        # add more fields if exist:
        if "date" in row or "Date" in row:
            popup_text += f"<b>Date:</b> {row.get('date', row.get('Date',''))}<br>"
        cluster.add_child(
            folium.CircleMarker(
                location=[row["lat"], row["lon"]],
                radius=4,
                color="red",
                fill=True,
                fill_opacity=0.8,
                popup=folium.Popup(popup_text, max_width=300),
                tooltip=str(row.get("Death","Death"))
            )
        )
    m.add_child(cluster)



# Heatmap
if show_heat:
    heat_data = death_df[['lat','lon']].values.tolist()
    HeatMap(heat_data, radius=15).add_to(m)

# Pump markers
if show_pumps:
    for _, row in pump_df.iterrows():
        folium.Marker(
            location=[row["lat"], row["lon"]],
            popup=row["Pump Name"],
            icon=folium.Icon(color="blue", icon="tint")
        ).add_to(m)

# Display map in Streamlit
st_folium(m, width=900, height=600)
