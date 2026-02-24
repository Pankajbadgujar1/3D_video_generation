from fastapi import APIRouter, HTTPException
from services.final_video_service import FinalVideoService

router = APIRouter(prefix="/final", tags=["Final Video"])


@router.post("/build")
def build_final(script: dict):

    try:
        service = FinalVideoService()
        path = service.build_final_video(script)

        return {
            "status": "success",
            "video_path": path
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))