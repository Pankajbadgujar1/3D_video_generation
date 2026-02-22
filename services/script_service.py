import httpx
import json
import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.1-8b-instant"


class ScriptService:

    def __init__(self):
        if not GROQ_API_KEY:
            raise Exception("GROQ_API_KEY missing in .env")

        self.headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

    def build_prompt(self, title: str, description: str, video_type: str):

        duration_note = (
            "Total duration about 45-60 seconds."
            if video_type == "short"
            else "Total duration about 3-5 minutes."
        )

        return f"""
You are a professional YouTube scriptwriter.

Video title: {title}
Idea description: {description}
Video type: {video_type}

Create a production-ready script.

Return ONLY JSON.
No markdown.
No explanations.

Include:
- hook
- narration
- scenes (each with visual, duration, image_prompt, video_prompt)
- subtitles

{duration_note}

FORMAT:
{{
  "hook":"...",
  "narration":"...",
  "scenes":[
    {{
      "scene":1,
      "visual":"...",
      "duration":5,
      "image_prompt":"...",
      "video_prompt":"..."
    }}
  ],
  "subtitles":["..."]
}}
"""

    async def generate_script(self, title: str, description: str, video_type: str):

        payload = {
            "model": MODEL_NAME,
            "messages": [
                {"role": "system", "content": "Return ONLY valid JSON."},
                {"role": "user", "content": self.build_prompt(title, description, video_type)}
            ],
            "temperature": 0.7
        }

        try:
            async with httpx.AsyncClient(timeout=90) as client:
                response = await client.post(
                    GROQ_URL,
                    headers=self.headers,
                    json=payload
                )

            print("SCRIPT STATUS:", response.status_code)
            print("SCRIPT RAW:", response.text[:800])

            if response.status_code != 200:
                raise Exception(response.text)

            data = response.json()
            text = data["choices"][0]["message"]["content"].strip()

            return self.extract_json(text, title)

        except Exception as e:
            print("SCRIPT GENERATION ERROR:", e)

            # NEVER crash API — return safe output
            return {
                "hook": f"{title} explained simply",
                "narration": "Script generation failed, fallback used.",
                "scenes": [],
                "subtitles": []
            }

    def extract_json(self, text: str, title: str):

        try:
            # remove accidental code blocks
            text = text.replace("```json", "").replace("```", "").strip()

            start = text.index("{")
            end = text.rindex("}") + 1

            parsed = json.loads(text[start:end])

            return parsed

        except Exception:
            print("SCRIPT JSON PARSE FAILED:", text)

            return {
                "hook": f"{title} explained simply",
                "narration": "Model returned invalid JSON.",
                "scenes": [],
                "subtitles": []
            }