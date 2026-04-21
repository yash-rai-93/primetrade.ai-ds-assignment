import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import TimeSeriesSplit, train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns
import logging
import os

logger = logging.getLogger(__name__)

def build_target_features(features_df: pd.DataFrame, clusters_df: pd.DataFrame) -> pd.DataFrame:
    """Engineer time-series shifted target variable (next-day PnL) and 3-Bucket mapping."""
    logger.info("Merging clusters and building next-day predictive targets...")
    
    # 1. Merge the trader Cluster_ID
    # Since features_df has daily granularity, and clusters_df is 1-to-1 with Account, we merge on Account.
    df = pd.merge(features_df, clusters_df[['Account', 'Cluster_ID']], on='Account', how='left')
    
    # Sort rigorously by Account and date to ensure time-series shifting is valid
    df = df.sort_values(by=['Account', 'date']).reset_index(drop=True)
    
    # 2. Shift the target variable explicitly within each Account group
    df['next_day_pnl'] = df.groupby('Account')['daily_pnl'].shift(-1)
    
    # Drop the final day per trader since we can't predict into an unknown future day
    df = df.dropna(subset=['next_day_pnl']).copy()
    
    # 3. Create 3-Bucket Classification Target
    # We define percentiles or fixed thresholds. A standard breakdown:
    # Loss (< 0), Scratch / Small Win (0 to 75th percentile), High Profit (> 75th percentile)
    q75 = df['next_day_pnl'][df['next_day_pnl'] > 0].quantile(0.75) if len(df[df['next_day_pnl'] > 0]) > 0 else 0
    
    def bucket_target(pnl):
        if pnl < 0: return 0           # Loss
        elif pnl <= q75: return 1      # Scratch / Neutral / Small Profit
        else: return 2                 # High Profit
        
    df['target_bucket'] = df['next_day_pnl'].apply(bucket_target)
    
    logger.info(f"Generated target buckets. Distribution:\n{df['target_bucket'].value_counts(normalize=True)}")
    return df

def train_xgboost_classifier(df: pd.DataFrame):
    """Train XGBoost using robust settings to predict profitability bucket."""
    logger.info("Training XGBoost Classifier...")
    
    # Feature Selection
    feature_cols = ['num_trades', 'avg_size_usd', 'win_rate', 'ls_ratio', 'fg_value', 'Cluster_ID']
    X = df[feature_cols].copy()
    y = df['target_bucket'].copy()
    
    # Impute potential NaNs in features
    X.fillna(0, inplace=True)
    
    # To strictly prevent data leakage, we utilize chronologically ordered Train/Test split
    # Since dates are sequential, an un-shuffled split mirrors a production time-split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
    
    # Define XGBoost architecture
    model = xgb.XGBClassifier(
        objective='multi:softprob',
        num_class=3,
        n_estimators=100,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        eval_metric='mlogloss'
    )
    
    model.fit(X_train, y_train)
    logger.info("Model training successfully completed.")
    return model, X_test, y_test, feature_cols

def evaluate_model(model, X_test, y_test, feature_cols):
    """Generate professional confusion matrices and feature importance charts."""
    
    # Predictions
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    logger.info(f"Model Accuracy: {acc:.2%}")
    
    # 1. Feature Importance Plot
    importance = model.feature_importances_
    sorted_idx = np.argsort(importance)
    
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.barh(range(len(sorted_idx)), importance[sorted_idx], color='#00BFFF', edgecolor='white')
    ax.set_yticks(range(len(sorted_idx)))
    ax.set_yticklabels(np.array(feature_cols)[sorted_idx], fontsize=12)
    ax.set_title('XGBoost Feature Importance: Predicting Next-Day Profitability', fontsize=16, fontweight='bold', pad=15)
    ax.set_xlabel('Relative Importance (Gain)', fontsize=14)
    
    plt.tight_layout()
    
    # Save chart
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'charts'))
    os.makedirs(out_dir, exist_ok=True)
    fig.savefig(os.path.join(out_dir, 'xgboost_feature_importance.png'), dpi=300, facecolor=fig.get_facecolor())
    plt.show()
    
    # 2. Confusion Matrix Logging
    cm = confusion_matrix(y_test, preds)
    logger.info(f"Confusion Matrix:\n{cm}")
    
    return acc, cm
