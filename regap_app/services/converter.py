import logging
from typing import Any

from pydantic import BaseModel

from regap_app.models.grafana import Dashboard, Legend, Panel


class UpdateDashboardRequest(BaseModel):
    assetAdministrationShells: Any
    submodels: Any


def create_dashboard_from_octoflow() -> Dashboard:
    pass
