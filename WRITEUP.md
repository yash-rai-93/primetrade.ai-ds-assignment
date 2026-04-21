# Primetrade.ai Data Science Assignment Writeup

## Methodology
To uncover patterns mapping Bitcoin market sentiment to Hyperliquid trader behavior, a rigorous and reproducible data science pipeline was constructed:
1. **Data Ingestion & Cleaning**: Processed high-frequency historical trader logs (211k+ rows) via memory-efficient chunking, resolving precise UTC UNIX timestamps, and executing an inner merge mapping daily Fear/Greed index classifications to individual trades.
2. **Feature Engineering**: Built daily ledgers for each trader, isolating critical behavioral metrics including Average Position Size (USD), Daily Trade Frequency, Long/Short Bias ratios, and exact Daily PnL mapped to explicit Win Rates.
3. **Unsupervised Clustering (Bonus 1)**: Utilized Principal Component Analysis (PCA) to decouple correlated variables, feeding into a mathematically optimized K-Means algorithm (K=4 validated via Silhouette Scores & Elbow mapping) to segment trader behavior dynamically without manual bias.
4. **Predictive Boosting (Bonus 2)**: Implemented an Extreme Gradient Boosting (XGBoost) classifier utilizing chronological time-series splits to predict future 24-hour profitability categorizations (`Loss`, `Small Win`, `High Profit`), fundamentally preventing data leakage.

## Key Insights
1. **Volatility & Sentiment Divergence**: The data actively reveals that traders experience wilder density variations in PnL and Win Rate during "Extreme Fear" days compared to Greed days, highlighting that systemic fear introduces asymmetric execution slippage and wider outcome distributions.
2. **Behavioral Archetypes**: The K-Means PCA clustering successfully mapped four concrete behavioral segments within the ledger:
   - *High-Vol Active (Whales)*: High frequency, massive USD leverage.
   - *High-Vol Passive (Swing Whales)*: Low frequency, massive USD leverage.
   - *Low-Vol Active (High-Freq Retail)*: High frequency, minimal USD sizing.
   - *Low-Vol Passive (Casual Retail)*: Low frequency, minimal USD sizing.
3. **Predictive Drivers**: The XGBoost Feature Importance plot reveals that historical structural metrics (like the computed PCA Cluster ID and historical Win Rate) massively outweigh the raw daily macro sentiment index in predicting next-day profitability. *Who* the trader is matters significantly more than *what* the market feels today.

## Actionable Strategy Recommendations

Based on the quantitative findings mapping sentiment to profitability clusters, we propose the following actionable rules of thumb for deploying capital:

### Strategy 1: Dynamic De-leveraging for 'Active Whales' During Extreme Fear
- **Finding:** 'High-Vol Active (Whales)' deploy massive capital sizes frequently, but variance in PnL and degradation in average win-rate severely spikes during Fear states, leading to highly asymmetric drawdown risk.
- **Rule of Thumb:** Implement an automated risk-management throttle for any account mathematically classified into the 'Active Whale' cluster. When the BTC Fear/Greed Index drops into the "Fear" bracket, the algorithm should **reduce maximum allowable position sizing (leverage proxy) by 35%** and artificially restrict maximum daily transaction frequencies. This explicitly prevents "tilt" overtrading and preserves capital when structural edge deteriorates.

### Strategy 2: Contrarian Liquidity Provisioning via 'High-Freq Retail' Fade
- **Finding:** The 'Low-Vol Active (High-Freq Retail)' segment radically increases their raw transaction cadence during Greed states but simultaneously exhibits the weakest predictive edge in achieving 'High Profit' outcomes next-day according to the XGBoost decision breakdown.
- **Rule of Thumb:** This establishes a highly profitable counter-party archetype. During "Greed" index days, sophisticated algorithmic trading pods should deploy **market-making (liquidity provisioning) strategies specifically targeted at absorbing the flow of 'Low-Vol Active' retail accounts**. By acting as the contrarian counter-party to their hyper-frequent, low-edge orders during irrational exuberance, institutional platforms can effectively farm the spread with mathematically reduced structural risk.
