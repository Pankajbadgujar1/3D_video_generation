import httpx
import json
import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.1-8b-instant"

# ----------------------------
# UNIVERSAL MASTER PROMPT
# ----------------------------
MASTER_PROMPT = """
You are a professional YouTube Shorts scriptwriter.

VIDEO DETAILS
Title: {title}
Description: {description}
Video type: {video_type}
Mode: {mode}

GENERAL RULES
- Return ONLY valid JSON
- No markdown
- No explanations
- Total runtime must be 45–55 seconds
- EXACTLY 5 scenes
- Each scene duration must be 7–9 seconds
- Hook must be scroll-stopping and curiosity-driven
- Narration must be 120–150 words
- Narration must flow across all scenes
- Subtitles must be short, readable, and match scenes
- Scenes must be logically ordered

MODE-SPECIFIC RULES
{mode_rules}

OUTPUT FORMAT:
{{
  "hook":"...",
  "narration":"...",
  "scenes":[
    {{
      "scene":1,
      "visual":"...",
      "duration":8,
      "image_prompt":"cinematic prompt including subject, environment, lighting, camera angle, realism",
      "video_prompt":"cinematic motion description"
    }}
  ],
  "subtitles":["..."]
}}
"""

# ----------------------------
# MODE RULES
# ----------------------------
MODE_RULES = {

    "concept": """
- Focus on explaining an idea or topic
- Use cinematic environments and symbolic visuals
- Avoid dependency on real people
- Visuals should be illustrative, not documentary
""",

    "event": """
- Do NOT invent specific real-world facts or matches
- Use reenactment-style visuals
- Represent moments symbolically
- Focus on narration-driven storytelling
- Avoid naming specific people unless universally known
""",

    "story": """
- Focus on human journey and emotional progression
- Scenes must follow timeline:
  struggle → idea → effort → breakthrough → success
- Do NOT invent specific names unless provided in input
- Use a generic protagonist (e.g., "a young entrepreneur")
- Each scene must have a visually different environment
- Ending must feel inspirational and satisfying
"""
}

# ----------------------------
# MODE DETECTOR
# ----------------------------
def detect_mode(title: str):

    t = title.lower()

    event_words = [
        "world cup","mistake","history","incident",
        "battle","war","match","scandal"
    ]

    story_words = [
        "journey","startup","success","million",
        "billion","rise","biography","entrepreneur"
    ]

    if any(w in t for w in event_words):
        return "event"

    if any(w in t for w in story_words):
        return "story"

    return "concept"


# ----------------------------
# SCRIPT SERVICE
# ----------------------------
class ScriptService:

    def __init__(self):
        if not GROQ_API_KEY:
            raise Exception("GROQ_API_KEY missing in .env")

        self.headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

    # ----------------------------
    # BUILD PROMPT
    # ----------------------------
    def build_prompt(self, title, description, video_type, mode):

        rules = MODE_RULES.get(mode, "")

        return MASTER_PROMPT.format(
            title=title,
            description=description,
            video_type=video_type,
            mode=mode,
            mode_rules=rules
        )

    # ----------------------------
    # GENERATE SCRIPT
    # ----------------------------
    async def generate_script(self, title, description, video_type):

        mode = detect_mode(title)

        prompt = self.build_prompt(title, description, video_type, mode)

        payload = {
            "model": MODEL_NAME,
            "messages": [
                {"role": "system", "content": "Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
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

            if response.status_code != 200:
                raise Exception(response.text)

            data = response.json()
            text = data["choices"][0]["message"]["content"].strip()

            parsed = self.extract_json(text, title)

            return self.normalize_script(parsed)

        except Exception as e:
            print("SCRIPT ERROR:", e)

            return {
                "hook": f"{title} explained simply",
                "narration": "Script generation failed, fallback used.",
                "scenes": [],
                "subtitles": []
            }

    # ----------------------------
    # PARSE JSON
    # ----------------------------
    def extract_json(self, text, title):

        try:
            text = text.replace("```json", "").replace("```", "").strip()
            start = text.index("{")
            end = text.rindex("}") + 1
            return json.loads(text[start:end])
        except Exception:
            print("JSON PARSE FAILED:", text)
            return {
                "hook": f"{title} explained simply",
                "narration": "Model returned invalid JSON.",
                "scenes": [],
                "subtitles": []
            }

    # ----------------------------
    # NORMALIZE SCRIPT
    # ----------------------------
    def normalize_script(self, script):

        scenes = script.get("scenes", [])

        if not scenes:
            return script

        # sort scenes
        scenes = sorted(scenes, key=lambda x: x.get("scene", 0))

        # enforce numbering
        for i, s in enumerate(scenes, start=1):
            s["scene"] = i

        # rebuild subtitles
        subtitles = []
        total = len(scenes)

        for i, s in enumerate(scenes):
            rank = total - i
            subtitles.append(f"{rank}. {s.get('visual','Scene')}")

        script["scenes"] = scenes
        script["subtitles"] = subtitles

        # expand narration if too short
        narration = script.get("narration","")
        if len(narration.split()) < 80:
            narration += (
                " This journey shows how persistence, smart decisions, "
                "and constant effort can transform small beginnings into "
                "massive success stories that inspire millions."
            )
            script["narration"] = narration

        return script