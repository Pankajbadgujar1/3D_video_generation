from fastapi import APIRouter
from services.script_service import ScriptService

router = APIRouter(prefix="/script", tags=["Script"])

@router.post("/generate")
async def generate_script(data: dict):

    title = data.get("title")
    description = data.get("description", "")
    video_type = data.get("video_type", "short")

    if not title:
        return {"error": "title is required"}

    service = ScriptService()
    result = await service.generate_script(title, description, video_type)

    return result