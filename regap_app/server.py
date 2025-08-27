import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from regap_app.api.api_v1 import router_api_v1
from regap_app.config import get_config


def init() -> FastAPI:
    @asynccontextmanager
    async def fastapi_lifespan(app: FastAPI):
        logging.info("FastAPI lifespan startup")
        yield
        logging.info("FastAPI lifespan shutdown")

    config_general = get_config("general")
    base_path = config_general["base_path"] if config_general["serve_with_base_path"] else ""

    app = FastAPI(
        lifespan=fastapi_lifespan,
        openapi_url=base_path + "/openapi.json" if config_general["expose_docs"] else None,
        docs_url=base_path + "/docs" if config_general["expose_docs"] else None,
        redoc_url=base_path + "/redocs" if config_general["expose_docs"] else None,
    )
    app.include_router(router_api_v1, prefix=base_path + "/api/v1")
    # app.mount(base_path + "/static", StaticFiles(directory="static"), name="static")

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        exc_str = f"{exc}".replace("\n", " ").replace("   ", " ")
        logging.error(f"{request}: {exc_str}")
        content = {"error": exc_str}
        return JSONResponse(content=content, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)

    return app
