import logging
from typing import Any, List

from pydantic import BaseModel

from regap_app.config import get_config
from regap_app.models.grafana import Dashboard, Datasource, InfluxDB2Datasource, Legend, Panel, PanelTypesEnum


class UpdateDashboardRequest(BaseModel):
    assetAdministrationShells: Any
    submodels: Any


def create_dashboard_from_oktoflow(asset_administration: UpdateDashboardRequest) -> Dashboard:
    """
    idShorts:
        oktoVersion
        name
        id
        version
        aasMetamodelVersion
        Rows
        Dashboard
            title
            uid
            tags
            panels
                <>
                    title
                    unit
                    datasource_uid
                    bucket
                    measurement
                    fields
                    panel_type
                    description
                    displayName
    """

    panels = []
    rows = {}

    for submodel in asset_administration.submodels:
        if submodel["idShort"] == "dashboardSpec":
            for submodel_element in submodel["submodelElements"]:
                if submodel_element["idShort"] == "Rows":
                    for collection in submodel_element.get("value", []):
                        row_uid = collection["idShort"]
                        rows[row_uid] = []
                elif submodel_element["idShort"] == "Dashboard":
                    for collection in submodel_element.get("value", []):
                        if collection["idShort"] == "title":
                            dashboard_title = collection.get("value", "ReGaPApp Dashboard")
                        elif collection["idShort"] == "uid":
                            dashboard_uid = collection.get("value", "ReGaPApp")
                        elif collection["idShort"] == "tags":
                            dashboard_tags = collection.get("value", [])
                        elif collection["idShort"] == "panels":
                            for panel in collection.get("value", []):
                                panel_config = {}
                                for value in panel.get("value", []):
                                    id = value["idShort"]
                                    if id in (
                                        "title",
                                        "value",
                                        "unit",
                                        "datasource_uid",
                                        "bucket",
                                        "measurement",
                                        "description",
                                        "displayName",
                                        "row",
                                    ):
                                        panel_config[id] = value["value"]
                                    elif id == "fields":
                                        fields = value["value"]
                                        panel_config[id] = fields if isinstance(fields, list) else [fields]
                                    elif id == "panel_type":
                                        panel_config[id] = PanelTypesEnum(value["value"])

                                panel_obj = Panel(
                                    panel_type=panel_config["panel_type"],
                                    title=panel_config["title"],
                                    description=panel_config["description"],
                                    display_name=panel_config["displayName"],
                                    unit=panel_config["unit"],
                                    datasource_uid=panel_config["datasource_uid"],
                                    query={
                                        "bucket": panel_config["bucket"],
                                        "measurement": panel_config["measurement"],
                                        "fields": panel_config["fields"],
                                    },
                                )

                                if "row" in panel_config:
                                    rows[panel_config["row"]].append(panel_obj)
                                else:
                                    panels.append(panel_obj)

                    dashboard = Dashboard(
                        title=dashboard_title,
                        uid=dashboard_uid,
                        tags=dashboard_tags,
                        rows=rows,
                        panels=panels,
                    )

    return dashboard


def create_datasources_from_oktoflow(asset_administration: UpdateDashboardRequest) -> List[InfluxDB2Datasource]:
    """
    idShorts:
        Dashboard
            db
                InfluxDB_Connector
                    uid
                    url
                    organization
    """

    datasources = []

    for submodel in asset_administration.submodels:
        if submodel["idShort"] == "dashboardSpec":
            for submodel_element in submodel["submodelElements"]:
                if submodel_element["idShort"] == "Dashboard":
                    for collection in submodel_element.get("value", []):
                        if collection["idShort"] == "db":
                            for db in collection.get("value", []):
                                db_config = {
                                    "name": db["idShort"],
                                    "token": "not sent",
                                }
                                for value in db.get("value", []):
                                    id = value["idShort"]
                                    if id in (
                                        "uid",
                                        "url",
                                        "organization",
                                        "token",
                                    ):
                                        db_config[id] = value["value"]

                                datasources.append(InfluxDB2Datasource(**db_config))

    return datasources
