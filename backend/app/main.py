"""FastAPI application entry point."""

import uuid
from collections.abc import Awaitable, Callable
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse

from app.api.v1 import (
    approvals,
    auth,
    billing,
    chat,
    comms,
    customers,
    health,
    inventory,
    ops,
    reports,
)
from app.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging, request_id_ctx
from app.db.session import Base, engine


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        docs_url="/docs" if settings.app_env != "prod" else None,
        redoc_url=None,
    )

    app.add_middleware(GZipMiddleware, minimum_size=500)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID", "Idempotency-Key"],
    )

    @app.middleware("http")
    async def request_context_and_security_headers(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        req_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        token = request_id_ctx.set(req_id)
        try:
            response = await call_next(request)
        finally:
            request_id_ctx.reset(token)

        response.headers["X-Request-ID"] = req_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    register_exception_handlers(app)
    if settings.active_database_url.startswith("sqlite"):
        import importlib

        importlib.import_module("app.models")
        Base.metadata.create_all(bind=engine)
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(inventory.router, prefix="/api/v1")
    app.include_router(customers.router, prefix="/api/v1")
    app.include_router(billing.router, prefix="/api/v1")
    app.include_router(chat.router, prefix="/api/v1")
    app.include_router(approvals.router, prefix="/api/v1")
    app.include_router(comms.router, prefix="/api/v1")
    app.include_router(reports.router, prefix="/api/v1")
    app.include_router(ops.router, prefix="/api/v1")

    static_dir = Path(__file__).resolve().parent / "static"
    static_index = static_dir / "index.html"
    allowed_avatars = {"male.jpg", "female.jpg"}
    allowed_assets = {"styles.css", "app.js"}

    @app.get("/", include_in_schema=False)
    def serve_web_ui() -> FileResponse:
        return FileResponse(static_index)

    @app.get("/avatars/{avatar_name}", include_in_schema=False)
    def serve_avatar(avatar_name: str) -> FileResponse:
        if avatar_name not in allowed_avatars:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Avatar not found")
        return FileResponse(static_dir / "avatars" / avatar_name)

    @app.get("/assets/{asset_name}", include_in_schema=False)
    def serve_asset(asset_name: str) -> FileResponse:
        if asset_name not in allowed_assets:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Asset not found")
        media = "text/css" if asset_name.endswith(".css") else "application/javascript"
        return FileResponse(static_dir / asset_name, media_type=media)

    return app


app = create_app()
