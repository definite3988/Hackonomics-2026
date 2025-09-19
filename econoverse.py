# EconoVerse 
# Enhanced Streamlit single-file app with nicer UI, SVG icons, save/load snapshots, policy score metric

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import time
from dataclasses import dataclass, field
from typing import List, Dict
import pickle
import io
import base64
import urllib.parse

st.set_page_config(page_title="EconoVerse", layout="wide",
                   initial_sidebar_state="expanded")


# -------------------------
st.markdown(r"""
<style>
:root{
  --bg:#0f1724; /* deep slate */
  --card:#0b1220; /* slightly lighter */
  --muted: #9aa4b2;
  --accent: linear-gradient(135deg,#3dd1ff 0%, #7be7c7 100%);
  --glass: rgba(255,255,255,0.03);
}

body { background: var(--bg); color: #E6EEF3; font-family: Inter, "Segoe UI", Frutiger, "Helvetica Neue", Arial, sans-serif; }
.stApp > header { display:none; } /* hide default Streamlit header for a cleaner demo */

.card { background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01));
       border-radius:14px; padding:14px; box-shadow: 0 6px 28px rgba(3,8,18,0.6);}
.header { display:flex; align-items:center; gap:14px; }
.h-title { margin:0; font-weight:600; letter-spacing:0.2px; }
.small-muted { color: var(--muted); font-size:12px; }
.stat { font-weight:700; font-size:20px; }
.controls { gap:8px; }

/* subtle floating animation for icons */
.floaty { transform-origin:center; animation: floaty 6s ease-in-out infinite; }
@keyframes floaty { 0% { transform: translateY(0px);} 50% { transform: translateY(-6px);} 100% { transform: translateY(0px);} }

/* make plot containers slightly translucent */
[data-testid='stPlotlyChart'] > div { border-radius:12px; overflow:hidden; }

</style>
""", unsafe_allow_html=True)

# -------------------------
# Inline SVG helpers
# -------------------------

def svg_data_uri(svg_text: str) -> str:
    quoted = urllib.parse.quote(svg_text)
    return f"data:image/svg+xml;utf8,{quoted}"

# small svg stat icons (kept minimal)
icon_gdp = """
<svg width='64' height='64' viewBox='0 0 24 24' xmlns='http://www.w3.org/2000/svg'>
  <defs><linearGradient id='g' x1='0' x2='1'><stop offset='0' stop-color='#3dd1ff'/><stop offset='1' stop-color='#7be7c7'/></linearGradient></defs>
  <rect width='24' height='24' rx='5' fill='none'/>
  <path d='M4 18h16v-2H4v2zM6 14h2v-6H6v6zm4 0h2v-10h-2v10zm4 0h2v-4h-2v4z' fill='url(#g)'/>
</svg>
"""
icon_unemp = """
<svg width='64' height='64' viewBox='0 0 24 24' xmlns='http://www.w3.org/2000/svg'>
  <defs><linearGradient id='u' x1='0' x2='1'><stop offset='0' stop-color='#ffd36b'/><stop offset='1' stop-color='#ff8fa3'/></linearGradient></defs>
  <path d='M12 12a3 3 0 1 0 0-6 3 3 0 0 0 0 6z' fill='url(#u)'/>
  <path d='M4 20v-1a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4v1H4z' fill='rgba(255,255,255,0.06)'/>
</svg>
"""
icon_infl = """
<svg width='64' height='64' viewBox='0 0 24 24' xmlns='http://www.w3.org/2000/svg'>
  <defs><linearGradient id='i' x1='0' x2='1'><stop offset='0' stop-color='#b28aff'/><stop offset='1' stop-color='#6fd3ff'/></linearGradient></defs>
  <path d='M5 12h14v2H5v-2z' fill='rgba(255,255,255,0.06)'/>
  <path d='M7 16l3-4 3 6 3-8 3 4' stroke='url(#i)' stroke-width='1.6' fill='none' stroke-linecap='round' stroke-linejoin='round'/>
</svg>
"""

# -------------------------
# Simulation classes (kept mostly same but minor improvements)
# -------------------------

