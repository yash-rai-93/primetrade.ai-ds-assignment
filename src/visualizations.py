import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import scipy.stats as stats
import logging
import os
import matplotlib.ticker as ticker

logger = logging.getLogger(__name__)

# Premium Styling Setup
plt.style.use('dark_background')
sns.set_theme(style="darkgrid", rc={
    "axes.facecolor": "#121212",
    "figure.facecolor": "#121212",
    "grid.color": "#2A2A2A",
    "axes.edgecolor": "#333333",
    "text.color": "#E0E0E0",
    "axes.labelcolor": "#E0E0E0",
    "xtick.color": "#E0E0E0",
    "ytick.color": "#E0E0E0",
    "font.size": 14,
    "axes.titlesize": 18,
    "axes.labelsize": 16,
    "xtick.labelsize": 14,
    "ytick.labelsize": 14,
    "legend.fontsize": 14,
    "legend.title_fontsize": 16
})

# Sophisticated Palettes
SENTIMENT_COLORS = {"Fear": "#FF4C4C", "Greed": "#4CAF50", "Neutral": "#888888"}
SEGMENT_COLORS = {"High-Vol Active (Whales)": "#FFD700", 
                  "Low-Vol Active (High-Freq Retail)": "#00BFFF",
                  "High-Vol Passive (Swing Whales)": "#FF8C00",
                  "Low-Vol Passive (Casual Retail)": "#B0C4DE"}

