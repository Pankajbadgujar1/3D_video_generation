from fastapi import APIRouter, HTTPException
from services.idea_service import IdeaService

router = APIRouter(prefix="/ideas", tags=["Ideas"])

@router.get("/generate")
async def generate_ideas(keyword: str, video_type: str = "short"):

    try:
        service = IdeaService()
        result = await service.generate_ideas(keyword, video_type)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))