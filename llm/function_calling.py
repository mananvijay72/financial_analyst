from agents.data_fetcher import DataFetcher


class FunctionCalling:

    def __init__(self):
        self.data_fetcher = DataFetcher()
        self.fetch_stock_ohlc = self.data_fetcher.fetch_stock_ohlc
        self.fetch_crypto_ohlc = self.data_fetcher.fetch_crypto_ohlc

    
    def call_function(self, func_name: str, args: dict):
        if func_name == "fetch_stock_ohlc":
            return self.fetch_stock_ohlc(**args)
        elif func_name == "fetch_crypto_ohlc":
            return self.fetch_crypto_ohlc(**args)
        else:
            raise ValueError(f"Function {func_name} not recognized.")