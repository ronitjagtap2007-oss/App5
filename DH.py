import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="RevMax - Hotel Yield Optimizer",
    page_icon="🏨",
    layout="wide"
)

# --- CUSTOM CSS FOR UI/UX ---
st.markdown("""
    <style>
    .main { background-color: #fafafa; }
    div[data-testid="stMetricValue"] { font-size: 2rem; font-weight: 700; color: #1e3a8a; }
    .stButton > button { width: 100%; border-radius: 6px; font-weight: 600; }
    </style>
""", unsafe_allow_html=True)

st.title("🏨 RevMax: Dynamic Pricing & Yield Dashboard")
st.caption("Maximize RevPAR (Revenue Per Available Room) using real-time demand signals and competitor pricing simulation.")

# --- SIDEBAR: OPERATIONAL INPUTS ---
st.sidebar.header("Current Property Status")

base_rate = st.sidebar.slider("Base Room Rate ($)", 50, 500, 150)
current_occupancy = st.sidebar.slider("Current Occupancy Rate (%)", 0, 100, 65)

market_demand = st.sidebar.selectbox(
    "Local Market Demand Signal",
    options=["Low (Off-Season)", "Normal", "High (Weekend/Holiday)", "Peak (Major City Event)"]
)

st.sidebar.markdown("---")
st.sidebar.header("Competitor Tracking")
comp_avg_price = st.sidebar.slider("Average Competitor Price ($)", 50, 500, 165)

# --- SIMULATION & OPTIMIZATION LOGIC ---
demand_multipliers = {
    "Low (Off-Season)": 0.75,
    "Normal": 1.0,
    "High (Weekend/Holiday)": 1.25,
    "Peak (Major City Event)": 1.60
}

# Calculate recommended price based on yield management rules
multiplier = demand_multipliers[market_demand]

# Occupancy rules: if occupancy is too low, drop price slightly; if high, raise it aggressively
if current_occupancy < 40:
    occ_modifier = 0.85
elif current_occupancy > 85:
    occ_modifier = 1.30
else:
    occ_modifier = 1.0

recommended_price = base_rate * multiplier * occ_modifier

# Keep it within realistic bounds relative to competitor
recommended_price = max(base_rate * 0.6, min(recommended_price, comp_avg_price * 1.5))

# Calculate financial projections (assuming a 100-room boutique hotel)
total_rooms = 100
current_rev = (total_rooms * (current_occupancy / 100)) * base_rate

# Simulated new occupancy if the optimized price is adopted
if recommended_price > base_rate:
    optimized_occupancy = max(current_occupancy - 5, 30) # High price drops demand slightly
else:
    optimized_occupancy = min(current_occupancy + 15, 100) # Lower price boosts occupancy

optimized_rev = (total_rooms * (optimized_occupancy / 100)) * recommended_price
rev_lift = optimized_rev - current_rev

# --- MAIN CONTENT LAYOUT ---
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Price Recommendation")
    st.write("Our algorithm suggests updating your current inventory to the following rate:")
    
    st.metric(
        label="Optimized Daily Rate", 
        value=f"${recommended_price:,.2f}",
        delta=f"${(recommended_price - base_rate):+.2f} vs Base"
    )
    
    st.write("### Projected Financial Lift")
    st.metric(
        label="Estimated Est. Daily Revenue Lift", 
        value=f"${rev_lift:+,2f}",
        delta=f"{((optimized_rev - current_rev)/max(1, current_rev))*100:+.1f}% Total Yield change"
    )

with col2:
    st.subheader("Market Price Mapping")
    
    # Generate mock timeline for price trajectory over the next 7 days
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    np.random.seed(10)
    
    comp_trend = comp_avg_price + np.random.randint(-15, 20, size=7)
    your_trend = [recommended_price if d in ["Fri", "Sat"] else recommended_price * 0.85 for d in days]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=days, y=comp_trend, name="Avg Competitor Rate", line=dict(color="#94a3b8", dash="dash")))
    fig.add_trace(go.Scatter(x=days, y=your_trend, name="Your Optimized Strategy", line=dict(color="#1d4ed8", width=3)))
    
    fig.update_layout(
        template="plotly_white",
        yaxis_title="Price per Night ($)",
        xaxis_title="Upcoming Week Outlook",
        margin=dict(l=20, r=20, t=20, b=20),
        height=350
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Elasticity Matrix Simulator Section
st.subheader("📊 Price Elasticity & Revenue Matrix")
st.write("See how shifting your price impacts occupancy and total revenue projections:")

prices_range = [recommended_price * factor for factor in [0.7, 0.85, 1.0, 1.15, 1.3]]
sim_data = []

for p in prices_range:
    # Inverse relationship between price and occupancy
    sim_occ = max(10, min(100, int(current_occupancy * (base_rate / p))))
    sim_rev = (total_rooms * (sim_occ / 100)) * p
    sim_data.append({
        "Price Tested": f"${p:,.2f}",
        "Projected Occupancy": f"{sim_occ}%",
        "Estimated Daily Revenue": sim_rev
    })

matrix_df = pd.DataFrame(sim_data)

col_table, col_bar = st.columns([1, 1])
with col_table:
    st.dataframe(matrix_df, use_container_width=True)

with col_bar:
    fig_bar = px.bar(
        matrix_df, 
        x="Price Tested", 
        y="Estimated Daily Revenue",
        color="Estimated Daily Revenue",
        color_continuous_scale="Blugrn",
        title="Revenue Potential per Pricing Tier"
    )
    fig_bar.update_layout(height=280, margin=dict(t=30, b=10, l=10, r=10))
    st.plotly_chart(fig_bar, use_container_width=True)