@dataclass
class Household:
    id: int
    money: float = 100.0
    propensity_to_consume: float = 0.6
    employed: bool = True
    wage: float = 10.0

    def earn(self):
        income = self.wage if self.employed else 0.0
        self.money += income
        return income

    def consume(self, price):
        budget = self.money * self.propensity_to_consume
        quantity = budget / (price + 1e-9)
        spent = min(budget, quantity * price)
        self.money -= spent
        return spent, quantity

    def receive_transfer(self, amount):
        self.money += amount


@dataclass
class Business:
    id: int
    money: float = 500.0
    price: float = 5.0
    production_capacity: float = 20.0
    workers: int = 5
    base_wage: float = 10.0

    def produce(self):
        produced = self.production_capacity
        return produced

    def sell(self, demand_qty):
        produced = self.produce()
        sold_qty = min(produced, demand_qty)
        revenue = sold_qty * self.price
        self.money += revenue
        wage_bill = self.workers * self.base_wage
        self.money -= wage_bill
        return sold_qty, revenue, wage_bill

    def adjust_price(self, demand, sold):
        if demand > sold:
            self.price *= 1.02
        else:
            self.price *= 0.995
        self.price = max(0.5, min(self.price, 200.0))


@dataclass
class Government:
    tax_rate: float = 0.15
    spending: float = 200.0
    reserve: float = 1000.0
    transfers_to_households: float = 0.0

    def collect_tax(self, incomes: float):
        tax = incomes * self.tax_rate
        self.reserve += tax
        return tax

    def spend(self):
        self.reserve -= self.spending
        return self.spending