def _save_plot(fig, filename):
    """Internal helper to save charts to the designated outputs dir."""
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'charts'))
    os.makedirs(out_dir, exist_ok=True)
    filepath = os.path.join(out_dir, filename)
    fig.savefig(filepath, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    logger.info(f"Saved chart to {filepath}")

def plot_performance_by_sentiment(df: pd.DataFrame):
    """Plot PnL, Win Rate between Fear and Greed days with premium labeling."""
    def _broad_sentiment(x):
        if pd.isna(x): return 'Neutral'
        x = str(x).lower()
        if 'fear' in x: return 'Fear'
        if 'greed' in x: return 'Greed'
        return 'Neutral'
        
    df['broad_sentiment'] = df['fg_classification'].apply(_broad_sentiment)
    plot_df = df[df['broad_sentiment'].isin(['Fear', 'Greed'])].copy()
    
    if plot_df.empty: return
        
    fig, axes = plt.subplots(1, 2, figsize=(20, 8))
    fig.suptitle('Trader Performance Discrepancy: Fear vs. Greed', fontsize=24, fontweight='bold', y=1.05)
    
    # 1. PnL Comparison
    sns.boxplot(data=plot_df, x='broad_sentiment', y='daily_pnl', ax=axes[0], 
                showfliers=False, palette=SENTIMENT_COLORS, width=0.5, linewidth=2)
    axes[0].set_title('Daily Net PnL Distribution (Outliers Removed)', pad=20)
    axes[0].set_xlabel('Market Sentiment', labelpad=15)
    axes[0].set_ylabel('Daily Profit & Loss (USD)', labelpad=15)
    axes[0].yaxis.set_major_formatter(ticker.StrMethodFormatter('${x:,.0f}'))
    
    # Annotate medians for clarity
    medians = plot_df.groupby('broad_sentiment')['daily_pnl'].median()
    for tick, label in enumerate(axes[0].get_xticklabels()):
        med_val = medians.get(label.get_text(), 0)
        axes[0].text(tick, med_val, f'Median:\n${med_val:,.0f}', 
                     horizontalalignment='center', color='white', weight='bold', fontsize=12,
                     bbox=dict(facecolor='#222222', alpha=0.8, edgecolor='none', boxstyle='round,pad=0.3'))

    # 2. Win Rate Comparison
    sns.kdeplot(data=plot_df, x='win_rate', hue='broad_sentiment', ax=axes[1], 
                fill=True, palette=SENTIMENT_COLORS, common_norm=False, linewidth=3, alpha=0.4)
    axes[1].set_title('Win Rate Density Distribution', pad=20)
    axes[1].set_xlabel('Win Rate (Percentage of Winning Trades)', labelpad=15)
    axes[1].set_ylabel('Density (Concentration of Traders)', labelpad=15)
    axes[1].xaxis.set_major_formatter(ticker.PercentFormatter(1.0))
    
    # Annotate means
    means = plot_df.groupby('broad_sentiment')['win_rate'].mean()
    y_max = axes[1].get_ylim()[1]
    for idx, (sent, mean_val) in enumerate(means.items()):
        axes[1].axvline(mean_val, color=SENTIMENT_COLORS[sent], linestyle='--', linewidth=2)
        axes[1].text(mean_val + 0.02, y_max * (0.8 - idx*0.1), f'{sent} Avg:\n{mean_val:.1%}', 
                     color=SENTIMENT_COLORS[sent], weight='bold')

    plt.tight_layout()
    _save_plot(fig, 'performance_by_sentiment.png')

def plot_behavioral_shifts(df: pd.DataFrame):
    """Analyze shifts in frequency, bias, and sizing based on sentiment."""
    def _broad_sentiment(x):
        if pd.isna(x): return 'Neutral'
        x = str(x).lower()
        if 'fear' in x: return 'Fear'
        if 'greed' in x: return 'Greed'
        return 'Neutral'
        
    df['broad_sentiment'] = df['fg_classification'].apply(_broad_sentiment)
    plot_df = df[df['broad_sentiment'].isin(['Fear', 'Greed'])].copy()
    
    if plot_df.empty: return

    fig, axes = plt.subplots(1, 3, figsize=(24, 8))
    fig.suptitle('Trader Behavioral Shifts Across Market Sentiment', fontsize=24, fontweight='bold', y=1.05)

    # 1. Trade Frequency
    freq_plot = sns.barplot(data=plot_df, x='broad_sentiment', y='num_trades', estimator=np.mean, 
                            errorbar=None, ax=axes[0], palette=SENTIMENT_COLORS, edgecolor='#555555', linewidth=2)
    axes[0].set_title('Average Trades Per Day', pad=15)
    axes[0].set_xlabel('Sentiment')
    axes[0].set_ylabel('Count of Transactions')
    axes[0].bar_label(freq_plot.containers[0], fmt='%.1f Trades', padding=5, color='white', weight='bold', fontsize=14)

    # 2. Bias (Long/Short Ratio)
    plot_df['ls_ratio_clipped'] = plot_df['ls_ratio'].clip(upper=5)
    sns.boxplot(data=plot_df, x='broad_sentiment', y='ls_ratio_clipped', ax=axes[1], 
                showfliers=False, palette=SENTIMENT_COLORS, width=0.5, linewidth=2)
    axes[1].set_title('Directional Bias (Long/Short Ratio)', pad=15)
    axes[1].set_xlabel('Sentiment')
    axes[1].set_ylabel('Ratio ( > 1.0 indicates Long Bias)')
    axes[1].axhline(1.0, ls='--', color='white', linewidth=2, label='Neutral Bias (1.0)')
    axes[1].legend()

    # 3. Position Sizing
    size_plot = sns.barplot(data=plot_df, x='broad_sentiment', y='avg_size_usd', estimator=np.mean, 
                            errorbar=None, ax=axes[2], palette=SENTIMENT_COLORS, edgecolor='#555555', linewidth=2)
    axes[2].set_title('Average Position Size (USD)', pad=15)
    axes[2].set_xlabel('Sentiment')
    axes[2].set_ylabel('Volume (USD)')
    axes[2].yaxis.set_major_formatter(ticker.StrMethodFormatter('${x:,.0f}'))
    
    # Format bar labels for USD
    for container in size_plot.containers:
        labels = [f"${val:,.0f}" for val in container.datavalues]
        axes[2].bar_label(container, labels=labels, padding=5, color='white', weight='bold', fontsize=14)

    plt.tight_layout()
    _save_plot(fig, 'behavioral_shifts.png')

def segment_traders_and_plot(df: pd.DataFrame):
    """Identify and plot behavioral archetypes with clear annotations."""
    trader_agg = df.groupby('Account').agg({
        'num_trades': 'sum',
        'avg_size_usd': 'mean',
        'daily_pnl': 'sum'
    }).reset_index()
    
    size_median = trader_agg['avg_size_usd'].median()
    freq_median = trader_agg['num_trades'].median()
    
    def apply_segment(row):
        if row['avg_size_usd'] > size_median and row['num_trades'] > freq_median:
            return 'High-Vol Active (Whales)'
        elif row['avg_size_usd'] <= size_median and row['num_trades'] > freq_median:
            return 'Low-Vol Active (High-Freq Retail)'
        elif row['avg_size_usd'] > size_median and row['num_trades'] <= freq_median:
            return 'High-Vol Passive (Swing Whales)'
        else:
            return 'Low-Vol Passive (Casual Retail)'
            
    trader_agg['Segment'] = trader_agg.apply(apply_segment, axis=1)
    
    fig, ax = plt.subplots(figsize=(14, 10))
    
    sns.scatterplot(
        data=trader_agg, 
        x='num_trades', 
        y='avg_size_usd', 
        hue='Segment', 
        palette=SEGMENT_COLORS, 
        s=150,           # Much larger points
        alpha=0.8,       # High visibility
        edgecolor='white',
        linewidth=0.5,
        ax=ax
    )
    
    ax.set_xscale('log')
    ax.set_yscale('log')
    
    # Format axes to be highly readable
    ax.xaxis.set_major_formatter(ticker.ScalarFormatter())
    ax.yaxis.set_major_formatter(ticker.StrMethodFormatter('${x:,.0f}'))
    
    ax.set_title('Trader Segmentation Map: Capital Scalability vs. Velocity', fontsize=22, fontweight='bold', pad=20)
    ax.set_xlabel('Total Lifetime Trades Executed (Log Scale)', fontsize=16, labelpad=15)
    ax.set_ylabel('Average Executed Trade Size (USD Log Scale)', fontsize=16, labelpad=15)
    
    # Draw Quadrant Division Lines
    ax.axvline(freq_median, color='white', linestyle='--', linewidth=2, alpha=0.5)
    ax.axhline(size_median, color='white', linestyle='--', linewidth=2, alpha=0.5)
    
    # Annotate Quadrant Counts
    seg_counts = trader_agg['Segment'].value_counts()
    for segment, color in SEGMENT_COLORS.items():
        count = seg_counts.get(segment, 0)
        # We find median x and y of each segment to place text nicely
        seg_data = trader_agg[trader_agg['Segment'] == segment]
        if not seg_data.empty:
            x_pos = seg_data['num_trades'].median()
            y_pos = seg_data['avg_size_usd'].median()
            ax.text(x_pos, y_pos, f"{segment}\n(n={count})", 
                    color='black', weight='bold', fontsize=12, horizontalalignment='center',
                    bbox=dict(facecolor=color, alpha=0.9, boxstyle='round,pad=0.5', edgecolor='white'))
            
    # Remove default legend because labels are overlaid
    ax.legend_.remove()
    
    plt.tight_layout()
    _save_plot(fig, 'trader_segments.png')
    
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'tables'))
    os.makedirs(out_dir, exist_ok=True)
    trader_agg.to_csv(os.path.join(out_dir, 'trader_segments.csv'), index=False)
    
    return trader_agg
