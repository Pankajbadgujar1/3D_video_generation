from pytrends.request import TrendReq

class TrendService:

    def __init__(self, geo="IN"):
        # tz=330 = IST timezone
        self.pytrends = TrendReq(hl='en-IN', tz=330)
        self.geo = geo

    # ------------------------------
    # FETCH TRENDS (SAFE VERSION)
    # ------------------------------
    def fetch_trending_searches(self):
        """
        Fetch trending searches for India safely.
        Uses today_searches which works reliably for IN.
        """

        try:
            df = self.pytrends.today_searches(pn='IN')
            keywords = df[0].tolist()

            # remove empty values
            keywords = [k for k in keywords if k and isinstance(k, str)]

            return keywords

        except Exception as e:
            print("Trend fetch failed:", e)
            # fallback list so pipeline never crashes
            return [
                "ai technology",
                "cricket news",
                "bollywood movies",
                "space discovery",
                "startup stories"
            ]

    # ------------------------------
    # CLEAN KEYWORDS
    # ------------------------------
    def clean_keywords(self, keywords):
        cleaned = []

        for k in keywords:
            k = k.strip().lower()

            if len(k) > 3 and k not in cleaned:
                cleaned.append(k)

        return cleaned

    # ------------------------------
    # SCORE KEYWORDS
    # ------------------------------
    def score_keywords(self, keywords):
        scored = []

        for i, k in enumerate(keywords):
            score = max(100 - i, 1)

            scored.append({
                "keyword": k,
                "score": score
            })

        return scored

    # ------------------------------
    # MAIN FUNCTION
    # ------------------------------
    def get_top_trends(self, limit=10):

        raw = self.fetch_trending_searches()
        cleaned = self.clean_keywords(raw)
        scored = self.score_keywords(cleaned)

        return scored[:limit]