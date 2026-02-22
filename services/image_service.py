import os
import httpx
import re
from pathlib import Path

HF_TOKEN = os.getenv("HF_TOKEN")

HF_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"
HF_URL = f"https://router.huggingface.co/hf-inference/models/{HF_MODEL}"
IMAGE_DIR = Path("generated_images")
IMAGE_DIR.mkdir(exist_ok=True)


class ImageService:

    def __init__(self):
        if not HF_TOKEN:
            raise Exception("HF_TOKEN missing in .env")

        self.headers = {
        "Authorization": f"Bearer {HF_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "image/png",
        "X-Wait-For-Model": "true"
        }

        self.base_style = (
            "cinematic lighting, high detail, depth of field, "
            "professional photography, consistent color grading"
        )

    # -----------------------------
    # CLEAN PROMPT
    # -----------------------------
    def clean_prompt(self, text: str):

        text = re.sub(r'[$/\\\"\'\n]', ' ', text)
        text = re.sub(r'\d+\s*/\s*\d+', '', text)
        text = re.sub(r'\s+', ' ', text).strip()

        return text[:240]

    # -----------------------------
    # BUILD PROMPT
    # -----------------------------
    def build_prompt(self, scene_prompt: str):
        cleaned = self.clean_prompt(scene_prompt)
        return f"{cleaned}, {self.base_style}"

    # -----------------------------
    # GENERATE IMAGE
    # -----------------------------
    async def generate_image(self, prompt: str, filename: str):

        filepath = IMAGE_DIR / filename

        payload = {
            "inputs": prompt,
            "options": {
                "wait_for_model": True
            }
        }

        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(
                HF_URL,
                headers=self.headers,
                json=payload
            )

        print("HF STATUS:", response.status_code)

        # ----- SUCCESS -----
        if response.status_code == 200:
            with open(filepath, "wb") as f:
                f.write(response.content)
            return str(filepath)

        # ----- ERROR DEBUG -----
        try:
            print("HF ERROR:", response.text[:300])
        except:
            print("HF ERROR: binary response")

        raise Exception("HF image generation failed")

    # -----------------------------
    # GENERATE ALL SCENES
    # -----------------------------
    async def generate_scene_images(self, script: dict):

        scenes = script.get("scenes", [])
        results = []

        for scene in scenes:

            prompt = self.build_prompt(scene["image_prompt"])
            filename = f"scene_{scene['scene']}.png"

            path = await self.generate_image(prompt, filename)

            results.append({
                "scene": scene["scene"],
                "image_path": path,
                "prompt_used": prompt
            })

        return results