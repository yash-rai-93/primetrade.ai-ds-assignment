import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import os
import logging

logger = logging.getLogger(__name__)

def preprocess_features(df: pd.DataFrame) -> (pd.DataFrame, StandardScaler):
    """Aggregate to trader lifetime level and scale behavioral features."""
    logger.info("Aggregating and scaling trader metrics for PCA...")
    
    trader_agg = df.groupby('Account').agg({
        'num_trades': 'sum',
        'avg_size_usd': 'mean',
        'daily_pnl': 'sum',
        'ls_ratio': 'mean' # Or recalculate
    }).reset_index()
    
    # In case ls_ratio is inf or na
    trader_agg.replace([np.inf, -np.inf], np.nan, inplace=True)
    trader_agg.fillna(0, inplace=True)
    
    # We clip outliers to prevent PCA distortion
    for col in ['num_trades', 'avg_size_usd', 'daily_pnl']:
        q1 = trader_agg[col].quantile(0.01)
        q99 = trader_agg[col].quantile(0.99)
        trader_agg[col] = trader_agg[col].clip(lower=q1, upper=q99)

    features = ['num_trades', 'avg_size_usd', 'daily_pnl', 'ls_ratio']
    X = trader_agg[features].copy()
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    return trader_agg, X_scaled, features

def apply_pca(X_scaled: np.ndarray, n_components: int = 3) -> (np.ndarray, PCA):
    """Apply Principal Component Analysis to reduce dimensionality."""
    logger.info(f"Applying PCA with {n_components} components...")
    pca = PCA(n_components=n_components, random_state=42)
    X_pca = pca.fit_transform(X_scaled)
    
    variance = sum(pca.explained_variance_ratio_)
    logger.info(f"Total variance explained by {n_components} components: {variance:.2%}")
    return X_pca, pca

def evaluate_kmeans(X_pca: np.ndarray, max_k: int = 10):
    """Return WCSS (Elbow) and Silhouette Scores to determine K."""
    logger.info("Evaluating optimal K for K-Means...")
    wcss = []
    silhouette_scores = []
    K_range = range(2, max_k + 1)
    
    for k in K_range:
        kmeans = KMeans(n_clusters=k, init='k-means++', random_state=42, n_init='auto')
        labels = kmeans.fit_predict(X_pca)
        wcss.append(kmeans.inertia_)
        silhouette_scores.append(silhouette_score(X_pca, labels))
        
    return K_range, wcss, silhouette_scores

def cluster_traders(trader_agg: pd.DataFrame, X_pca: np.ndarray, n_clusters: int = 4) -> pd.DataFrame:
    """Cluster traders using K-Means."""
    logger.info(f"Clustering into {n_clusters} Archetypes using K-Means...")
    kmeans = KMeans(n_clusters=n_clusters, init='k-means++', random_state=42, n_init='auto')
    
    trader_agg['Cluster_ID'] = kmeans.fit_predict(X_pca)
    
    # Map PCA coordinates for 3D plotting
    trader_agg['PCA1'] = X_pca[:, 0]
    trader_agg['PCA2'] = X_pca[:, 1]
    if X_pca.shape[1] > 2:
        trader_agg['PCA3'] = X_pca[:, 2]
        
    return trader_agg, kmeans

def plot_interactive_3d_clusters(trader_agg: pd.DataFrame):
    """Render a Plotly 3D scatter plot of the clusters."""
    if 'PCA3' not in trader_agg.columns:
        logger.warning("PCA3 not found. Cannot render 3D plot.")
        return None
        
    fig = px.scatter_3d(
        trader_agg, 
        x='PCA1', y='PCA2', z='PCA3',
        color='Cluster_ID', 
        hover_data=['Account', 'num_trades', 'avg_size_usd', 'daily_pnl'],
        color_continuous_scale=px.colors.sequential.Plasma,
        title='3D Trader Archetypes Mapping (PCA + K-Means)'
    )
    
    # Styling for premium aesthetics
    fig.update_layout(
        template='plotly_dark',
        scene=dict(
            xaxis_title='Volatility / PnL (PCA1)',
            yaxis_title='Volume Scalability (PCA2)',
            zaxis_title='Directional Bias (PCA3)'
        ),
        margin=dict(l=0, r=0, b=0, t=40)
    )
    
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'charts'))
    os.makedirs(out_dir, exist_ok=True)
    fig.write_html(os.path.join(out_dir, '3D_Cluster_Map.html'))
    logger.info("Saved 3D Plotly Map to outputs/charts/3D_Cluster_Map.html")
    
    return fig
