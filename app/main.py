import streamlit as st
import pandas as pd
import base64
import os
import streamlit.components.v1 as components

# --- Configuration & Setup ---
st.set_page_config(
    page_title="Primetrade.ai | Institutional Terminal",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Aesthetic Injection ---
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

# The generated AI background
bg_path = r"C:\Users\raiy2\.gemini\antigravity\brain\2ce4f38d-d3f8-4630-9a49-afa8e1c7c5f4\trading_background_1776807045432.png"

try:
    bin_str = get_base64_of_bin_file(bg_path)
    page_bg_img = f'''
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{bin_str}");
        background-size: cover;
        background-attachment: fixed;
    }}
    </style>
    '''
    st.markdown(page_bg_img, unsafe_allow_html=True)
except Exception as e:
    pass # Fallback to standard dark mode

# Glassmorphism & Gold Styling
custom_css = """
<style>
    /* Global Font adjustments */
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }
    
    /* Glassmorphism containers */
    .glass-container {
        background: rgba(10, 15, 30, 0.75);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 215, 0, 0.15); /* Gold subtle border */
        border-radius: 12px;
        padding: 25px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.5);
        color: #E0E0E0;
        margin-bottom: 20px;
    }
    
    /* Gold accent headers */
    h1, h2, h3 {
        color: #FFD700 !important;
        font-weight: 700;
        text-shadow: 0px 0px 10px rgba(255, 215, 0, 0.3);
    }
    
    /* Custom metric styling */
    div[data-testid="stMetricValue"] {
        color: #00FFFF !important; /* Cyan metrics */
        font-weight: 800;
        text-shadow: 0px 0px 8px rgba(0, 255, 255, 0.4);
    }
    
    /* Hide default header */
    header {visibility: hidden;}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# --- Data Loading ---
@st.cache_data
def load_data():
    clusters_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'processed', 'trader_clusters.csv'))
    if os.path.exists(clusters_path):
        return pd.read_csv(clusters_path)
    return pd.DataFrame()

df = load_data()

# --- Header ---
st.markdown('<div class="glass-container"><h1>Primetrade.ai | Behavioral Alpha Terminal</h1><p style="font-size: 1.1em; color: #B0C4DE;">Advanced Machine Learning Integration: Mapping Market Sentiment to Execute Quantitative Strategies.</p></div>', unsafe_allow_html=True)

# --- Tab Layout ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Executive Overview", 
    "📈 Advanced Analytics", 
    "🌐 3D Archetype Explorer", 
    "🧠 Actionable Strategies"
])

# --- Tab 1: Overview ---
with tab1:
    st.markdown('<div class="glass-container"><h3>System Metrics</h3></div>', unsafe_allow_html=True)
    if not df.empty:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Unique Accounts", f"{len(df):,}")
        col2.metric("Total Trades Processed", f"{df['num_trades'].sum():,.0f}")
        col3.metric("Aggregated PnL", f"${df['daily_pnl'].sum():,.0f}")
        col4.metric("Archetypes Mapped", "4 Clusters")
    
    st.markdown("""
    <div class="glass-container">
    <h3>Project Pipeline</h3>
    <ul>
        <li><b>Data Engine:</b> Millisecond UTC resolution mapping Fear/Greed constraints to ledger lines.</li>
        <li><b>Feature Engineering:</b> Compiled Win Rate, Directional Bias, Trade Frequency, and Volume per user.</li>
        <li><b>Unsupervised Learning:</b> Executed standard scaling and PCA dimensionality reduction feeding a validated K=4 K-Means model.</li>
        <li><b>Predictive Engine:</b> Trained an XGBoost classifier with strict chronological holds to forecast 24-hr PnL states.</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

# --- Tab 2: Analytics ---
with tab2:
    st.markdown('<div class="glass-container"><h3>Static Visualizations</h3><p>Insights rendered from XGBoost Feature Importance and Seaborn behavioral mappings.</p></div>', unsafe_allow_html=True)
    
    charts_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'charts'))
    
    col1, col2 = st.columns(2)
    with col1:
        path = os.path.join(charts_dir, 'behavioral_shifts.png')
        if os.path.exists(path):
            st.image(path, use_container_width=True)
            
        path = os.path.join(charts_dir, 'xgboost_feature_importance.png')
        if os.path.exists(path):
            st.image(path, use_container_width=True)
            
    with col2:
        path = os.path.join(charts_dir, 'performance_by_sentiment.png')
        if os.path.exists(path):
            st.image(path, use_container_width=True)
            
        path = os.path.join(charts_dir, 'trader_segments.png')
        if os.path.exists(path):
            st.image(path, use_container_width=True)

# --- Tab 3: 3D Explorer ---
with tab3:
    st.markdown('<div class="glass-container"><h3>Interactive Cluster Mapping (PCA + K-Means)</h3><p>Drag to rotate. Scroll to zoom. Hover over specific nodes to audit explicit trader ledgers.</p></div>', unsafe_allow_html=True)
    
    html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'charts', '3D_Cluster_Map.html'))
    if os.path.exists(html_path):
        with open(html_path, 'r', encoding='utf-8') as f:
            source_code = f.read()
        components.html(source_code, height=800, scrolling=True)
    else:
        st.warning("3D Model not found. Ensure Notebook 04 executed.")

# --- Tab 4: Strategies ---
with tab4:
    st.markdown("""
    <div class="glass-container">
    <h3>Actionable Rules of Thumb (Extracted via XGBoost & K-Means)</h3>
    <br>
    
    <h4 style="color: #00FFFF;">Strategy 1: Dynamic De-leveraging for 'Active Whales' During Extreme Fear</h4>
    <p><b>Finding:</b> 'High-Vol Active (Whales)' deploy massive capital sizes frequently, but variance in PnL and degradation in average win-rate severely spikes during Fear states, leading to highly asymmetric drawdown risk.</p>
    <p><b>Rule of Thumb:</b> Implement an automated risk-management throttle for any account mathematically classified into the 'Active Whale' cluster. When the BTC Fear/Greed Index drops into the "Fear" bracket, the algorithm should <b>reduce maximum allowable position sizing (leverage proxy) by 35%</b> and artificially restrict maximum daily transaction frequencies. This explicitly prevents "tilt" overtrading and preserves capital when structural edge deteriorates.</p>
    
    <hr style="border-color: rgba(255, 215, 0, 0.2);">
    
    <h4 style="color: #00FFFF;">Strategy 2: Contrarian Liquidity Provisioning via 'High-Freq Retail' Fade</h4>
    <p><b>Finding:</b> The 'Low-Vol Active (High-Freq Retail)' segment radically increases their raw transaction cadence during Greed states but simultaneously exhibits the weakest predictive edge in achieving 'High Profit' outcomes next-day according to the XGBoost decision breakdown.</p>
    <p><b>Rule of Thumb:</b> This establishes a highly profitable counter-party archetype. During "Greed" index days, sophisticated algorithmic trading pods should deploy <b>market-making (liquidity provisioning) strategies specifically targeted at absorbing the flow of 'Low-Vol Active' retail accounts</b>. By acting as the contrarian counter-party to their hyper-frequent, low-edge orders during irrational exuberance, institutional platforms can effectively farm the spread with mathematically reduced structural risk.</p>
    </div>
    """, unsafe_allow_html=True)
