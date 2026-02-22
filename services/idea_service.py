import httpx
import json
import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.1-8b-instant"


class IdeaService:

    def __init__(self):
        if not GROQ_API_KEY:
            raise Exception("GROQ_API_KEY missing in env")

        self.headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

    def build_prompt(self, keyword: str, video_type: str):
        return f"""
You are a professional YouTube strategist.

Topic: {keyword}
Video type: {video_type}

Generate 5 viral YouTube video ideas.

Return STRICT JSON ONLY.
No explanation.
No markdown.
No text outside JSON.

FORMAT:
{{
  "ideas":[
    {{
      "title":"...",
      "description":"...",
      "virality_score":85
    }}
  ]
}}
"""

    async def generate_ideas(self, keyword: str, video_type: str):

        payload = {
            "model": MODEL_NAME,
            "messages": [
                {"role": "system", "content": "Return ONLY valid JSON."},
                {"role": "user", "content": self.build_prompt(keyword, video_type)}
            ],
            "temperature": 0.6
        }

        try:
            async with httpx.AsyncClient(timeout=60) as client:
                response = await client.post(
                    GROQ_URL,
                    headers=self.headers,
                    json=payload
                )

            if response.status_code != 200:
                raise Exception(response.text)

            data = response.json()

            # extract content safely
            text = data["choices"][0]["message"]["content"].strip()

            return self.extract_json(text, keyword)

        except Exception as e:
            print("GROQ ERROR:", e)

            return {
                "chosen_idea": {
                    "title": f"{keyword.title()} Explained Simply",
                    "description": "Fallback used due to API error",
                    "virality_score": 60
                },
                "ideas": []
            }

    def extract_json(self, text: str, keyword: str):

        try:
            # remove accidental code blocks if model ever adds them
            text = text.replace("```json", "").replace("```", "").strip()

            start = text.index("{")
            end = text.rindex("}") + 1

            parsed = json.loads(text[start:end])

            ideas = sorted(
                parsed["ideas"],
                key=lambda x: x.get("virality_score", 0),
                reverse=True
            )

            return {
                "chosen_idea": ideas[0],
                "ideas": ideas
            }

        except Exception:
            print("JSON PARSE FAILED. RAW:", text)

            return {
                "chosen_idea": {
                    "title": f"{keyword.title()} Video Idea",
                    "description": "Model returned non-JSON output",
                    "virality_score": 55
                },
                "ideas": []
            }