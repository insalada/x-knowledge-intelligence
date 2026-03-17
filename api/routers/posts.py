import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status
from qdrant_client import QdrantClient

from api.config import settings
from api.core.deps import get_qdrant_client
from api.schemas.post import PostPayload, PostResponse, PostsListResponse

logger = structlog.get_logger()

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("", response_model=PostsListResponse)
async def list_posts(
    limit: int = Query(20, ge=1, le=100, description="Max number of posts to return"),
    qdrant: QdrantClient = Depends(get_qdrant_client),
) -> PostsListResponse:
    """Return posts stored in Qdrant. Public endpoint."""
    try:
        points, _ = qdrant.scroll(
            collection_name=settings.qdrant_collection,
            limit=limit,
            with_payload=True,
            with_vectors=False,
        )
        count_result = qdrant.count(collection_name=settings.qdrant_collection)
        total = count_result.count
    except Exception as exc:
        logger.error("qdrant_scroll_failed", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not retrieve posts from vector store",
        )

    items = [
        PostResponse(id=str(point.id), payload=PostPayload(**point.payload))
        for point in points
        if point.payload
    ]

    return PostsListResponse(items=items, total=total, limit=limit)
