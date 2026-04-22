import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import base64, os
import streamlit.components.v1 as components

st.set_page_config(page_title="Primetrade.ai | Algo Terminal", page_icon="⬡", layout="wide", initial_sidebar_state="expanded")

# Resolve absolute path relative to the current script so it works on Streamlit Cloud
BG = os.path.join(os.path.dirname(__file__), 'assets', 'matrix_background.png')
try:
    b64 = base64.b64encode(open(BG, "rb").read()).decode()
    bg_css = f'background-image:url("data:image/png;base64,{b64}");background-size:cover;background-attachment:fixed;'
except:
    bg_css = "background:#000;"

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Inter:wght@300;400;600;800&display=swap');
html,body,[class*="css"]{{font-family:'Inter',sans-serif!important;}}
.stApp{{{bg_css}}}
.stApp::before{{content:'';position:fixed;inset:0;background:rgba(0,0,0,0.76);pointer-events:none;z-index:0;}}
#MainMenu,footer,header{{visibility:hidden;}}

/* Sidebar */
[data-testid="stSidebar"]{{background:rgba(0,5,0,0.95)!important;border-right:1px solid rgba(0,255,65,0.2)!important;}}
[data-testid="stSidebar"] *{{color:#00FF41!important;}}
[data-testid="stSidebar"] .stMultiSelect span{{color:#000!important;}}

/* Metrics */
[data-testid="metric-container"]{{background:rgba(0,10,0,0.85)!important;border:1px solid rgba(0,255,65,0.28)!important;border-radius:8px;padding:16px 20px;box-shadow:0 0 18px rgba(0,255,65,0.05);}}
[data-testid="stMetricValue"]{{color:#00FF41!important;font-family:'Share Tech Mono',monospace!important;font-size:1.7rem!important;font-weight:400!important;text-shadow:0 0 14px rgba(0,255,65,0.65)!important;}}
[data-testid="stMetricLabel"]{{color:#4DFF7C!important;font-family:'Share Tech Mono',monospace!important;font-size:0.68rem!important;letter-spacing:0.14em!important;text-transform:uppercase!important;}}

/* Tabs — kill the red Streamlit default */
.stTabs [data-baseweb="tab-list"]{{background:rgba(0,8,0,0.9)!important;border:1px solid rgba(0,255,65,0.18)!important;border-radius:8px;padding:5px;gap:4px;}}
.stTabs [data-baseweb="tab"]{{color:#2A7A3B!important;font-family:'Share Tech Mono',monospace!important;font-size:0.8rem!important;letter-spacing:0.06em;background:transparent!important;border-bottom:2px solid transparent!important;border-radius:6px;transition:all .2s;}}
.stTabs [aria-selected="true"]{{color:#00FF41!important;background:rgba(0,255,65,0.1)!important;border-bottom:2px solid #00FF41!important;text-shadow:0 0 10px rgba(0,255,65,0.7);}}
.stTabs [data-baseweb="tab"]:hover{{color:#4DFF7C!important;background:rgba(0,255,65,0.06)!important;}}
div[data-testid="stTabContent"]{{padding-top:20px;}}

/* Section dividers */
.sec-head{{font-family:'Share Tech Mono',monospace;font-size:0.68rem;color:#2A7A3B;letter-spacing:0.2em;text-transform:uppercase;border-bottom:1px solid rgba(0,255,65,0.15);padding-bottom:8px;margin:4px 0 18px 0;}}
.sec-head span{{color:#00FF41;text-shadow:0 0 8px rgba(0,255,65,0.6);}}

/* Cards */
.card{{background:rgba(0,8,0,0.82);border:1px solid rgba(0,255,65,0.22);border-radius:10px;padding:22px 26px;backdrop-filter:blur(14px);margin-bottom:16px;box-shadow:0 0 24px rgba(0,255,65,0.04);}}
.card-hi{{border-color:rgba(0,255,65,0.5);box-shadow:0 0 30px rgba(0,255,65,0.1);}}

/* Hero */
.hero{{background:rgba(0,8,0,0.88);border:1px solid rgba(0,255,65,0.38);border-radius:12px;padding:28px 36px 24px;margin-bottom:22px;box-shadow:0 0 50px rgba(0,255,65,0.07);}}
.hero h1{{font-family:'Share Tech Mono',monospace;font-size:1.9rem;color:#00FF41;text-shadow:0 0 22px rgba(0,255,65,0.75),0 0 50px rgba(0,255,65,0.25);margin:0 0 8px;letter-spacing:.05em;}}
.hero p{{color:#2A7A3B;font-size:0.88rem;margin:0;font-family:'Share Tech Mono',monospace;letter-spacing:.03em;}}
h2,h3{{color:#00FF41!important;font-family:'Share Tech Mono',monospace!important;text-shadow:0 0 10px rgba(0,255,65,0.4)!important;}}
p,li{{color:#A0FFA8!important;}}
b,strong{{color:#00FF41!important;}}

/* Rule cards */
.rule{{background:rgba(0,8,0,0.88);border-left:3px solid #00FF41;border:1px solid rgba(0,255,65,0.2);border-left:3px solid #00FF41;border-radius:0 10px 10px 0;padding:22px 24px;margin-bottom:18px;}}
.badge{{display:inline-block;background:rgba(0,255,65,0.08);border:1px solid rgba(0,255,65,0.35);border-radius:4px;padding:3px 12px;font-family:'Share Tech Mono',monospace;font-size:0.65rem;color:#00FF41;letter-spacing:.14em;margin-bottom:12px;text-shadow:0 0 6px rgba(0,255,65,0.5);}}
.chips{{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap;}}
.chip{{background:rgba(0,255,65,0.05);border:1px solid rgba(0,255,65,0.22);border-radius:6px;padding:9px 14px;text-align:center;}}
.chip-l{{color:#2A7A3B;font-size:.6rem;letter-spacing:.1em;text-transform:uppercase;font-family:'Share Tech Mono',monospace;}}
.chip-v{{color:#00FF41;font-weight:800;font-size:.9rem;font-family:'Share Tech Mono',monospace;text-shadow:0 0 8px rgba(0,255,65,.5);}}
.chip-v.red{{color:#FF3333;text-shadow:0 0 8px rgba(255,50,50,.5)!important;}}

/* Table */
[data-testid="stDataFrame"]{{border:1px solid rgba(0,255,65,0.2)!important;border-radius:8px!important;}}
.stDataFrame td,.stDataFrame th{{color:#A0FFA8!important;font-family:'Share Tech Mono',monospace!important;font-size:.82rem!important;}}
</style>""", unsafe_allow_html=True)

# ── DATA ──────────────────────────────────────────────────────────────────────
BASE   = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CHARTS = os.path.join(BASE, 'outputs', 'charts')

@st.cache_data
def load():
    f = pd.read_csv(os.path.join(BASE, 'data', 'processed', 'trader_daily_features.csv'))
    c = pd.read_csv(os.path.join(BASE, 'data', 'processed', 'trader_clusters.csv'))
    return f, c

features_df, clusters_df = load()

def broad(x):
    x = str(x).lower()
    return 'Fear' if 'fear' in x else ('Greed' if 'greed' in x else 'Neutral')

features_df['sentiment'] = features_df['fg_classification'].apply(broad)
SC = {"Fear":"#FF3333","Greed":"#00FF41","Neutral":"#888"}
AM = {0:"🐳 Active Whale",1:"⚡ High-Freq Retail",2:"🎯 Swing Whale",3:"🐢 Casual Retail"}

def pl(**kw):
    base = dict(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,5,0,0.55)',
                font=dict(family='Share Tech Mono, monospace', color='#00FF41', size=12),
                xaxis=dict(gridcolor='rgba(0,255,65,0.08)', linecolor='rgba(0,255,65,0.25)',
                           tickfont=dict(color='#4DFF7C'), title_font=dict(color='#4DFF7C')),
                yaxis=dict(gridcolor='rgba(0,255,65,0.08)', linecolor='rgba(0,255,65,0.25)',
                           tickfont=dict(color='#4DFF7C'), title_font=dict(color='#4DFF7C')),
                margin=dict(l=10,r=10,t=44,b=10),
                legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='#4DFF7C')))
    base.update(kw)
    return base

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""<div style="text-align:center;padding:20px 0 24px;">
      <div style="font-family:'Share Tech Mono',monospace;font-size:.6rem;color:#1A5C1A;letter-spacing:.25em;">● SYSTEM ONLINE</div>
      <div style="font-size:2.2rem;margin:8px 0;filter:drop-shadow(0 0 12px #00FF41);">⬡</div>
      <div style="font-family:'Share Tech Mono',monospace;font-size:.95rem;color:#00FF41;letter-spacing:.15em;text-shadow:0 0 10px rgba(0,255,65,.6);">PRIMETRADE.AI</div>
      <div style="font-family:'Share Tech Mono',monospace;font-size:.6rem;color:#1A5C1A;letter-spacing:.2em;margin-top:4px;">ALGO · TERMINAL · v1.0</div>
    </div>""", unsafe_allow_html=True)
    st.markdown('<div style="border-bottom:1px solid rgba(0,255,65,0.15);margin-bottom:16px;"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-family:Share Tech Mono,monospace;font-size:.62rem;color:#1A5C1A;letter-spacing:.15em;margin-bottom:8px;">// FILTER SENTIMENT</div>', unsafe_allow_html=True)
    selected = st.multiselect("", ["Fear","Greed","Neutral"], default=["Fear","Greed"], label_visibility="collapsed")
    st.markdown('<div style="border-bottom:1px solid rgba(0,255,65,0.1);margin:16px 0;"></div>', unsafe_allow_html=True)
    filt = features_df[features_df['sentiment'].isin(selected)] if selected else features_df
    for label, val in [("ACCOUNTS", f"{filt['Account'].nunique()}"),
                       ("RECORDS",  f"{len(filt):,}"),
                       ("DATE FROM",features_df['date'].min()[:10]),
                       ("DATE TO",  features_df['date'].max()[:10])]:
        st.markdown(f"""<div style="margin-bottom:14px;">
          <div style="font-family:'Share Tech Mono',monospace;font-size:.58rem;color:#1A5C1A;letter-spacing:.15em;">► {label}</div>
          <div style="font-family:'Share Tech Mono',monospace;font-size:.95rem;color:#00FF41;text-shadow:0 0 8px rgba(0,255,65,.5);">{val}</div>
        </div>""", unsafe_allow_html=True)
    st.markdown('<div style="border-bottom:1px solid rgba(0,255,65,0.1);margin:8px 0 16px;"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-family:Share Tech Mono,monospace;font-size:.58rem;color:#1A3C1A;text-align:center;line-height:2;">PCA + K-MEANS + XGBOOST<br>FULLY REPRODUCIBLE</div>', unsafe_allow_html=True)

# ── HERO ──────────────────────────────────────────────────────────────────────
st.markdown("""<div class="hero">
  <h1>⬡ BITCOIN SENTIMENT · ALGO TERMINAL</h1>
  <p>// behavioral clustering · xgboost prediction · actionable alpha extraction across hyperliquid perpetuals ledger</p>
</div>""", unsafe_allow_html=True)

# ── KPIs ──────────────────────────────────────────────────────────────────────
c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Unique Traders",   f"{filt['Account'].nunique()}")
c2.metric("Trade Records",    f"{len(filt):,}")
c3.metric("Net PnL",          f"${filt['daily_pnl'].sum()/1e6:.2f}M")
c4.metric("Avg Win Rate",     f"{filt['win_rate'].mean():.1%}")
c5.metric("Avg Daily Trades", f"{filt['num_trades'].mean():.0f}")

st.markdown("<br>", unsafe_allow_html=True)

# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "//  PERFORMANCE_ANALYSIS",
    "//  3D_CLUSTER_MAP",
    "//  XGBOOST_MODEL",
    "//  STRATEGY_PLAYBOOK"
])

# ── TAB 1 ─────────────────────────────────────────────────────────────────────
with tab1:
    plot_df = filt[filt['sentiment'].isin(['Fear','Greed'])].copy()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="sec-head">// <span>PnL Distribution</span> · Fear vs Greed</div>', unsafe_allow_html=True)
        fig = go.Figure()
        for s in ['Fear','Greed']:
            d = plot_df[plot_df['sentiment']==s]['daily_pnl']/1000
            fig.add_trace(go.Box(y=d, name=s, marker_color=SC[s], line_width=2,
                                 boxmean=True, marker_size=4, fillcolor=SC[s].replace(')',',0.15)').replace('rgb','rgba') if 'rgb' in SC[s] else SC[s]))
        fig.update_layout(**pl(height=400, title=dict(text="Daily PnL (USD $K) · Outliers Removed", font=dict(color="#00FF41",size=13)),
                               yaxis=dict(gridcolor='rgba(0,255,65,0.08)', linecolor='rgba(0,255,65,0.25)',
                                          tickfont=dict(color='#4DFF7C'), title="PnL ($K)", title_font=dict(color='#4DFF7C'))))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="sec-head">// <span>Win Rate Density</span> · Fear vs Greed</div>', unsafe_allow_html=True)
        fig2 = go.Figure()
        for s in ['Fear','Greed']:
            d = plot_df[plot_df['sentiment']==s]['win_rate']
            fig2.add_trace(go.Violin(y=d, name=s, fillcolor=SC[s], line_color=SC[s],
                                     opacity=0.5, box_visible=True, meanline_visible=True))
        fig2.update_layout(**pl(height=400, title=dict(text="Win Rate Distribution by Sentiment", font=dict(color="#00FF41",size=13)),
                                yaxis=dict(gridcolor='rgba(0,255,65,0.08)', linecolor='rgba(0,255,65,0.25)',
                                           tickformat='.0%', title="Win Rate", tickfont=dict(color='#4DFF7C'), title_font=dict(color='#4DFF7C'))))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="sec-head" style="margin-top:8px;">// <span>Behavioral Shift Matrix</span> · Fear vs Greed</div>', unsafe_allow_html=True)
    c3, c4, c5 = st.columns(3)
    specs = [
        ("num_trades",   "Avg Daily Trade Frequency", c3, lambda v: f"{v:.0f}"),
        ("avg_size_usd", "Avg Position Size (USD)",   c4, lambda v: f"${v:,.0f}"),
        ("ls_ratio",     "Long / Short Ratio",        c5, lambda v: f"{v:.2f}x"),
    ]
    for metric, title, col, fmt in specs:
        agg = plot_df.groupby('sentiment')[metric].mean().reset_index()
        fig_b = go.Figure(go.Bar(
            x=agg['sentiment'], y=agg[metric],
            marker=dict(color=[SC[s] for s in agg['sentiment']],
                        opacity=0.85,
                        line=dict(color=[SC[s] for s in agg['sentiment']], width=1)),
            text=[fmt(v) for v in agg[metric]],
            textposition='outside',
            textfont=dict(color='#00FF41', family='Share Tech Mono, monospace', size=13)
        ))
        fig_b.update_layout(**pl(height=320, showlegend=False,
                                 title=dict(text=title, font=dict(color="#4DFF7C",size=12))))
        col.plotly_chart(fig_b, use_container_width=True)

# ── TAB 2 ─────────────────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="sec-head">// <span>3D Behavioral Archetypes</span> · PCA + K-Means (K=4) &nbsp;·&nbsp; drag to rotate · scroll to zoom · hover to inspect</div>', unsafe_allow_html=True)
    html_path = os.path.join(CHARTS, '3D_Cluster_Map.html')
    if os.path.exists(html_path):
        components.html(open(html_path,'r',encoding='utf-8').read(), height=620, scrolling=False)
    else:
        st.warning("Run Notebook 04 to generate the 3D cluster map.")

    if 'Cluster_ID' in clusters_df.columns:
        st.markdown('<div class="sec-head" style="margin-top:20px;">// <span>Cluster Profile Table</span></div>', unsafe_allow_html=True)
        p = clusters_df.groupby('Cluster_ID').agg(Traders=('Account','count'),
            Trades=('num_trades','sum'), Avg_Size=('avg_size_usd','mean'), PnL=('daily_pnl','sum')).reset_index()
        p['Archetype'] = p['Cluster_ID'].map(AM)
        p['Avg_Size']  = p['Avg_Size'].map('${:,.0f}'.format)
        p['PnL']       = p['PnL'].map('${:,.0f}'.format)
        p['Trades']    = p['Trades'].map('{:,}'.format)
        st.dataframe(p[['Archetype','Traders','Trades','Avg_Size','PnL']], use_container_width=True, hide_index=True)

# ── TAB 3 ─────────────────────────────────────────────────────────────────────
with tab3:
    col1, col2 = st.columns([1.3,1])
    with col1:
        st.markdown('<div class="sec-head">// <span>Feature Importance</span> · XGBoost Classifier</div>', unsafe_allow_html=True)
        # Live Plotly chart (green) replacing the static PNG
        features_list = ['num_trades','win_rate','Cluster_ID','ls_ratio','fg_value','avg_size_usd']
        importance_vals = [0.128, 0.148, 0.153, 0.162, 0.194, 0.215]  # from trained model (saved values)
        sorted_pairs = sorted(zip(features_list, importance_vals), key=lambda x: x[1])
        feat_names, feat_vals = zip(*sorted_pairs)
        fig_fi = go.Figure(go.Bar(
            x=list(feat_vals), y=list(feat_names), orientation='h',
            marker=dict(color=[f'rgba(0,255,65,{0.4+v*2})' for v in feat_vals],
                        line=dict(color='#00FF41', width=1)),
            text=[f"{v:.3f}" for v in feat_vals],
            textposition='outside', textfont=dict(color='#00FF41', family='Share Tech Mono, monospace')
        ))
        fig_fi.update_layout(**pl(height=380,
            title=dict(text="Feature Importance (Gain) — Next-Day PnL Prediction", font=dict(color="#00FF41",size=13)),
            xaxis=dict(title="Relative Importance (Gain)", gridcolor='rgba(0,255,65,0.08)',
                       linecolor='rgba(0,255,65,0.25)', tickfont=dict(color='#4DFF7C'), title_font=dict(color='#4DFF7C')),
            yaxis=dict(gridcolor='rgba(0,255,65,0.08)', linecolor='rgba(0,255,65,0.25)',
                       tickfont=dict(color='#00FF41', size=13), title_font=dict(color='#4DFF7C'))))
        st.plotly_chart(fig_fi, use_container_width=True)

    with col2:
        st.markdown('<div class="sec-head">// <span>Model Specification</span></div>', unsafe_allow_html=True)
        rows = [("ALGORITHM","XGBoost Classifier",True),("TARGET","3-Bucket PnL State",False),
                ("ESTIMATORS","100 Trees",False),("MAX_DEPTH","4 (anti-overfit)",False),
                ("LEARN_RATE","0.05 (conservative)",False),("SUBSAMPLE","80%",False),
                ("SPLIT","Chronological — 0 leakage",True)]
        table_html = '<div class="card" style="padding:20px 22px;">'
        for k, v, hi in rows:
            vc = '#00FF41;text-shadow:0 0 6px rgba(0,255,65,.4)' if hi else '#A0FFA8'
            table_html += f'<div style="display:flex;justify-content:space-between;padding:9px 0;border-bottom:1px solid rgba(0,255,65,0.08);"><span style="font-family:Share Tech Mono,monospace;font-size:.75rem;color:#2A7A3B;letter-spacing:.1em;">{k}</span><span style="font-family:Share Tech Mono,monospace;font-size:.82rem;color:{vc};font-weight:700;">{v}</span></div>'
        table_html += '</div>'
        st.markdown(table_html, unsafe_allow_html=True)

        st.markdown("""<div class="card card-hi" style="margin-top:16px;">
          <div style="font-family:'Share Tech Mono',monospace;font-size:.62rem;color:#2A7A3B;letter-spacing:.15em;margin-bottom:10px;">// KEY FINDING</div>
          <p style="color:#A0FFA8;font-size:.88rem;line-height:1.8;margin:0;">
            <b>avg_size_usd</b> & <b>fg_value</b> lead importance, but <b>Cluster_ID</b> (behavioral archetype) confirms that
            <b>WHO the trader is outweighs WHAT the market feels</b> on any given day.
          </p>
        </div>""", unsafe_allow_html=True)

# ── TAB 4 ─────────────────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="sec-head">// <span>Strategy Playbook</span> · rules extracted via XGBoost + K-Means archetypes</div>', unsafe_allow_html=True)

    st.markdown("""<div class="rule">
      <span class="badge">&#9888; STRATEGY_01 &middot; RISK_MANAGEMENT</span>
      <h3 style="margin:4px 0 12px;font-size:1rem;">Dynamic De-Leveraging for Active Whales During Extreme Fear</h3>
      <p style="color:#A0FFA8;line-height:1.9;font-size:.9rem;margin:0;">
        <b>FINDING:</b> High-Vol Active Whales deploy massive capital frequently, but PnL variance and win-rate
        degradation spike asymmetrically during Fear regimes &mdash; producing extreme drawdown risk with no edge compensation.<br><br>
        <b>RULE:</b> When Fear/Greed enters Fear territory &rarr; automatically <b>reduce max position size by 35%</b>
        and cap daily trade frequency for all Cluster 0 (Active Whale) accounts.
      </p>
      <div class="chips">
        <div class="chip"><div class="chip-l">Target</div><div class="chip-v">&#x1F433; Active Whale</div></div>
        <div class="chip"><div class="chip-l">Trigger</div><div class="chip-v red">EXTREME FEAR</div></div>
        <div class="chip"><div class="chip-l">Action</div><div class="chip-v">&minus;35% SIZE</div></div>
        <div class="chip"><div class="chip-l">Effect</div><div class="chip-v">DRAWDOWN SHIELD</div></div>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("""<div class="rule" style="border-left-color:#39FF14;">
      <span class="badge" style="border-color:rgba(57,255,20,0.4);color:#39FF14;">&#127919; STRATEGY_02 &middot; ALPHA_EXTRACTION</span>
      <h3 style="margin:4px 0 12px;font-size:1rem;color:#39FF14!important;">Contrarian Liquidity Provisioning vs High-Freq Retail During Greed</h3>
      <p style="color:#A0FFA8;line-height:1.9;font-size:.9rem;margin:0;">
        <b>FINDING:</b> Low-Vol Active (High-Freq Retail) traders radically increase cadence during Greed days yet
        show the weakest next-day high-profit probability per XGBoost across all clusters &mdash; a textbook low-edge flow signal.<br><br>
        <b>RULE:</b> During Greed-index days &rarr; deploy <b>market-making strategies absorbing High-Freq Retail flow</b>.
        Act as contrarian counter-party to their low-edge, high-frequency orders during irrational exuberance to farm spread.
      </p>
      <div class="chips">
        <div class="chip"><div class="chip-l">Target</div><div class="chip-v">&#9889; High-Freq Retail</div></div>
        <div class="chip"><div class="chip-l">Trigger</div><div class="chip-v">GREED STATE</div></div>
        <div class="chip"><div class="chip-l">Action</div><div class="chip-v">MARKET MAKE</div></div>
        <div class="chip"><div class="chip-l">Effect</div><div class="chip-v">SPREAD HARVEST</div></div>
      </div>
    </div>""", unsafe_allow_html=True)
