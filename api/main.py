import structlog
import uvicorn
from fastapi import FastAPI

from api.config import settings
from api.routers import accounts, posts, users

logger = structlog.get_logger()


def create_app() -> FastAPI:
    app = FastAPI(
        title="X-RAG API",
        description="API for the X-RAG knowledge graph application",
        version="0.1.0",
    )

    app.include_router(posts.router)
    app.include_router(accounts.router)
    app.include_router(users.router)

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()

if __name__ == "__main__":
    uvicorn.run("api.main:app", host=settings.api_host, port=settings.api_port, reload=True)
