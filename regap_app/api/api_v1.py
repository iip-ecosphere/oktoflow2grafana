import json
import logging
from typing import Any, Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from regap_app.config import get_config
from regap_app.models.grafana.dashboard import marshal_dashboard
from regap_app.services.converter import (
    UpdateDashboardRequest,
    create_dashboard_from_oktoflow,
    create_datasources_from_oktoflow,
)
from regap_app.services.grafana_connector import GrafanaConnectorV1

# Routers
router_api_v1 = APIRouter()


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


@router_api_v1.post("/update")
async def update_dashboard(asset_administration: UpdateDashboardRequest) -> JSONResponse:
    config = get_config(section="grafana")

    try:
        dashboard = create_dashboard_from_oktoflow(asset_administration)
        dashboard_builder = dashboard.generate()
        dashboard_json = marshal_dashboard(dashboard_builder)
        dashboard = json.loads(dashboard_json)
    except Exception as err:
        return create_error_response(err)

    try:
        datasources = create_datasources_from_oktoflow(asset_administration)
    except Exception as err:
        return create_error_response(err)

    try:
        connector = GrafanaConnectorV1(config["base_url"], config["token"])
        for datasource in datasources:
            datasource_json = datasource.generate()
            await connector.create_or_update_datasource(datasource_json)
        await connector.create_or_update_dashboard(dashboard)
    except Exception as err:
        return create_error_response(err)

    return create_success_response()
