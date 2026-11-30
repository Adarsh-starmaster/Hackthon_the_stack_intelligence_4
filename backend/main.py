"""FastAPI application. Run from the project root:

    uvicorn backend.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.config import get_settings, load_env_file
from backend.routers import cases, review
from database import repository as store
from database.connection import init_database


def create_app():
    load_env_file()
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(app):
        init_database(get_settings().database_path)
        yield

    app = FastAPI(title="KYC onboarding API (synthetic data only)", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH"],
        allow_headers=["Content-Type", "X-Access-Code", "X-Reviewer-Token"],
    )

    @app.exception_handler(store.NotFound)
    def not_found(request: Request, error: store.NotFound):
        return JSONResponse({"detail": str(error)}, status_code=404)

    @app.exception_handler(store.Conflict)
    def conflict(request: Request, error: store.Conflict):
        return JSONResponse({"detail": str(error)}, status_code=409)

    @app.get("/api/health", tags=["system"])
    def health():
        return {"status": "ok", "ai_mode": get_settings().ai_mode}

    app.include_router(cases.router)
    app.include_router(review.router)
    return app


app = create_app()
