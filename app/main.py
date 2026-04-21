import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import base64, os
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Primetrade.ai | Alpha Terminal",
    page_icon="₿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── BACKGROUND + CSS ────────────────────────────────────────────────────────
BG = r"C:\Users\raiy2\.gemini\antigravity\brain\2ce4f38d-d3f8-4630-9a49-afa8e1c7c5f4\trading_background_1776807045432.png"
try:
    b64 = base64.b64encode(open(BG, "rb").read()).decode()
    bg_css = f'background-image: url("data:image/png;base64,{b64}"); background-size: cover; background-attachment: fixed;'
except:
    bg_css = "background: linear-gradient(135deg, #020918 0%, #050e2d 60%, #0a1a3a 100%);"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;900&display=swap');

/* Root */
html, body, [class*="css"] {{ font-family: 'Inter', sans-serif !important; }}
.stApp {{ {bg_css} }}

/* Remove Streamlit chrome */
#MainMenu, footer, header {{ visibility: hidden; }}

/* Sidebar */
[data-testid="stSidebar"] {{
    background: rgba(2, 8, 24, 0.92) !important;
    border-right: 1px solid rgba(255, 215, 0, 0.2) !important;
    backdrop-filter: blur(20px);
}}
[data-testid="stSidebar"] * {{ color: #CBD5E1 !important; }}

/* Cards */
.card {{
    background: rgba(5, 14, 45, 0.82);
    border: 1px solid rgba(255, 215, 0, 0.18);
    border-radius: 14px;
    padding: 22px 26px;
    backdrop-filter: blur(16px);
    margin-bottom: 20px;
}}
.card-gold {{
    border-color: rgba(255, 215, 0, 0.5);
    box-shadow: 0 0 24px rgba(255, 215, 0, 0.08);
}}
.card-cyan {{
    border-color: rgba(0, 200, 255, 0.35);
    box-shadow: 0 0 24px rgba(0, 200, 255, 0.06);
}}

/* KPI */
.kpi-block {{
    background: rgba(5, 14, 45, 0.82);
    border: 1px solid rgba(255, 215, 0, 0.22);
    border-radius: 12px;
    padding: 20px 18px;
    text-align: center;
    backdrop-filter: blur(16px);
}}
.kpi-label {{ font-size: 0.72rem; font-weight: 600; letter-spacing: 0.12em;
              text-transform: uppercase; color: #94A3B8; margin-bottom: 8px; }}
.kpi-value {{ font-size: 2rem; font-weight: 900; color: #FFD700;
              text-shadow: 0 0 20px rgba(255,215,0,0.45); line-height: 1; }}
.kpi-sub   {{ font-size: 0.75rem; color: #64748B; margin-top: 6px; }}

/* Hero */
.hero {{
    background: rgba(5, 14, 45, 0.72);
    border: 1px solid rgba(255, 215, 0, 0.25);
    border-radius: 18px;
    padding: 36px 40px;
    backdrop-filter: blur(20px);
    margin-bottom: 28px;
}}
.hero h1 {{
    font-size: 2.6rem; font-weight: 900; margin: 0 0 8px 0;
    background: linear-gradient(90deg, #FFD700 0%, #FFF8DC 60%, #00C8FF 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}}
.hero p {{ color: #94A3B8; font-size: 1.05rem; margin: 0; }}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {{
    background: rgba(5, 14, 45, 0.7) !important;
    border-radius: 10px;
    border: 1px solid rgba(255,215,0,0.15);
    gap: 4px; padding: 6px;
}}
.stTabs [data-baseweb="tab"] {{
    color: #94A3B8 !important;
    border-radius: 8px; font-weight: 600; font-size: 0.88rem;
    background: transparent !important;
}}
.stTabs [aria-selected="true"] {{
    background: rgba(255,215,0,0.12) !important;
    color: #FFD700 !important;
    border-bottom: 2px solid #FFD700 !important;
}}

/* Metric overrides */
[data-testid="metric-container"] {{
    background: rgba(5, 14, 45, 0.7);
    border: 1px solid rgba(255,215,0,0.2);
    border-radius: 12px; padding: 14px 18px;
}}
[data-testid="stMetricValue"] {{ color: #FFD700 !important; font-weight: 800 !important; font-size: 1.6rem !important; }}
[data-testid="stMetricLabel"] {{ color: #94A3B8 !important; font-size: 0.78rem !important; font-weight: 600 !important; }}
[data-testid="stMetricDelta"] {{ font-size: 0.85rem !important; }}

/* Strategy badges */
.strategy-badge {{
    display: inline-block;
    background: linear-gradient(90deg, rgba(255,215,0,0.18), rgba(0,200,255,0.12));
    border: 1px solid rgba(255,215,0,0.3);
    border-radius: 20px; padding: 4px 14px;
    font-size: 0.72rem; font-weight: 700;
    letter-spacing: 0.1em; text-transform: uppercase;
    color: #FFD700; margin-bottom: 14px;
}}
.rule-card {{
    background: rgba(5,14,45,0.85);
    border-left: 4px solid #FFD700;
    border-radius: 0 12px 12px 0;
    padding: 22px 24px; margin-bottom: 18px;
    backdrop-filter: blur(16px);
}}
.rule-card.cyan {{ border-left-color: #00C8FF; }}
h2, h3 {{ color: #FFD700 !important; }}
</style>
""", unsafe_allow_html=True)

# ── DATA ─────────────────────────────────────────────────────────────────────
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

@st.cache_data
def load():
    feat   = pd.read_csv(os.path.join(BASE, 'data', 'processed', 'trader_daily_features.csv'))
    clust  = pd.read_csv(os.path.join(BASE, 'data', 'processed', 'trader_clusters.csv'))
    return feat, clust

CHARTS = os.path.join(BASE, 'outputs', 'charts')
features_df, clusters_df = load()

ARCHETYPE_MAP = {
    0: "🐳 High-Vol Active Whale",
    1: "⚡ High-Freq Retail",
    2: "🎯 Swing Whale",
    3: "🐢 Casual Retail"
}
SENTIMENT_COLORS = {"Fear": "#FF4C4C", "Greed": "#22C55E",
                    "Extreme Fear": "#FF1111", "Extreme Greed": "#16A34A",
                    "Neutral": "#94A3B8"}

def broad(x):
    x = str(x).lower()
    if 'fear' in x: return 'Fear'
    if 'greed' in x: return 'Greed'
    return 'Neutral'

features_df['sentiment'] = features_df['fg_classification'].apply(broad)

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 20px 0 30px 0;">
        <div style="font-size:2.5rem;">₿</div>
        <div style="font-size:1.1rem; font-weight:900; color:#FFD700; letter-spacing:0.08em;">PRIMETRADE.AI</div>
        <div style="font-size:0.7rem; color:#475569; letter-spacing:0.15em; text-transform:uppercase;">Alpha Terminal</div>
    </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<p style="font-size:0.72rem; color:#475569; letter-spacing:0.1em; text-transform:uppercase;">Filter by Sentiment</p>', unsafe_allow_html=True)
    selected_sentiments = st.multiselect("", ["Fear", "Greed", "Neutral"], default=["Fear", "Greed"], label_visibility="collapsed")

    st.markdown("---")
    st.markdown('<p style="font-size:0.72rem; color:#475569; letter-spacing:0.1em; text-transform:uppercase;">Dataset Summary</p>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style="font-size:0.85rem; line-height:2.2;">
        <span style="color:#64748B;">Unique Accounts</span><br>
        <span style="color:#FFD700; font-weight:700;">{features_df['Account'].nunique()}</span><br>
        <span style="color:#64748B;">Date Range</span><br>
        <span style="color:#FFD700; font-weight:700; font-size:0.78rem;">{features_df['date'].min()[:10]} → {features_df['date'].max()[:10]}</span><br>
        <span style="color:#64748B;">Total Trade Days</span><br>
        <span style="color:#FFD700; font-weight:700;">{len(features_df):,}</span>
    </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<p style="font-size:0.7rem; color:#334155; text-align:center;">Primetrade.ai DS Assignment · 2024</p>', unsafe_allow_html=True)

# ── HERO ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>₿ Bitcoin Sentiment Alpha Terminal</h1>
    <p>End-to-end behavioral analysis pipeline: PCA clustering, XGBoost prediction & actionable strategy extraction across Hyperliquid trader ledgers.</p>
</div>""", unsafe_allow_html=True)

# ── KPIs ──────────────────────────────────────────────────────────────────────
filt = features_df[features_df['sentiment'].isin(selected_sentiments)] if selected_sentiments else features_df
total_pnl  = filt['daily_pnl'].sum()
avg_wr     = filt['win_rate'].mean()
avg_trades = filt['num_trades'].mean()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Unique Traders",   f"{filt['Account'].nunique()}")
c2.metric("Total Trade Days", f"{len(filt):,}")
c3.metric("Aggregated PnL",   f"${total_pnl:,.0f}")
c4.metric("Avg Win Rate",     f"{avg_wr:.1%}")
c5.metric("Avg Daily Trades", f"{avg_trades:.0f}")

st.markdown("<br>", unsafe_allow_html=True)

# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📊  Performance & Behavior",
    "🌐  3D Cluster Explorer",
    "🤖  Predictive Model",
    "🧠  Strategy Playbook"
])

# ─── TAB 1 ──────────────────────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="card card-gold"><h3>📊 PnL Distribution by Sentiment</h3></div>', unsafe_allow_html=True)

    # Build Plotly charts directly from data
    plot_df = filt[filt['sentiment'].isin(['Fear', 'Greed'])].copy()
    plot_df['daily_pnl_k'] = plot_df['daily_pnl'] / 1000

    col1, col2 = st.columns(2)

    with col1:
        fig = go.Figure()
        for sent in ['Fear', 'Greed']:
            d = plot_df[plot_df['sentiment'] == sent]['daily_pnl_k']
            fig.add_trace(go.Box(
                y=d, name=sent, marker_color=SENTIMENT_COLORS[sent],
                line_width=2, boxmean=True
            ))
        fig.update_layout(
            template='plotly_dark', height=380,
            title=dict(text="Daily PnL Distribution (USD, thousands)", font=dict(color="#FFD700", size=15)),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            yaxis=dict(tickformat='$,.0f', title="PnL ($K)"),
            showlegend=True, margin=dict(l=0, r=0, t=40, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = go.Figure()
        for sent in ['Fear', 'Greed']:
            d = plot_df[plot_df['sentiment'] == sent]['win_rate']
            fig2.add_trace(go.Violin(
                y=d, name=sent, fillcolor=SENTIMENT_COLORS[sent],
                line_color=SENTIMENT_COLORS[sent], opacity=0.6, box_visible=True, meanline_visible=True
            ))
        fig2.update_layout(
            template='plotly_dark', height=380,
            title=dict(text="Win Rate Density: Fear vs Greed", font=dict(color="#FFD700", size=15)),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            yaxis=dict(tickformat='.0%', title="Win Rate"),
            showlegend=True, margin=dict(l=0, r=0, t=40, b=0)
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Behavioral bar chart
    st.markdown('<div class="card card-cyan"><h3>⚡ Behavioral Shifts by Sentiment</h3></div>', unsafe_allow_html=True)
    col3, col4, col5 = st.columns(3)

    metrics_map = [
        ("num_trades",   "Avg Daily Trade Count",  col3, "Count"),
        ("avg_size_usd", "Avg Position Size (USD)", col4, "$"),
        ("ls_ratio",     "Long/Short Bias Ratio",   col5, "x"),
    ]
    for metric, title, col, fmt in metrics_map:
        agg = plot_df.groupby('sentiment')[metric].mean().reset_index()
        fig_b = go.Figure(go.Bar(
            x=agg['sentiment'], y=agg[metric],
            marker_color=[SENTIMENT_COLORS[s] for s in agg['sentiment']],
            text=[f"{fmt}{v:,.1f}" if fmt == "$" else f"{v:.2f}{fmt}" for v in agg[metric]],
            textposition='outside', textfont=dict(color='white', size=13)
        ))
        fig_b.update_layout(
            template='plotly_dark', height=320,
            title=dict(text=title, font=dict(color="#FFD700", size=13)),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=0, r=0, t=36, b=0), showlegend=False
        )
        col.plotly_chart(fig_b, use_container_width=True)

# ─── TAB 2 ───────────────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="card card-gold"><h3>🌐 Interactive 3D Behavioral Archetypes (PCA + K-Means, K=4)</h3><p style="color:#94A3B8; margin:0;">Drag to rotate · Scroll to zoom · Hover for account details</p></div>', unsafe_allow_html=True)

    html_path = os.path.join(CHARTS, '3D_Cluster_Map.html')
    if os.path.exists(html_path):
        components.html(open(html_path, 'r', encoding='utf-8').read(), height=640, scrolling=False)
    else:
        st.warning("Run Notebook 04 to generate the 3D cluster map.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="card"><h3>📋 Cluster Profiles</h3></div>', unsafe_allow_html=True)
    if 'Cluster_ID' in clusters_df.columns:
        profile = clusters_df.groupby('Cluster_ID').agg(
            Traders=('Account', 'count'),
            Total_Trades=('num_trades', 'sum'),
            Avg_Size_USD=('avg_size_usd', 'mean'),
            Total_PnL=('daily_pnl', 'sum')
        ).reset_index()
        profile['Archetype'] = profile['Cluster_ID'].map(ARCHETYPE_MAP)
        profile['Avg_Size_USD'] = profile['Avg_Size_USD'].map('${:,.0f}'.format)
        profile['Total_PnL'] = profile['Total_PnL'].map('${:,.0f}'.format)
        profile['Total_Trades'] = profile['Total_Trades'].map('{:,}'.format)
        st.dataframe(profile[['Archetype','Traders','Total_Trades','Avg_Size_USD','Total_PnL']], use_container_width=True, hide_index=True)

# ─── TAB 3 ───────────────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="card card-gold"><h3>🤖 XGBoost Next-Day Profitability Model</h3><p style="color:#94A3B8; margin:0;">3-bucket classification: Loss · Small Win · High Profit</p></div>', unsafe_allow_html=True)

    fi_path = os.path.join(CHARTS, 'xgboost_feature_importance.png')
    col1, col2 = st.columns([1.2, 1])

    with col1:
        if os.path.exists(fi_path):
            st.image(fi_path, use_container_width=True)

    with col2:
        st.markdown("""
        <div class="card" style="height:100%;">
            <div class="kpi-label">Model Architecture</div>
            <table style="width:100%; font-size:0.85rem; color:#CBD5E1; line-height:2.2;">
                <tr><td style="color:#64748B;">Algorithm</td><td style="color:#FFD700; font-weight:700;">XGBoost Classifier</td></tr>
                <tr><td style="color:#64748B;">Target</td><td>3-Bucket PnL (Loss / Win / High)</td></tr>
                <tr><td style="color:#64748B;">Estimators</td><td>100 Trees</td></tr>
                <tr><td style="color:#64748B;">Max Depth</td><td>4 (anti-overfit)</td></tr>
                <tr><td style="color:#64748B;">Learning Rate</td><td>0.05 (conservative)</td></tr>
                <tr><td style="color:#64748B;">Subsample</td><td>80%</td></tr>
                <tr><td style="color:#64748B;">Split Method</td><td>Chronological (no leakage)</td></tr>
                <tr><td style="color:#64748B;">Key Feature</td><td style="color:#00C8FF;">Cluster_ID (from Bonus 1)</td></tr>
            </table>
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="card card-cyan" style="margin-top:20px;"><h3>🔑 Key Insight: What Drives Tomorrow\'s PnL?</h3><p style="color:#94A3B8;">The XGBoost Feature Importance reveals that <b style="color:#FFD700;">Cluster_ID</b> (who the trader is) and <b style="color:#FFD700;">win_rate</b> (historical edge) outweigh the raw Fear/Greed index score. <b>Archetype is more predictive than macro sentiment.</b></p></div>', unsafe_allow_html=True)

# ─── TAB 4 ───────────────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="card card-gold"><h3>🧠 Actionable Strategy Playbook</h3><p style="color:#94A3B8; margin:0;">Two data-driven rules extracted from XGBoost features and K-Means behavioral archetypes.</p></div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="rule-card">
        <span class="strategy-badge">⚠ Strategy 1 · Risk Management</span>
        <h3 style="margin:4px 0 12px 0;">Dynamic De-leveraging for Whales During Extreme Fear</h3>
        <p style="color:#CBD5E1; line-height:1.8; font-size:0.95rem;">
            <b style="color:#FFD700;">Finding:</b> High-Vol Active Whales deploy massive capital frequently,
            but PnL variance and win-rate degradation spike asymmetrically during Fear regimes.<br><br>
            <b style="color:#FFD700;">Rule:</b> When the Fear/Greed Index enters Fear territory, automatically
            <b style="color:#FF4C4C;">reduce maximum position size by 35%</b> and cap daily transaction frequency
            for accounts classified as Active Whales (Cluster 0). Prevents tilt-overtrading during deteriorating market structure.
        </p>
        <div style="display:flex; gap:12px; margin-top:16px;">
            <div style="background:rgba(255,215,0,0.08); border:1px solid rgba(255,215,0,0.2); border-radius:8px; padding:10px 16px; text-align:center;">
                <div style="color:#64748B; font-size:0.7rem; text-transform:uppercase; letter-spacing:0.1em;">Target Cluster</div>
                <div style="color:#FFD700; font-weight:800; font-size:1.1rem;">🐳 Active Whales</div>
            </div>
            <div style="background:rgba(255,215,0,0.08); border:1px solid rgba(255,215,0,0.2); border-radius:8px; padding:10px 16px; text-align:center;">
                <div style="color:#64748B; font-size:0.7rem; text-transform:uppercase; letter-spacing:0.1em;">Trigger</div>
                <div style="color:#FF4C4C; font-weight:800; font-size:1.1rem;">Extreme Fear</div>
            </div>
            <div style="background:rgba(255,215,0,0.08); border:1px solid rgba(255,215,0,0.2); border-radius:8px; padding:10px 16px; text-align:center;">
                <div style="color:#64748B; font-size:0.7rem; text-transform:uppercase; letter-spacing:0.1em;">Action</div>
                <div style="color:#22C55E; font-weight:800; font-size:1.1rem;">−35% Size</div>
            </div>
        </div>
    </div>

    <div class="rule-card cyan">
        <span class="strategy-badge" style="color:#00C8FF; border-color:rgba(0,200,255,0.35); background:linear-gradient(90deg, rgba(0,200,255,0.12), rgba(255,215,0,0.06));">🎯 Strategy 2 · Alpha Extraction</span>
        <h3 style="margin:4px 0 12px 0; color:#00C8FF !important;">Contrarian Liquidity Provisioning vs. High-Freq Retail During Greed</h3>
        <p style="color:#CBD5E1; line-height:1.8; font-size:0.95rem;">
            <b style="color:#00C8FF;">Finding:</b> Low-Vol Active (High-Freq Retail) traders radically increase
            transaction cadence during Greed days, yet show the weakest next-day high-profit probability per XGBoost.<br><br>
            <b style="color:#00C8FF;">Rule:</b> During Greed-index days, deploy
            <b style="color:#22C55E;">market-making / liquidity-provisioning strategies</b> specifically to absorb
            High-Freq Retail flow. Acting as contrarian counter-party to their low-edge, high-frequency orders during
            irrational exuberance farms spread with structurally reduced risk.
        </p>
        <div style="display:flex; gap:12px; margin-top:16px;">
            <div style="background:rgba(0,200,255,0.06); border:1px solid rgba(0,200,255,0.2); border-radius:8px; padding:10px 16px; text-align:center;">
                <div style="color:#64748B; font-size:0.7rem; text-transform:uppercase; letter-spacing:0.1em;">Target Cluster</div>
                <div style="color:#00C8FF; font-weight:800; font-size:1.1rem;">⚡ High-Freq Retail</div>
            </div>
            <div style="background:rgba(0,200,255,0.06); border:1px solid rgba(0,200,255,0.2); border-radius:8px; padding:10px 16px; text-align:center;">
                <div style="color:#64748B; font-size:0.7rem; text-transform:uppercase; letter-spacing:0.1em;">Trigger</div>
                <div style="color:#22C55E; font-weight:800; font-size:1.1rem;">Greed State</div>
            </div>
            <div style="background:rgba(0,200,255,0.06); border:1px solid rgba(0,200,255,0.2); border-radius:8px; padding:10px 16px; text-align:center;">
                <div style="color:#64748B; font-size:0.7rem; text-transform:uppercase; letter-spacing:0.1em;">Action</div>
                <div style="color:#22C55E; font-weight:800; font-size:1.1rem;">Market Make</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
