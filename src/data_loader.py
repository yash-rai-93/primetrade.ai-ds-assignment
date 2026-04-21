import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_fear_greed(path: str) -> pd.DataFrame:
    """Load and process Fear and Greed Index data."""
    logger.info(f"Loading Fear & Greed Index from {path}")
    fg_df = pd.read_csv(path)
    
    # Quality check metrics
    missing = fg_df.isna().sum().sum()
    dups = fg_df.duplicated().sum()
    logger.info(f"Fear/Greed Data - Shape: {fg_df.shape}, Missing: {missing}, Duplicates: {dups}")
    
    # Convert date string to datetime
    fg_df['date'] = pd.to_datetime(fg_df['date'])
    
    # Sort and drop duplicates for cleanliness
    fg_df = fg_df.drop_duplicates().sort_values('date').reset_index(drop=True)
    return fg_df

def load_trader_data_chunked(path: str, chunk_size: int = 50000) -> pd.DataFrame:
    """Load historical trader data in chunks, managing memory efficiently."""
    logger.info(f"Loading Historical Trader Data in chunks of {chunk_size} from {path}")
    
    chunks = []
    total_missing = 0
    total_duplicates = 0
    
    try:
        # Use iterating over chunks
        for i, chunk in enumerate(pd.read_csv(path, chunksize=chunk_size)):
            # Tracking metrics per chunk
            total_missing += chunk.isna().sum().sum()
            total_duplicates += chunk.duplicated().sum()
            
            # Since chunking preserves memory, we can do early dtype conversions to save footprint
            # Handle potential messy data - drop rows without 'Timestamp'
            if 'Timestamp' in chunk.columns:
                chunk = chunk.dropna(subset=['Timestamp'])
            
            # Timezone extraction: 'Timestamp' column in ms implies pure UTC. 
            # We convert to a UTC datetime and extract 'date' to align with the FG index
            chunk['datetime_utc'] = pd.to_datetime(chunk['Timestamp'], unit='ms', utc=True)
            chunk['date'] = pd.to_datetime(chunk['datetime_utc'].dt.date)
            
            chunks.append(chunk)
            if i % 2 == 0:
                logger.info(f"Processed {(i+1)*chunk_size} rows...")
                
    except Exception as e:
        logger.error(f"Error during chunking process: {e}")
        raise
        
    combined_df = pd.concat(chunks, ignore_index=True)
    
    # Final global duplicate check (if chunks overlap)
    combined_dups = combined_df.duplicated().sum()
    if combined_dups > 0:
        logger.info(f"Found {combined_dups} global duplicates. Dropping them.")
        combined_df = combined_df.drop_duplicates()
        
    logger.info(f"Finished loading Trader Data. Total Rows: {len(combined_df)}, Missing: {total_missing}, Total Block Duplicates: {total_duplicates}")
    return combined_df

def merge_datasets(trader_df: pd.DataFrame, fg_df: pd.DataFrame) -> pd.DataFrame:
    """Merge trader dataset with fear greed index at the daily level."""
    logger.info("Merging Trader Data with Fear/Greed Index on 'date'...")
    # Both datasets now have 'date' formatted as datetime64[ns]
    merged_df = pd.merge(trader_df, fg_df[['date', 'value', 'classification']], 
                         on='date', 
                         how='inner') # Use inner or left based on use-case; let's stick to inner to only model days with sentiment
                         
    merged_df.rename(columns={'value': 'fg_value', 'classification': 'fg_classification'}, inplace=True)
    logger.info(f"Merge successful. Final merged dimensions: {merged_df.shape}")
    
    return merged_df
