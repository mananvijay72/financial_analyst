from newspaper import Article
from transformers import pipeline
import feedparser
from statistics import mean


class NewsAnalyzer:

    def __init__(self):
        pass

    def fetch_news_sentiment(self, symbol: str, max_articles: int = 10):
        """
        Fetch recent news for a symbol (from Yahoo Finance news feed) and analyze sentiment.
        """
        feed_url = f"https://news.google.com/rss/search?q={symbol}"
        feed = feedparser.parse(feed_url)

        results = []
        classifier = pipeline("sentiment-analysis")

        for entry in feed.entries[:max_articles]:
            try:
                article = Article(entry.link)
                article.download()
                article.parse()
                content = article.text[:2000]  # limit size for transformer
                sentiment = classifier(content[:512])[0]  # take snippet
                results.append({
                    "title": entry.title,
                    "link": entry.link,
                    "sentiment": sentiment
                })
            except Exception as e:
                results.append({"title": entry.title, "link": entry.link, "error": str(e)})

        aggregated_res = self.aggregate_sentiment(results)
        print(f"Aggregated sentiment for {symbol}: {aggregated_res}")

        return results, aggregated_res



    def aggregate_sentiment(self, sentiments: list) -> dict:
        if not sentiments:
            return {"sentiment_index": 0.0, "avg_confidence": 0.0, "count": 0, "distribution": {}}

        scores = []
        distribution = {"positive": 0, "negative": 0, "neutral": 0}

        for s in sentiments:
            label = s["sentiment"]["label"].upper()
            score = s["sentiment"]["score"]

            if label == "POSITIVE":
                scores.append(score)        # positive contribution
                distribution["positive"] += 1
            elif label == "NEGATIVE":
                scores.append(-score)       # negative contribution
                distribution["negative"] += 1
            else:  # Neutral
                scores.append(0.0)
                distribution["neutral"] += 1

        sentiment_index = mean(scores)  # aggregate to single index
        avg_confidence = mean(s["sentiment"]["score"] for s in sentiments)

        return {
            "sentiment_index": round(sentiment_index, 3),
            "avg_confidence": round(avg_confidence, 3),
            "count": len(sentiments),
            "distribution": distribution,
        }
