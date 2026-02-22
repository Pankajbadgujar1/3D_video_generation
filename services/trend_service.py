from pytrends.request import TrendReq

class TrendService:

    def __init__(self):
        self.pytrends = TrendReq(hl='en-IN', tz=330)

    def fetch_trending_searches(self):

        try:
            df = self.pytrends.realtime_trending_searches(
                pn='IN',
                cat='all',
                count=20
            )

            keywords = df['title'].tolist()

            return keywords

        except Exception as e:
            print("Trend fetch failed:", e)

            # NEVER crash pipeline
            return [
                "ai technology",
                "cricket world cup",
                "space discovery",
                "future robots",
                "startup success story",
                "health technology",
                "education innovation",
                "new movie release",
                "climate change facts",
                "india economy growth"
            ]

    def clean_keywords(self, keywords):
        seen = set()
        cleaned = []

        for k in keywords:
            k = str(k).strip().lower()

            if len(k) > 3 and k not in seen:
                seen.add(k)
                cleaned.append(k)

        return cleaned

    def score_keywords(self, keywords):
        scored = []

        for i, k in enumerate(keywords):
            scored.append({
                "keyword": k,
                "score": 100 - i
            })

        return scored

    def get_top_trends(self, limit=10):

        raw = self.fetch_trending_searches()
        cleaned = self.clean_keywords(raw)
        scored = self.score_keywords(cleaned)

        return scored[:limit]