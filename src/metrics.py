import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def calculate_daily_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate daily PnL and Win Rate per trader."""
    logger.info("Calculating Daily Performance Metrics...")
    
    def calc_metrics(group):
        pnl = group['Closed PnL'].sum()
        
        # Only trades with non-zero PnL are evaluated for Win Rate 
        closed_positions = group[group['Closed PnL'] != 0]
        if len(closed_positions) == 0:
            win_rate = np.nan
        else:
            win_rate = (closed_positions['Closed PnL'] > 0).sum() / len(closed_positions)
            
        return pd.Series({'daily_pnl': pnl, 'win_rate': win_rate})
        
    perf_df = df.groupby(['Account', 'date']).apply(calc_metrics).reset_index()
    return perf_df

def calculate_behavioral_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate Average trade size, Long/Short ratio, Trades per day."""
    logger.info("Calculating Daily Behavioral Metrics...")
    
    def calc_behavior(group):
        avg_trade_size = group['Size USD'].mean()
        num_trades = len(group)
        
        # Long/Short ratio (using 'Side' == 'BUY' vs 'SELL')
        # Capitalization matching from EDA string literal
        buy_count = (group['Side'].str.upper() == 'BUY').sum()
        sell_count = (group['Side'].str.upper() == 'SELL').sum()
        
        ls_ratio = buy_count / sell_count if sell_count > 0 else float(buy_count)
        
        return pd.Series({
            'avg_size_usd': avg_trade_size,
            'num_trades': num_trades,
            'ls_ratio': ls_ratio
        })
        
    behav_df = df.groupby(['Account', 'date']).apply(calc_behavior).reset_index()
    return behav_df

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Master function orchestrating metric construction along with sentiment tracking."""
    perf_df = calculate_daily_performance(df)
    behav_df = calculate_behavioral_metrics(df)
    
    final_df = pd.merge(perf_df, behav_df, on=['Account', 'date'], how='inner')
    
    # Restore sentiment features into the daily aggregation
    if 'fg_value' in df.columns:
        sentiment = df.groupby(['Account', 'date'])[['fg_value', 'fg_classification']].first().reset_index()
        final_df = pd.merge(final_df, sentiment, on=['Account', 'date'], how='left')
        
    return final_df
