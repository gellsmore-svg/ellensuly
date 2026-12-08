from contextlib import asynccontextmanager
from hmac import compare_digest

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import __version__
from app.api.router import api_router
from app.api.scoped import scoped_router
from app.config import Settings, get_settings
from app.persistence.store import MemoryStore, create_mongo_store
from app.seed.supplier_continuity import load_demo


def _is_loopback(host: str) -> bool:
    name = (host or "").strip().lower()
    if name.startswith("[") and name.endswith("]"):
        name = name[1:-1]
    return name in {"127.0.0.1", "localhost", "::1"}


def _require_exposure_token(settings: Settings) -> None:
    token = settings.api_token
    if token and any(ch.isspace() for ch in token):
        raise RuntimeError("API_TOKEN must not contain whitespace")
    if not _is_loopback(settings.host) and not token:
        raise RuntimeError(
            "Refusing to listen on a non-loopback host without API_TOKEN. "
            "Bind 127.0.0.1 or set API_TOKEN."
        )


def _same_secret(presented: str, expected: str) -> bool:
    if not expected or not presented:
        return False
    raw_presented = presented.encode("utf-8")
    raw_expected = expected.encode("utf-8")
    if len(raw_presented) != len(raw_expected):
        return False
    return compare_digest(raw_presented, raw_expected)


def _fixture_scope_granted(request: Request, settings: Settings) -> bool:
    return _same_secret(
        request.headers.get("x-ellensuly-principal", ""), settings.fixture_principal
    ) and _same_secret(request.headers.get("x-ellensuly-scope", ""), settings.fixture_scope)


def _presented_token(request: Request) -> bytes:
    header = request.headers.get("authorization", "")
    if header.lower().startswith("bearer "):
        return header[7:].strip().encode("utf-8")
    return request.headers.get("x-ellensuly-token", "").encode("utf-8")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    client = getattr(app.state, "mongo_client", None)
    if getattr(app.state, "store", None) is None:
        try:
            client, store = await create_mongo_store(settings.mongodb_uri, settings.mongodb_db)
            await client.admin.command("ping")
            app.state.store_kind = "mongo"
        except Exception:
            store = MemoryStore()
            app.state.store_kind = "memory"
            client = None
        app.state.store = store
        app.state.mongo_client = client
    store = app.state.store
    graphs = await store.list_graphs()
    skip_seed = getattr(app.state, "skip_seed", False)
    if settings.seed_on_start and not graphs and not skip_seed:
        await load_demo(store, replace=True)
    yield
    client = getattr(app.state, "mongo_client", None)
    if client is not None:
        await client.close()


def create_app() -> FastAPI:
    settings = get_settings()
    _require_exposure_token(settings)
    app = FastAPI(
        title="Ellensúly API",
        summary="Risk, in context.",
        description=(
            "Acting on a risk changes the risk landscape. "
            "This API models that landscape as a directed decision graph. "
            "It is the only contract a user interface needs. "
            "Alternative UIs should consume these resources rather than the database."
        ),
        version=__version__,
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    if settings.api_token:
        expected = settings.api_token.encode("utf-8")

        @app.middleware("http")
        async def require_token(request: Request, call_next):
            if request.url.path == "/health":
                return await call_next(request)
            presented = _presented_token(request)
            if not compare_digest(presented, expected):
                return JSONResponse({"detail": "unauthorized"}, status_code=401)
            return await call_next(request)

    @app.middleware("http")
    async def require_fixture_scope(request: Request, call_next):
        if request.url.path.startswith("/api/v1/scoped"):
            if not _fixture_scope_granted(request, settings):
                return JSONResponse({"detail": "not_available"}, status_code=404)
        return await call_next(request)

    app.include_router(api_router)
    app.include_router(scoped_router)

    @app.get("/health")
    async def health():
        return {
            "status": "ok",
            "name": "Ellensúly",
            "version": __version__,
            "store": getattr(app.state, "store_kind", "unknown"),
        }

    return app


app = create_app()


def run() -> None:
    import uvicorn

    settings = get_settings()
    uvicorn.run("app.main:app", host=settings.host, port=settings.port, reload=False)
