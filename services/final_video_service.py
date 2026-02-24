from pathlib import Path
import subprocess

from moviepy.video.io.VideoFileClip import VideoFileClip
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.video.compositing.CompositeVideoClip import concatenate_videoclips
from gtts import gTTS

VIDEO_DIR = Path("generated_videos")
OUTPUT_DIR = Path("final_output")
AUDIO_DIR = Path("generated_audio")

OUTPUT_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)


class FinalVideoService:
    def __init__(self):
        # final filename
        self.output_path = OUTPUT_DIR / "final_video.mp4"

    # --------------------------
    # CREATE NARRATION AUDIO
    # --------------------------
    def generate_voice(self, narration_text: str, filename="narration.mp3"):
        audio_path = AUDIO_DIR / filename
        # generate tts mp3
        tts = gTTS(text=narration_text or "", lang="en", slow=False)
        tts.save(str(audio_path))
        return str(audio_path)

    # --------------------------
    # MERGE SCENE VIDEOS
    # --------------------------
    def merge_clips(self, script: dict):
        clips = []
        for scene in script.get("scenes", []):
            scene_num = scene["scene"]
            video_path = VIDEO_DIR / f"scene_{scene_num}.mp4"
            if not video_path.exists():
                raise Exception(f"Missing scene video: {video_path}")
            clips.append(VideoFileClip(str(video_path)))
        if not clips:
            raise Exception("No scene clips found to merge.")
        final = concatenate_videoclips(clips, method="compose")
        return final

    # --------------------------
    # BUILD FINAL VIDEO (single file)
    # --------------------------
    import subprocess

    

    def build_final_video(self, script: dict):

        narration = script.get("narration", "")

        # ---------- generate narration ----------
        audio_path = self.generate_voice(narration)

        # ---------- merge scene clips ----------
        video = self.merge_clips(script)

        # ---------- export temporary silent video ----------
        temp_video = OUTPUT_DIR / "temp_video.mp4"

        video.write_videofile(
            str(temp_video),
            codec="libx264",
            fps=24,
            audio=False
        )

        video.close()

        # ---------- FINAL MERGE USING FFMPEG ----------
        final_path = OUTPUT_DIR / "final_video.mp4"

        command = [
        "ffmpeg",
        "-y",
        "-i", str(temp_video),
        "-i", audio_path,

        # FORCE PROPER MERGE
        "-map", "0:v:0",
        "-map", "1:a:0",

        # re-encode video so mux always works
        "-c:v", "libx264",
        "-preset", "fast",

        # encode audio to AAC for MP4
        "-c:a", "aac",
        "-b:a", "192k",

        # ensure duration sync
        "-shortest",

        str(final_path)
        ]

        result = subprocess.run(command, capture_output=True, text=True)

        if result.returncode != 0:
            raise Exception(f"FFmpeg merge failed: {result.stderr}")

        return str(final_path)