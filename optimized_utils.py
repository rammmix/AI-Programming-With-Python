"""
Optimized utility functions for data science notebooks.
This module provides performance-optimized functions for common data operations.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional, Dict, Any, List
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')

# Set optimized matplotlib parameters
plt.rcParams['figure.max_open_warning'] = 0
plt.rcParams['figure.dpi'] = 100  # Reduce DPI for faster rendering
plt.rcParams['savefig.dpi'] = 100

def load_pokemon_data(filepath: str = './data/pokemon.csv') -> pd.DataFrame:
    """
    Optimized loading of Pokemon dataset with proper data types.
    
    Args:
        filepath: Path to the Pokemon CSV file
        
    Returns:
        Optimized DataFrame with proper dtypes
    """
    # Define optimal data types for Pokemon dataset
    dtype_dict = {
        'id': 'int32',
        'name': 'string',
        'generation_id': 'int8',
        'evolution_chain_id': 'int32',
        'type_1': 'category',
        'type_2': 'category',
        'height_m': 'float32',
        'weight_kg': 'float32',
        'ability_1': 'category',
        'ability_2': 'category',
        'ability_hidden': 'category',
        'total_points': 'int16',
        'hp': 'int8',
        'attack': 'int8',
        'defense': 'int8',
        'sp_attack': 'int8',
        'sp_defense': 'int8',
        'speed': 'int8',
        'is_legendary': 'boolean'
    }
    
    try:
        df = pd.read_csv(
            filepath,
            dtype=dtype_dict,
            low_memory=False,
            na_values=['', 'NA', 'N/A', 'null', 'NULL']
        )
        
        # Optimize memory usage
        df = df.convert_dtypes()
        
        return df
    except FileNotFoundError:
        # Fallback to basic loading if file not found
        return pd.read_csv(filepath)

def load_stock_data(filepaths: Dict[str, str]) -> pd.DataFrame:
    """
    Optimized loading of multiple stock datasets.
    
    Args:
        filepaths: Dictionary mapping stock names to file paths
        
    Returns:
        Combined DataFrame with all stock data
    """
    stock_data = {}
    
    for name, filepath in filepaths.items():
        try:
            df = pd.read_csv(
                filepath,
                index_col=['Date'],
                parse_dates=True,
                usecols=['Date', 'Adj Close'],
                dtype={'Adj Close': 'float32'},
                low_memory=False
            )
            df.rename(columns={'Adj Close': f'{name}_stock'}, inplace=True)
            stock_data[name] = df
        except FileNotFoundError:
            print(f"Warning: {filepath} not found, skipping {name}")
            continue
    
    if not stock_data:
        raise FileNotFoundError("No stock data files found")
    
    # Create date range for consistent indexing
    all_dates = set()
    for df in stock_data.values():
        all_dates.update(df.index)
    
    dates = pd.date_range(min(all_dates), max(all_dates), freq='D')
    combined_df = pd.DataFrame(index=dates)
    
    # Join all stock data
    for name, df in stock_data.items():
        combined_df = combined_df.join(df, how='left')
    
    return combined_df

def create_optimized_plot(figsize: tuple = (8, 6), dpi: int = 100) -> tuple:
    """
    Create an optimized matplotlib figure.
    
    Args:
        figsize: Figure size tuple
        dpi: DPI for the figure
        
    Returns:
        Tuple of (fig, ax) for plotting
    """
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    return fig, ax

def optimize_dataframe_memory(df: pd.DataFrame) -> pd.DataFrame:
    """
    Optimize DataFrame memory usage by converting to appropriate dtypes.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Memory-optimized DataFrame
    """
    original_memory = df.memory_usage(deep=True).sum()
    
    # Convert object columns to category if they have low cardinality
    for col in df.select_dtypes(include=['object']).columns:
        if df[col].nunique() / len(df) < 0.5:  # Less than 50% unique values
            df[col] = df[col].astype('category')
    
    # Convert integer columns to smaller types
    for col in df.select_dtypes(include=['int64']).columns:
        if df[col].min() >= 0:
            if df[col].max() < 255:
                df[col] = df[col].astype('uint8')
            elif df[col].max() < 65535:
                df[col] = df[col].astype('uint16')
            elif df[col].max() < 4294967295:
                df[col] = df[col].astype('uint32')
        else:
            if df[col].min() > -128 and df[col].max() < 127:
                df[col] = df[col].astype('int8')
            elif df[col].min() > -32768 and df[col].max() < 32767:
                df[col] = df[col].astype('int16')
            elif df[col].min() > -2147483648 and df[col].max() < 2147483647:
                df[col] = df[col].astype('int32')
    
    # Convert float columns to float32 if precision allows
    for col in df.select_dtypes(include=['float64']).columns:
        df[col] = df[col].astype('float32')
    
    optimized_memory = df.memory_usage(deep=True).sum()
    reduction = (original_memory - optimized_memory) / original_memory * 100
    
    print(f"Memory usage reduced by {reduction:.1f}% ({original_memory/1024/1024:.1f}MB -> {optimized_memory/1024/1024:.1f}MB)")
    
    return df

def efficient_rolling_mean(data: pd.Series, window: int) -> pd.Series:
    """
    Efficiently compute rolling mean using optimized pandas operations.
    
    Args:
        data: Input time series data
        window: Rolling window size
        
    Returns:
        Rolling mean series
    """
    return data.rolling(window=window, min_periods=1).mean()

def batch_plot_optimization(plots: List[callable], figsize: tuple = (12, 8)) -> None:
    """
    Optimize multiple plots by batching them in a single figure.
    
    Args:
        plots: List of plotting functions
        figsize: Figure size for the combined plot
    """
    n_plots = len(plots)
    cols = min(3, n_plots)
    rows = (n_plots + cols - 1) // cols
    
    fig, axes = plt.subplots(rows, cols, figsize=figsize)
    if n_plots == 1:
        axes = [axes]
    elif rows == 1:
        axes = axes.reshape(1, -1)
    
    for i, plot_func in enumerate(plots):
        row = i // cols
        col = i % cols
        ax = axes[row, col] if rows > 1 else axes[col]
        plot_func(ax)
    
    # Hide unused subplots
    for i in range(n_plots, rows * cols):
        row = i // cols
        col = i % cols
        if rows > 1:
            axes[row, col].set_visible(False)
        else:
            axes[col].set_visible(False)
    
    plt.tight_layout()
    plt.show()
