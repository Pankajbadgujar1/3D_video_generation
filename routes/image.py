from fastapi import APIRouter, HTTPException
from services.image_service import ImageService

router = APIRouter(prefix="/images", tags=["Images"])


@router.post("/generate")
async def generate_images(script: dict):

    try:
        service = ImageService()
        images = await service.generate_scene_images(script)

        return {
            "total": len(images),
            "images": images
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))