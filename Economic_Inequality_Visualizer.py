# economic_inequality_visualizer_offline.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="💰 Economic Inequality Visualizer", layout="wide")

st.title("💰 Economic Inequality Visualizer (Offline)")
st.markdown("""
Visualize your income percentile, explore wealth distribution, and simulate redistribution policies.
""")

# -------------------------------
# 1. User Inputs
# -------------------------------
st.sidebar.header("Your Info")
salary = st.sidebar.number_input("Enter your annual income ($):", min_value=0, step=1000)
location = st.sidebar.selectbox(
    "Select your country:", 
    ["United States", "India", "Brazil", "Germany", "China", "Global Average"]
)

st.sidebar.header("Policy Simulation")
tax_increase = st.sidebar.slider("Increase tax rate for top earners (%)", min_value=0, max_value=20, value=5)

# -------------------------------
# 2. Approximate Income Percentile
# -------------------------------
def calculate_percentile(salary, country):
    percentiles_dict = {
        "United States": {10000:10,30000:25,50000:50,80000:70,120000:85,200000:95,1000000:99},
        "India": {500:10,2000:25,10000:50,20000:70,50000:90,100000:99},
        "Brazil": {1000:10,5000:25,15000:50,30000:70,60000:90,100000:99},
        "Germany": {20000:10,40000:25,60000:50,90000:70,150000:90,300000:99},
        "China": {2000:10,10000:25,20000:50,40000:70,80000:90,150000:99}
    }
    percentiles = percentiles_dict.get(country, {500:10,2000:25,10000:50,20000:70,50000:90,100000:99})
    for income, perc in sorted(percentiles.items()):
        if salary <= income:
            return perc
    return 99.9

user_percentile = calculate_percentile(salary, location)
st.metric(label=f"Your Income Percentile in {location}", value=f"{user_percentile}th %")

# -------------------------------
# 3. Policy Simulation Bar Chart
# -------------------------------
st.subheader("💹 Policy Simulation: Redistribution Effects")

simulation_years = ['Before Policy','After Policy']
top_earners = [90, max(0, 90 - tax_increase)]
middle_earners = [50, 50 + tax_increase*0.3]
low_earners = [20, 20 + tax_increase*0.7]

fig_sim = go.Figure(
    data=[
        go.Bar(name='Top Earners', x=simulation_years, y=top_earners, marker_color='red'),
        go.Bar(name='Middle Earners', x=simulation_years, y=middle_earners, marker_color='blue'),
        go.Bar(name='Low Earners', x=simulation_years, y=low_earners, marker_color='green')
    ]
)
fig_sim.update_layout(
    barmode='group',
    title=f"Effect of +{tax_increase}% Tax on Top Earners",
    xaxis_title="Scenario",
    yaxis_title="Income Share (%)",
)
st.plotly_chart(fig_sim, use_container_width=True)

# -------------------------------
# 4. US Income Inequality Over Time (Offline Data)
# -------------------------------
st.subheader("📈 US Top 10% Income Share Over Time (Gini Index)")

# Offline sample US Gini data
us_data = pd.DataFrame({
    'year': list(range(1980, 2024, 4)),  # 11 items: 1980-2020
    'gini': [34, 35, 36, 37, 37, 38, 39, 41, 41, 42, 43]  # 11 items
})

fig_us = px.line(
    us_data,
    x='year',
    y='gini',
    labels={'gini':'Gini Index (%)','year':'Year'},
    title='US Income Inequality Over Time (Sample Data)'
)
st.plotly_chart(fig_us, use_container_width=True)

st.markdown("""
💡 Note: This offline version uses **simplified income percentile calculations** and **sample US Gini data**.
It avoids external datasets or shapefiles, so it works completely offline.
""")
