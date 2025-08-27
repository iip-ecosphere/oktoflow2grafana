import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from pydantic import BaseModel

# Routers
router_api_v1 = APIRouter()


class GenerateDashboardRequest(BaseModel):
    token: str
    session_id: Optional[str] = None


# Responses
def create_error_response(err: Exception | str, status_code: int = 500) -> JSONResponse:
    if isinstance(err, Exception):
        try:
            error_message = err.args[0]
        except IndexError:
            error_message = err.__class__.__name__
        error_details = err.__cause__
    else:
        error_message = err
        error_details = ""

    return JSONResponse({"error": error_message, "details": error_details}, status_code=status_code)


def create_success_response(**kwargs) -> JSONResponse:
    return JSONResponse(
        {
            "message": "success",
        }
        | kwargs
    )


def create_access_forbidden_response() -> JSONResponse:
    return create_error_response("forbidden", 403)


def create_not_found_response() -> JSONResponse:
    return create_error_response("not found", 404)


# Routes
@router_api_v1.get("")
@router_api_v1.get("/")
@router_api_v1.get("/version")
async def get_version():
    return create_success_response(version="1")
