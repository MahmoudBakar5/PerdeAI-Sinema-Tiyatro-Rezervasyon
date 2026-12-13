"""PerdeAI API giriş noktası."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes import admin, auth, bookings, events, recommendations, websocket
from app.core.database import DatabaseManager
from app.core.exceptions import AppError
from app.seed import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    database = DatabaseManager()
    database.create_tables()
    with database.session() as session:
        seed_database(session)
    yield


app = FastAPI(
    title="PerdeAI API",
    description="Akıllı Sinema ve Tiyatro Rezervasyon Sistemi",
    version="1.0.0",
    lifespan=lifespan,
)


@app.exception_handler(AppError)
async def handle_app_error(_request: Request, error: AppError) -> JSONResponse:
    return JSONResponse(status_code=error.status_code, content={"detail": error.message})


@app.exception_handler(RequestValidationError)
async def handle_validation_error(_request: Request, error: RequestValidationError) -> JSONResponse:
    fields = sorted({str(item["loc"][-1]) for item in error.errors()})
    return JSONResponse(
        status_code=422,
        content={"detail": "Geçersiz veya eksik alan: " + ", ".join(fields)},
    )


for module in (auth, events, bookings, recommendations, admin, websocket):
    app.include_router(module.router)


@app.get("/api/health", tags=["Sistem"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "PerdeAI"}
