import yfinance as yf
import pandas as pd
import ccxt
from datetime import datetime


class DataFetcher:

    def __init__(self):
        pass

    def fetch_stock_ohlc(self, symbol: str, start: str, end: str) -> pd.DataFrame:
        """
        Fetch OHLCV data for stocks using Yahoo Finance.
        """
        print(f"Fetching stock OHLC for {symbol} from {start} to {end}")
        result = yf.download(symbol, start=start, end=end)
        result.columns = [col[0].lower() for col in result.columns]
        print(f"Fetched {len(result)} rows of stock OHLC for {symbol}")
        return result


    def fetch_crypto_ohlc(self, symbol: str, timeframe: str = "1d", limit: int = 200) -> pd.DataFrame:
        """
        Fetch OHLCV data for crypto using Binance via ccxt.
        symbol: e.g. "BTC/USDT"
        timeframe: e.g. "1d", "1h", "15m"
        limit: number of candles
        """
        exchange = ccxt.binance()
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)

        df = pd.DataFrame(
            ohlcv,
            columns=["timestamp", "open", "high", "low", "close", "volume"]
        )
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        print(f"Fetched {len(df)} rows of crypto OHLC for {symbol} ({timeframe})")
        return df




