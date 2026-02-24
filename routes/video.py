from fastapi import APIRouter, HTTPException
from services.video_service import VideoService

router = APIRouter(prefix="/videos", tags=["Videos"])


@router.post("/generate")
def generate_videos(script: dict):

    try:
        service = VideoService()
        videos = service.generate_scene_videos(script)

        return {
            "total": len(videos),
            "videos": videos
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))