@dataclass
class EconomySimulation:
    n_households: int = 200
    n_businesses: int = 12
    households: List[Household] = field(default_factory=list)
    businesses: List[Business] = field(default_factory=list)
    government: Government = field(default_factory=Government)
    tick: int = 0
    history: List[Dict] = field(default_factory=list)
    shock_active: bool = False

    def __post_init__(self):
        if not self.households:
            for i in range(self.n_households):
                h = Household(id=i,
                              money=float(np.clip(np.random.normal(120.0, 20.0), 10.0, 400.0)),
                              propensity_to_consume=float(np.clip(np.random.normal(0.6, 0.12), 0.1, 0.99)),
                              employed=bool(np.random.rand() > 0.08),
                              wage=float(np.clip(np.random.normal(10.0, 2.0), 5.0, 30.0))
                              )
                self.households.append(h)
        if not self.businesses:
            for i in range(self.n_businesses):
                b = Business(id=i,
                             money=float(np.clip(np.random.normal(600.0, 120.0), 200.0, 4000.0)),
                             price=float(np.clip(np.random.normal(6.0, 1.5), 1.0, 15.0)),
                             production_capacity=float(np.clip(np.random.normal(20.0, 6.0), 5.0, 80.0)),
                             workers=int(np.clip(np.random.poisson(6), 1, 80)),
                             base_wage=float(np.clip(np.random.normal(10.0, 2.0), 6.0, 30.0)))
                self.businesses.append(b)

    def step(self, player_changes: Dict = None):
        if player_changes:
            if 'tax_rate' in player_changes:
                self.government.tax_rate = player_changes['tax_rate']
            if 'gov_spending' in player_changes:
                self.government.spending = player_changes['gov_spending']
            if 'business_price_factor' in player_changes:
                for b in self.businesses[:1]:
                    b.price *= player_changes['business_price_factor']
                    b.price = max(0.5, min(b.price, 200.0))
            if 'household_ptc' in player_changes:
                for h in self.households[:5]:
                    h.propensity_to_consume = np.clip(player_changes['household_ptc'], 0.05, 0.99)

        shock_multiplier = 1.0
        if self.shock_active:
            shock_multiplier = 0.6

        avg_price = np.mean([b.price for b in self.businesses])

        total_income = 0.0
        total_spent = 0.0
        total_quantity_demanded = 0.0
        for h in self.households:
            income = h.earn()
            total_income += income

        tax_collected = self.government.collect_tax(total_income)

        gov_spend = self.government.spend()
        demand_from_gov = gov_spend / (avg_price + 1e-9)

        avg_market_price = max(0.5, np.mean([b.price for b in self.businesses]))
        for h in self.households:
            h.propensity_to_consume *= (1.0 if not self.shock_active else 0.98)
            spent, quantity = h.consume(avg_market_price * (1.0 if not self.shock_active else 1.05))
            total_spent += spent
            total_quantity_demanded += quantity

        total_demand_qty = total_quantity_demanded + demand_from_gov

        total_sold = 0.0
        total_revenue = 0.0
        total_wages_paid = 0.0
        inv_price_den = sum(1.0 / (x.price + 1e-9) for x in self.businesses)
        for b in self.businesses:
            price_factor = 1.0 / (b.price + 1e-9)
            share = price_factor / (inv_price_den + 1e-12)
            demand_alloc = total_demand_qty * share
            sold_qty, revenue, wage_bill = b.sell(demand_alloc)
            total_sold += sold_qty
            total_revenue += revenue
            total_wages_paid += max(0.0, wage_bill)
            b.adjust_price(demand_alloc, sold_qty)

        gdp = total_revenue + gov_spend

        if len(self.history) > 0:
            prev_price = self.history[-1]['avg_price']
            inflation = (avg_market_price - prev_price) / prev_price if prev_price > 1e-6 else 0.0
        else:
            inflation = 0.0

        unemployed = sum(1 for h in self.households if not h.employed)
        unemployment_rate = unemployed / len(self.households)

        monies = np.array([h.money for h in self.households])
        sorted_monies = np.sort(monies)
        n = len(monies)
        if n > 0 and np.sum(sorted_monies) > 0:
            cum = np.cumsum(sorted_monies)
            gini = (n + 1 - 2 * np.sum(cum) / cum[-1]) / n
            gini = float(np.clip(gini, 0.0, 1.0))
        else:
            gini = 0.0

        record = {
            'tick': self.tick,
            'gdp': float(gdp),
            'inflation': float(inflation),
            'avg_price': float(avg_market_price),
            'unemployment_rate': float(unemployment_rate),
            'gini': float(gini),
            'total_spent': float(total_spent),
            'total_revenue': float(total_revenue),
            'tax_collected': float(tax_collected)
        }
        self.history.append(record)
        self.tick += 1

        if self.government.reserve < 0:
            self.government.spending *= 0.95
            self.government.reserve = max(self.government.reserve, -5000.0)

        return record

    def reset(self, rng_seed: int = None):
        if rng_seed is not None:
            np.random.seed(rng_seed)
        self.households = []
        self.businesses = []
        self.government = Government()
        self.tick = 0
        self.history = []
        self.shock_active = False
        self.__post_init__()

# -------------------------
# Utility: policy score & snapshot save/load
# -------------------------

def policy_score(record: Dict) -> float:
    """Score normalized: higher GDP, lower unemployment, lower inequality -> 0..100"""
    # we'll normalize by some heuristics (these can be tuned)
    gdp = record.get('gdp', 0.0)
    unemp = record.get('unemployment_rate', 1.0)
    gini = record.get('gini', 0.5)
    # heuristics for normalization
    gdp_score = np.tanh(np.log1p(gdp) / 10.0)  # roughly 0..1
    unemp_score = 1.0 - np.clip(unemp, 0.0, 1.0)
    gini_score = 1.0 - np.clip(gini, 0.0, 1.0)
    combined = 0.5 * gdp_score + 0.3 * unemp_score + 0.2 * gini_score
    return float(np.clip(combined * 100.0, 0.0, 100.0))


def save_snapshot(sim: EconomySimulation) -> bytes:
    bio = io.BytesIO()
    pickle.dump({
        'tick': sim.tick,
        'history': sim.history,
        'government': sim.government,
        'households': sim.households,
        'businesses': sim.businesses,
    }, bio)
    return bio.getvalue()


def load_snapshot_bytes(bts: bytes, sim: EconomySimulation):
    content = pickle.loads(bts)
    sim.tick = content.get('tick', 0)
    sim.history = content.get('history', [])
    sim.government = content.get('government', Government())
    sim.households = content.get('households', sim.households)
    sim.businesses = content.get('businesses', sim.businesses)

