


class QuantFunctions:

    FUNCTIONS = [
    {
        "name": "fetch_stock_ohlc",
        "description": "Fetch OHLC (Open, High, Low, Close) data for a given stock symbol "
                       "from Yahoo Finance over a specified date range.",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Ticker symbol of the stock (e.g., 'NVDA', 'AAPL').",
                },
                "start": {
                    "type": "string",
                    "description": "Start date for the data in YYYY-MM-DD format.",
                },
                "end": {
                    "type": "string",
                    "description": "End date for the data in YYYY-MM-DD format.",
                }
            },
            "required": ["symbol", "start", "end"],
        }
    },
    {
        "name": "fetch_crypto_ohlc",
        "description": "Fetch OHLCV (Open, High, Low, Close, Volume) data for a given "
                       "cryptocurrency pair from Binance using ccxt.",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Crypto pair symbol in the format 'BASE/QUOTE' (e.g., 'BTC/USDT').",
                },
                "timeframe": {
                    "type": "string",
                    "description": "Time interval between data points (e.g., '1d', '1h', '15m').",
                },
                "limit": {
                    "type": "integer",
                    "description": "Number of OHLCV candles to fetch (default 200).",
                }
            },
            "required": ["symbol", "timeframe"],
        }
    }
]

        