import logging
from typing import Any

from pydantic import BaseModel

from regap_app.config import get_config
from regap_app.models.grafana import Dashboard, Legend, Panel


class UpdateDashboardRequest(BaseModel):
    assetAdministrationShells: Any
    submodels: Any


def create_dashboard_from_oktoflow(asset_administration: UpdateDashboardRequest) -> Dashboard:
    config_grafana = get_config(section="grafana")

    datasource_uid = config_grafana["datasource_uid"]

    panels = []

    for submodel in asset_administration.submodels:
        if submodel["idShort"] == "dashboardSpec":
            for element in submodel["submodelElements"]:
                if element["idShort"] == "database":
                    # Database
                    for collection in element["value"]:
                        if collection["idShort"] == "buckets":
                            database_bucket = collection["value"][0]["value"]

                if element["idShort"] == "data":
                    # Graphs
                    for collection in element["value"]:
                        if collection["idShort"] != "timestamp":
                            for value in collection["value"]:
                                if value["idShort"] == "name":
                                    panel_name = value["value"]
                                elif value["idShort"] == "unit":
                                    panel_unit = value["value"]
                                elif value["idShort"] == "unit":
                                    panel_datatype = value["value"]

                            panels.append(
                                Panel(
                                    title=panel_name,
                                    unit=panel_unit,
                                    datasource_uid=datasource_uid,
                                    query={
                                        "bucket": database_bucket,
                                        "measurement": "oktoflow",
                                        "fields": [panel_name],
                                    },
                                )
                            )

                if element["idShort"] == "blocks":
                    # Dashboard
                    for collection in element["value"]:
                        if collection["idShort"] == "title":
                            for value in collection["value"]:
                                if value["idShort"] == "caption":
                                    dashboard_title = value["value"]

                                    dashboard = Dashboard(
                                        title=dashboard_title,
                                        uid=dashboard_title.lower().replace(" ", "-"),
                                        panels=panels,
                                    )

    return dashboard