# -------------------------
# Streamlit UI
# -------------------------

def sidebar_controls(sim: EconomySimulation):
    st.sidebar.header("Player controls")
    role = st.sidebar.selectbox("Choose role to play", ["Government", "Business", "Household", "Observer"])

    st.sidebar.markdown("---")
    st.sidebar.write("## Global policy")
    tax_rate = st.sidebar.slider("Tax rate (%)", min_value=0.0, max_value=50.0, value=float(sim.government.tax_rate * 100.0), step=0.5)
    gov_spend = st.sidebar.slider("Gov spending per tick", min_value=0.0, max_value=2000.0, value=float(sim.government.spending), step=10.0)

    player_changes = {'tax_rate': tax_rate / 100.0, 'gov_spending': float(gov_spend)}

    if role == "Business":
        st.sidebar.markdown("### Business levers")
        price_factor = st.sidebar.slider("Adjust price multiplier (single tick)", 0.7, 1.5, 1.0, 0.01)
        player_changes['business_price_factor'] = float(price_factor)
    elif role == "Household":
        st.sidebar.markdown("### Household levers")
        ptc = st.sidebar.slider("Propensity to consume (for player households)", 0.1, 0.99, 0.6, 0.01)
        player_changes['household_ptc'] = float(ptc)

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Events & Shocks")
    if st.sidebar.button("Trigger recession shock"):
        sim.shock_active = True
    if st.sidebar.button("Heal shock"):
        sim.shock_active = False
    if st.sidebar.button("Randomize & Reset"):
        sim.reset(rng_seed=int(time.time()) % 100000)

    # Snapshot controls
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Save / Load snapshot")
    if st.sidebar.button("Save snapshot"):
        bts = save_snapshot(sim)
        st.sidebar.download_button("Download snapshot (.pkl)", data=bts, file_name=f"econoverse_snapshot_tick{sim.tick}.pkl")
    uploaded = st.sidebar.file_uploader("Load snapshot (.pkl)", type=['pkl'])
    if uploaded is not None:
        try:
            load_snapshot_bytes(uploaded.read(), sim)
            st.sidebar.success("Snapshot loaded — history and state replaced.")
        except Exception as e:
            st.sidebar.error(f"Failed to load snapshot: {e}")

    return role, player_changes


