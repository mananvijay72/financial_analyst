from agents.news_fetcher import NewsAnalyzer

analyzer = NewsAnalyzer()

news_sentimen= analyzer.fetch_news_sentiment("AAPL", 2)

print(news_sentimen)