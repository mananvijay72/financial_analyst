import pandas as pd
from agents.data_fetcher import DataFetcher
from datetime import timedelta, datetime

class PortfolioBalancer:
    def __init__(self):
        self.fetcher = DataFetcher()

    def detect_asset_type(self, symbol):
        # crude heuristic: crypto symbols have '/' 
        return 'crypto' if '/' in symbol else 'stock'

    def get_current_prices(self, portfolio, start_date: str):
        prices = {}
        end_date = (pd.Timestamp.today() + timedelta(days=1)).strftime("%Y-%m-%d") 
        for asset in portfolio:
            symbol = asset["symbol"]
            asset_type = self.detect_asset_type(symbol)
            if asset_type == "stock":
                df = self.fetcher.fetch_stock_ohlc(symbol, start="2025-09-13", end="2025-09-14")
                if not df.empty:
                    prices[symbol] = float(df['close'].iloc[-1])
            elif asset_type == "crypto":
                df = self.fetcher.fetch_crypto_ohlc(symbol, timeframe="1d", limit=2)
                if not df.empty:
                    prices[symbol] = float(df['close'].iloc[-1])
        return prices

    def rebalance(self, portfolio_json, target_weights=None, start_date=None):
        """
        portfolio_json: [{"symbol": "AAPL", "quantity": 10}, ...]
        target_weights: {"AAPL": 0.5, "BTC/USDT": 0.5} (optional: default equal weight)
        price_date: 'YYYY-MM-DD' for current price (default: today)
        """
        if start_date is None:
            start_date = pd.Timestamp.today().strftime("%Y-%m-%d")
        portfolio = portfolio_json
        symbols = [a["symbol"] for a in portfolio]

        # Get current prices
        prices = self.get_current_prices(portfolio, start_date)

        # Compute current values and portfolio value
        current_vals = {s: next(a["quantity"] for a in portfolio if a["symbol"] == s) * prices.get(s, 0) for s in symbols}
        total_value = sum(current_vals.values())

        # Set equal weights if not specified
        N = len(symbols)
        if target_weights is None:
            target_weights = {s: 1.0 / N for s in symbols}

        # Calculate target value for each asset
        target_vals = {s: total_value * target_weights[s] for s in symbols}

        # Compute buy/sell difference (target - current)
        plan = []
        for s in symbols:
            diff_value = target_vals[s] - current_vals[s]
            price = prices.get(s, 1e-8)  # avoid div zero
            qty = diff_value / price if price > 0 else 0
            action = "buy" if qty > 0 else "sell" if qty < 0 else "hold"
            plan.append({
                "symbol": s,
                "current_qty": next(a["quantity"] for a in portfolio if a["symbol"] == s),
                "target_qty": target_vals[s] / price if price > 0 else 0,
                "to_trade_qty": abs(round(qty, 4)),
                "action": action
            })

        return {
            "total_portfolio_value": round(total_value, 2),
            "prices": prices,
            "plan": plan
        }