def main():
    if 'sim' not in st.session_state:
        st.session_state.sim = EconomySimulation()
    sim: EconomySimulation = st.session_state.sim

    role, player_changes = sidebar_controls(sim)

    # Header
    cols = st.columns([0.12, 1, 0.5])
    with cols[0]:
        st.image(svg_data_uri(icon_gdp), width=58, caption='')
    with cols[1]:
        st.markdown('<div class="header"><div><h1 class="h-title">EconoVerse</h1><div class="small-muted">Offline</div></div></div>', unsafe_allow_html=True)
    with cols[2]:
        st.markdown('<div class="card small-muted" style="text-align:right; padding:10px;">Build: demo</div>', unsafe_allow_html=True)

    # Top stats
    latest = sim.history[-1] if sim.history else None
    c1, c2, c3, c4 = st.columns([1.4,1,1,1])
    if latest:
        score = policy_score(latest)
        c1.markdown(f"<div class='card'><div class='stat'>Tick #{latest['tick']}</div><div class='small-muted'>Simulation time</div></div>", unsafe_allow_html=True)
        c2.markdown(f"<div class='card'><div class='stat'>${latest['gdp']:.1f}</div><div class='small-muted'>GDP (approx)</div></div>", unsafe_allow_html=True)
        c3.markdown(f"<div class='card'><div class='stat'>{latest['unemployment_rate']*100:.1f}%</div><div class='small-muted'>Unemployment</div></div>", unsafe_allow_html=True)
        c4.markdown(f"<div class='card'><div class='stat'>{latest['inflation']*100:.2f}%</div><div class='small-muted'>Inflation (tick change)</div></div>", unsafe_allow_html=True)
        # policy score small
        st.markdown(f"<div style='margin-top:8px'><div class='card' style='display:inline-block;padding:10px 14px;'><div class='stat'>{score:.1f}</div><div class='small-muted'>Policy score</div></div></div>", unsafe_allow_html=True)
    else:
        c1.markdown('<div class="card"><div class="stat">Tick #0</div><div class="small-muted">Simulation time</div></div>', unsafe_allow_html=True)
        c2.markdown('<div class="card"><div class="stat">—</div><div class="small-muted">GDP</div></div>', unsafe_allow_html=True)
        c3.markdown('<div class="card"><div class="stat">—</div><div class="small-muted">Unemployment</div></div>', unsafe_allow_html=True)
        c4.markdown('<div class="card"><div class="stat">—</div><div class="small-muted">Inflation</div></div>', unsafe_allow_html=True)

    # Controls
    ctrl1, ctrl2, ctrl3 = st.columns([1,1,2])
    if 'running' not in st.session_state:
        st.session_state.running = False
    if ctrl1.button("▶ Play"):
        st.session_state.running = True
    if ctrl2.button("⏸ Pause"):
        st.session_state.running = False
    if ctrl3.button("⤺ Step"):
        sim.step(player_changes=player_changes)

    ticks_per_run = st.sidebar.slider("Ticks per second (animation speed)", 1, 10, 3)

    if st.session_state.running:
        for _ in range(ticks_per_run):
            sim.step(player_changes=player_changes)
        # Use native rerun to refresh UI
        st.rerun()

    # Charts
    df_hist = pd.DataFrame(sim.history)
    if not df_hist.empty:
        fig_gdp = px.line(df_hist, x='tick', y='gdp', title="GDP over time", labels={'gdp':'GDP', 'tick':'Tick'})
        fig_infl = px.line(df_hist, x='tick', y='inflation', title="Inflation (tick-to-tick % change)", labels={'inflation':'Inflation','tick':'Tick'})
        fig_unemp = px.line(df_hist, x='tick', y='unemployment_rate', title="Unemployment rate", labels={'unemployment_rate':'Unemployment','tick':'Tick'})
        fig_gini = px.line(df_hist, x='tick', y='gini', title="Inequality (Gini proxy)", labels={'gini':'Gini','tick':'Tick'})

        left_col, right_col = st.columns([2,1])
        with left_col:
            st.plotly_chart(fig_gdp, use_container_width=True)
            st.plotly_chart(fig_infl, use_container_width=True)
        with right_col:
            st.plotly_chart(fig_unemp, use_container_width=True)
            st.plotly_chart(fig_gini, use_container_width=True)
    else:
        st.info("No history yet. Press ▶ Play or ⤺ Step to start the simulation.")

    # Agent table and inspect
    st.markdown("### Agent snapshot")
    hh_sample = pd.DataFrame([{'id':h.id, 'money':round(h.money,1), 'ptc':round(h.propensity_to_consume,2),
                               'employed':h.employed, 'wage':round(h.wage,2)} for h in sim.households[:50]])
    biz_sample = pd.DataFrame([{'id':b.id, 'money':round(b.money,1), 'price':round(b.price,2),
                               'capacity':round(b.production_capacity,1), 'workers':b.workers} for b in sim.businesses])
    left, right = st.columns(2)
    left.dataframe(hh_sample)
    right.dataframe(biz_sample)

    # Quick scenarios with aesthetic buttons
    st.markdown("---")
    st.markdown("### Quick scenarios")
    a,b,c = st.columns(3)
    if a.button("Tax Cut (−5%)"):
        sim.government.tax_rate = max(0.0, sim.government.tax_rate - 0.05)
    if b.button("Stimulus +$300"):
        sim.government.reserve += 300
        sim.government.spending += 100
    if c.button("Tighten spending −10%"):
        sim.government.spending *= 0.90

    # Snapshot download quick save
    if st.button("Quick save snapshot (download)"):
        bts = save_snapshot(sim)
        st.download_button("Download snapshot (.pkl)", data=bts, file_name=f"econoverse_snapshot_tick{sim.tick}.pkl")

    st.markdown('<div class="small-muted">Tip: switch role in the sidebar to influence the world directly. Use the shock buttons to see how resilient your economy is.</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
