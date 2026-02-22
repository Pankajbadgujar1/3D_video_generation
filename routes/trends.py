from fastapi import APIRouter, HTTPException
from services.trend_service import TrendService

router = APIRouter(prefix="/trends", tags=["Trends"])

@router.get("/top")
def get_trends(limit: int = 10):

    try:
        service = TrendService()
        trends = service.get_top_trends(limit)

        return {
            "count": len(trends),
            "trends": trends
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))