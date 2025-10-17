"""FastAPI application entrypoint."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from prometheus_fastapi_instrumentator import Instrumentator

from .config import get_settings
from .api import router as api_router
from .logging import bind_request_context, clear_request_context, configure_logging, get_logger

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger(__name__)

app = FastAPI(title=settings.api_title, version=settings.api_version)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Attach structured logging context per request."""
    bind_request_context(path=request.url.path, method=request.method, client=str(request.client))
    logger.info("request.started")
    try:
        response = await call_next(request)
        logger.info("request.completed", status_code=response.status_code)
        return response
    except Exception:
        logger.exception("request.failed")
        raise
    finally:
        clear_request_context()


Instrumentator().instrument(app).expose(app, include_in_schema=False)

app.include_router(api_router)


@app.get("/health", tags=["meta"])
def healthcheck() -> dict[str, str]:
    """Return application health status."""
    return {"status": "ok"}
