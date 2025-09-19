
# 🌍 Economic & Finance Simulations Suite

Welcome to **Economic & Finance Simulations Suite**, a collection of interactive offline simulations designed to explore **income inequality, green finance, and macroeconomic dynamics**. Built with **Python** and **Streamlit**, these projects are fully offline and educational.  

---

## 🟢 Projects Overview

### 1️⃣ Economic Inequality Visualizer (Offline)
💻 File: `economic_inequality_visualizer_offline.py`  
Visualize **income percentiles**, explore **wealth distribution**, and **simulate redistribution policies**.  

**Features:**
- Enter your salary and country to see your **income percentile**.
- Simulate **tax increases** and see effects on top, middle, and low earners.
- Visualize **US income inequality over time** using offline Gini index data.
- Fully offline; no external datasets required.

**Preview:**
![Economic Inequality Visualizer Screenshot](https://via.placeholder.com/600x300?text=Inequality+Visualizer)

---

### 2️⃣ Green Finance Simulator
💻 File: `green_finance_game.py`  
Allocate investments between **green** and **traditional** assets and track performance over time.  

**Features:**
- Adjustable **green/traditional investment allocation**.
- Simulate **global events**: subsidies, oil shocks, climate disasters, tech breakthroughs.
- Track **portfolio growth**, **carbon footprint**, and **ESG score**.
- Gain **achievements** based on sustainability and profitability.

**Preview:**
![Green Finance Simulator Screenshot](https://via.placeholder.com/600x300?text=Green+Finance+Simulator)

---

### 3️⃣ EconoVerse — Offline Macroeconomy Sandbox
💻 File: `econoverse.py`  
A **single-player macroeconomic simulation** with households, businesses, and government agents.  

**Features:**
- **Agent-based modeling**: households consume, businesses produce, government taxes & spends.
- Interactive controls for **roles**: Government, Business, Household, Observer.
- Track **GDP, inflation, unemployment, and inequality (Gini proxy)**.
- **Policy score metric** to evaluate economic performance.
- Save/load **snapshots** of simulation state.
- Fancy **UI enhancements**: SVG icons, translucent plots, animated elements.

**Preview:**
![EconoVerse Screenshot](https://via.placeholder.com/600x300?text=EconoVerse)

---

## ⚡ Quick Start

1. **Install dependencies**:

```bash
pip install streamlit pandas numpy plotly
````

2. **Run a simulation**:

```bash
streamlit run economic_inequality_visualizer_offline.py
# or
streamlit run green_finance_game.py
# or
streamlit run econoverse.py
```

3. **Interact with sliders, buttons, and controls** to explore different scenarios.

---

## 🎯 Educational Goals

* Learn about **income inequality** and policy effects.
* Understand **green finance**, sustainability metrics, and portfolio risks.
* Explore **macroeconomic dynamics**: GDP, unemployment, inflation, and shocks.
* Gain hands-on experience with **agent-based modeling** and **economic simulations**.

---

## 📌 Notes

* All projects are **offline-friendly** — no API or external datasets needed.
* Simulation results are **approximate** and intended for **educational purposes**.
* Can be extended to **multiplayer, AI-driven agents, or larger economies**.

---

## 💡 Future Enhancements

* Add **country-specific data** and **more granular inequality metrics**.
* Incorporate **climate-economic feedback loops** in Green Finance Simulator.
* Add **emergent events, business cycles, and policy tradeoffs** in EconoVerse.
* Web/mobile deployment with **real-time interactive dashboards**.

---

## 📚 References

* [Streamlit Documentation](https://docs.streamlit.io/)
* [Plotly Python Graphing Library](https://plotly.com/python/)
* [Income Inequality Metrics & Gini Index](https://en.wikipedia.org/wiki/Gini_coefficient)

---

Made with ❤️ and Python
