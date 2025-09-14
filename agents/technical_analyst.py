import pandas as pd
import numpy as np


class TechnicalAnalyst():
    def analyze(self, price_data):
        print("Price Data:", price_data.head())
        window_ma = min(20, len(price_data))
        window_rsi = min(14, len(price_data))
        ma = self.compute_ma(df=price_data, window=window_ma)
        rsi = self.compute_rsi(df=price_data, window=window_rsi)
        var = self.compute_var(df=price_data)
        return {'Moving Average': ma, 'Relative Strength Index': rsi, "Value at Risk": var}
    

    def compute_ma(self, df: pd.DataFrame, window: int) -> pd.Series:
        return df['close'].rolling(window).mean()

    def compute_rsi(self,  df: pd.DataFrame, window: int) -> pd.Series:
        delta = df['close'].diff()
        gain = delta.clip(lower=0).rolling(window).mean()
        loss = -delta.clip(upper=0).rolling(window).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def compute_var(self, df: pd.DataFrame, confidence_level: float = 0.95) -> float:
        """
        Compute Value at Risk (VaR) using Historical Simulation.

        Args:
            df (pd.DataFrame): Must contain 'close' prices.
            confidence_level (float): Confidence level (e.g., 0.95 for 95%).

        Returns:
            float: VaR as a positive number (expected worst loss).
        """
        # Compute daily returns
        returns = df['close'].pct_change().dropna()

        # Calculate quantile
        alpha = 1 - confidence_level
        var = np.percentile(returns, 100 * alpha)  # e.g. 5th percentile for 95% CL

        return abs(var)

