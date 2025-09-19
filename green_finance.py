# green_finance_game.py
import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import random

# ----------------------------
# Page Config
# ----------------------------
st.set_page_config(page_title="🌱 Green Finance Simulator", layout="wide")
st.title("🌱 Green Finance Simulator")
st.markdown("Allocate money between **Green** and **Traditional** investments and see how global events, ESG scores, and carbon footprint affect your portfolio!")

# ----------------------------
# Sidebar Controls
# ----------------------------
st.sidebar.header("💸 Investment Allocation")
green_pct = st.sidebar.slider("Green Investments (%)", 0, 100, 50, 5)
trad_pct = 100 - green_pct
st.sidebar.markdown(f"Traditional Investments: **{trad_pct}%**")

years = st.sidebar.slider("Simulation Years", 1, 20, 10)
initial_capital = st.sidebar.number_input("Starting Capital ($)", value=100_000, step=10_000)

# ----------------------------
# Base Returns & Impacts
# ----------------------------
green_base_return = 0.05
trad_base_return = 0.08
green_carbon = -50  # CO2 tons per $1k
trad_carbon = 80

# ----------------------------
# World Events
# ----------------------------
events = [
    {"name": "Government Subsidy 🌱", "effect": lambda g, t: (g*1.05, t), "chance": 0.1},
    {"name": "Oil Price Shock 🛢️", "effect": lambda g, t: (g, t*0.93), "chance": 0.1},
    {"name": "Climate Disaster 🌪️", "effect": lambda g, t: (g*0.97, t*0.85), "chance": 0.05},
    {"name": "Green Tech Breakthrough ⚡", "effect": lambda g, t: (g*1.1, t), "chance": 0.05},
    {"name": "Economic Recession 📉", "effect": lambda g, t: (g*0.95, t*0.9), "chance": 0.1},
]

# ----------------------------
# Simulation
# ----------------------------
np.random.seed(42)
green_cap = initial_capital * green_pct / 100
trad_cap = initial_capital * trad_pct / 100

green_growth = [green_cap]
trad_growth = [trad_cap]
event_log = []

for year in range(1, years + 1):
    # Apply base growth
    green_cap *= (1 + np.random.normal(green_base_return, 0.02))
    trad_cap *= (1 + np.random.normal(trad_base_return, 0.05))
    
    # Check random events
    for event in events:
        if random.random() < event["chance"]:
            green_cap, trad_cap = event["effect"](green_cap, trad_cap)
            event_log.append(f"Year {year}: {event['name']}")
    
    green_growth.append(green_cap)
    trad_growth.append(trad_cap)

portfolio = np.array(green_growth) + np.array(trad_growth)
carbon_impact = (green_pct * green_carbon + trad_pct * trad_carbon) * years / 100
esg_score = int((green_pct * 0.9 + trad_pct * 0.4))

# ----------------------------
# Results Layout
# ----------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Portfolio Growth")
    df = pd.DataFrame({
        "Year": range(0, years + 1),
        "Green": green_growth,
        "Traditional": trad_growth,
        "Total": portfolio
    })
    fig = px.line(df, x="Year", y=["Green", "Traditional", "Total"],
                  labels={"value": "Portfolio Value ($)", "variable": "Investment Type"},
                  title="Investment Growth Over Time",
                  color_discrete_map={"Green": "green", "Traditional": "red", "Total": "blue"})
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🌍 ESG & Carbon Impact")
    st.metric("Portfolio Value", f"${portfolio[-1]:,.0f}")
    st.metric("Carbon Impact", f"{carbon_impact:,.0f} tons CO₂")
    st.metric("ESG Score", f"{esg_score}/100")
    st.progress(esg_score / 100)

# ----------------------------
# World Events Log
# ----------------------------
st.subheader("🌎 World Events During Simulation")
if event_log:
    for e in event_log:
        st.info(e)
else:
    st.info("No major events occurred this time. 🌤️")

# ----------------------------
# Achievements / Badges
# ----------------------------
st.subheader("🏆 Achievements")
if esg_score > 70 and portfolio[-1] > initial_capital*1.1:
    st.success("🌱 Eco Champion: Sustainable and profitable portfolio!")
elif esg_score > 50:
    st.info("⚖️ Balanced Investor: Moderate returns with decent sustainability.")
else:
    st.warning("🔥 Profit Hunter: High returns but environmentally risky!")

# ----------------------------
# Replay Option
# ----------------------------
st.markdown("---")
st.write("🔄 Adjust your sliders and re-run to try new strategies and experience different world events!")

