import random
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter

from moviepy.video.VideoClip import ImageClip
from moviepy.video.compositing.CompositeVideoClip import CompositeVideoClip

IMAGE_DIR = Path("generated_images")
VIDEO_DIR = Path("generated_videos")
VIDEO_DIR.mkdir(exist_ok=True)


class VideoService:

    def __init__(self):
        self.fps = 24
        self.canvas_w = 720
        self.canvas_h = 1280

    # ----------------------------------
    # CREATE PARALLAX LAYERS FROM IMAGE
    # ----------------------------------
    def build_layers(self, image_path):

        img = Image.open(image_path).convert("RGB")
        w, h = img.size

        # scale to vertical height
        scale = self.canvas_h / h
        new_w = int(w * scale)

        base = img.resize((new_w, self.canvas_h), Image.LANCZOS)

        # background (larger + blur)
        bg = img.resize((int(new_w*1.3), int(self.canvas_h*1.3)), Image.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=20))

        # foreground crop
        crop_w = int(new_w*0.8)
        crop_h = int(self.canvas_h*0.8)

        left = (new_w - crop_w)//2
        top = (self.canvas_h - crop_h)//2
        fg = base.crop((left, top, left+crop_w, top+crop_h))
        fg = fg.resize((new_w, self.canvas_h), Image.LANCZOS)

        return (
            np.array(bg),
            np.array(base),
            np.array(fg)
        )

    # ----------------------------------
    # GENERATE SINGLE SCENE VIDEO
    # ----------------------------------
    def generate_scene_video(self, image_path, duration, filename):

        bg_arr, mid_arr, fg_arr = self.build_layers(image_path)

        bg_clip = ImageClip(bg_arr, duration=duration)
        mid_clip = ImageClip(mid_arr, duration=duration)
        fg_clip = ImageClip(fg_arr, duration=duration)

        # -------------------------
        # RANDOM MOTION STYLE
        # -------------------------
        style = random.choice([
            "pan_left",
            "pan_right",
            "zoom_in",
            "zoom_out",
            "diagonal",
            "drift"
        ])

        # speeds
        base = random.uniform(15, 40)

        if style == "pan_left":

            def bg_pos(t): return ((self.canvas_w-bg_clip.w)/2 + base*t, 0)
            def mid_pos(t): return ((self.canvas_w-mid_clip.w)/2 + base*1.8*t, 0)
            def fg_pos(t): return ((self.canvas_w-fg_clip.w)/2 + base*2.5*t, 0)

        elif style == "pan_right":

            def bg_pos(t): return ((self.canvas_w-bg_clip.w)/2 - base*t, 0)
            def mid_pos(t): return ((self.canvas_w-mid_clip.w)/2 - base*1.8*t, 0)
            def fg_pos(t): return ((self.canvas_w-fg_clip.w)/2 - base*2.5*t, 0)

        elif style == "zoom_in":

            bg_clip = bg_clip.resized(lambda t: 1 + 0.03*t)
            mid_clip = mid_clip.resized(lambda t: 1 + 0.04*t)
            fg_clip = fg_clip.resized(lambda t: 1 + 0.05*t)

            def bg_pos(t): return ((self.canvas_w-bg_clip.w)/2, 0)
            def mid_pos(t): return ((self.canvas_w-mid_clip.w)/2, 0)
            def fg_pos(t): return ((self.canvas_w-fg_clip.w)/2, 0)

        elif style == "zoom_out":

            bg_clip = bg_clip.resized(lambda t: 1.1 - 0.03*t)
            mid_clip = mid_clip.resized(lambda t: 1.1 - 0.04*t)
            fg_clip = fg_clip.resized(lambda t: 1.1 - 0.05*t)

            def bg_pos(t): return ((self.canvas_w-bg_clip.w)/2, 0)
            def mid_pos(t): return ((self.canvas_w-mid_clip.w)/2, 0)
            def fg_pos(t): return ((self.canvas_w-fg_clip.w)/2, 0)

        elif style == "diagonal":

            def bg_pos(t): return ((self.canvas_w-bg_clip.w)/2 - base*t, -10*t)
            def mid_pos(t): return ((self.canvas_w-mid_clip.w)/2 - base*1.6*t, -15*t)
            def fg_pos(t): return ((self.canvas_w-fg_clip.w)/2 - base*2.3*t, -20*t)

        else:  # cinematic drift

            def bg_pos(t): return ((self.canvas_w-bg_clip.w)/2 + 10*np.sin(t), 0)
            def mid_pos(t): return ((self.canvas_w-mid_clip.w)/2 + 20*np.sin(t), 0)
            def fg_pos(t): return ((self.canvas_w-fg_clip.w)/2 + 30*np.sin(t), 0)

        # -------------------------
        # COMPOSE VIDEO
        # -------------------------
        final = CompositeVideoClip(
            [
                bg_clip.with_position(bg_pos),
                mid_clip.with_position(mid_pos),
                fg_clip.with_position(fg_pos)
            ],
            size=(self.canvas_w, self.canvas_h)
        ).with_fps(self.fps)

        output_path = VIDEO_DIR / filename

        final.write_videofile(
            str(output_path),
            codec="libx264",
            fps=self.fps,
            audio=False
        )

        final.close()

        return str(output_path)

    # ----------------------------------
    # GENERATE ALL SCENES
    # ----------------------------------
    def generate_scene_videos(self, script: dict):

        results = []

        for scene in script["scenes"]:
            scene_num = scene["scene"]
            duration = scene.get("duration", 8)

            image_path = IMAGE_DIR / f"scene_{scene_num}.png"

            if not image_path.exists():
                raise Exception(f"Image not found: {image_path}")

            filename = f"scene_{scene_num}.mp4"

            video_path = self.generate_scene_video(
                image_path,
                duration,
                filename
            )

            results.append({
                "scene": scene_num,
                "video_path": video_path
            })

        return results