from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.api.v1 import api_router
from app.core.config import settings
from app.db.seed import seed_if_empty
from app.db.session import SessionLocal, init_db


def _lifespan_factory(seed: bool):
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        init_db()
        if seed:
            session = SessionLocal()
            try:
                seed_if_empty(session)
            finally:
                session.close()
        yield

    return lifespan


def create_app(seed: bool = True) -> FastAPI:
    application = FastAPI(title=settings.app_name, lifespan=_lifespan_factory(seed))
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(api_router, prefix="/api/v1")

    @application.get("/health")
    def health():
        return {"ok": True}

    return application


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
    )
