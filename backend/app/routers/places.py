from fastapi import APIRouter, Query

from app.services import places_service

router = APIRouter(prefix="/places", tags=["places"])


@router.get("/search")
async def search_places(
    query: str = Query(..., min_length=1, description="e.g. 'restaurants in Jaipur'"),
    place_type: str | None = Query(default=None, description="attraction | restaurant | activity"),
):
    results = await places_service.search_places(query, place_type)
    return {"results": results}
