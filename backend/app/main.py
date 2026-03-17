from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.v1.router import router as v1_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models import activity, collection, paper, tag  # noqa: F401
from app.services.paper_service import ensure_storage_dir

app = FastAPI(title=settings.APP_NAME)
app.include_router(v1_router, prefix=settings.API_PREFIX)


@app.on_event('startup')
def on_startup():
    ensure_storage_dir()
    # Compatibility fallback for newly added tables in existing environments
    Base.metadata.create_all(bind=engine)


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={'ok': False, 'error': exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={'ok': False, 'error': 'Validation failed', 'details': exc.errors()})


@app.get('/')
def root():
    return {'service': settings.APP_NAME, 'env': settings.APP_ENV}
