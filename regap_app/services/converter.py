import logging
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from regap_app.config import get_config
from regap_app.models.grafana import Dashboard, Datasource, InfluxDB2Datasource, Legend, Panel, PanelTypesEnum

logger = logging.getLogger(__name__)


class UpdateDashboardRequest(BaseModel):
    assetAdministrationShells: Any
    submodels: Any


def create_dashboard_from_oktoflow(asset_administration: UpdateDashboardRequest) -> Dashboard:
    """
    Defensive parser:
    - handles missing Rows definitions when panels reference a row
    - logs and skips malformed panels with missing required keys
    - logs and skips panels with invalid panel_type values
    - uses defaults for optional dashboard metadata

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
    panels: List[Panel] = []
    rows: Dict[str, List[Panel]] = {}

    # Safe defaults in case Dashboard section is missing or incomplete
    dashboard_title = "ReGaPApp Dashboard"
    dashboard_uid = "ReGaPApp"
    dashboard_tags: List[str] = []

    # Track whether we found the expected submodel/sections
    found_dashboard_spec = False
    found_dashboard_section = False

    for submodel in asset_administration.submodels:
        if submodel.get("idShort") != "dashboardSpec":
            continue

        found_dashboard_spec = True

        for submodel_element in submodel.get("submodelElements", []):
            element_id = submodel_element.get("idShort")

            if element_id == "Rows":
                # Rows can be missing "value" in some files; your code already uses get(..., [])
                for collection in submodel_element.get("value", []):
                    row_uid = collection.get("idShort")
                    if not row_uid:
                        logger.warning("Rows collection entry missing idShort: %s", collection)
                        continue
                    rows.setdefault(row_uid, [])

            elif element_id == "Dashboard":
                found_dashboard_section = True

                for collection in submodel_element.get("value", []):
                    cid = collection.get("idShort")

                    if cid == "title":
                        dashboard_title = collection.get("value", dashboard_title) or dashboard_title
                    elif cid == "uid":
                        dashboard_uid = collection.get("value", dashboard_uid) or dashboard_uid
                    elif cid == "tags":
                        # In some metamodels tags is a collection; in others it might be a list/value
                        tags_val = collection.get("value", [])
                        if isinstance(tags_val, list):
                            dashboard_tags = tags_val
                        elif tags_val is None:
                            dashboard_tags = []
                        else:
                            dashboard_tags = [str(tags_val)]

                    elif cid == "panels":
                        for panel in collection.get("value", []):
                            panel_idshort = panel.get("idShort", "<unknown>")
                            panel_values = panel.get("value", [])
                            if not isinstance(panel_values, list):
                                logger.error(
                                    "Panel '%s' has non-list 'value': %r. Skipping.", panel_idshort, panel_values
                                )
                                continue

                            panel_config: Dict[str, Any] = {}
                            # Gather values from the panel's value list
                            for entry in panel_values:
                                entry_id = entry.get("idShort")
                                if not entry_id:
                                    logger.warning("Panel '%s' entry missing idShort: %s", panel_idshort, entry)
                                    continue

                                if entry_id in (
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
                                    panel_config[entry_id] = entry.get("value")

                                elif entry_id == "fields":
                                    fields = entry.get("value")
                                    # Normalize to list[str]
                                    if fields is None:
                                        panel_config["fields"] = []
                                    elif isinstance(fields, list):
                                        # Extract db and display names for fields
                                        fields_extracted = []
                                        for field in fields:
                                            field_name = None
                                            field_display = None
                                            for field_entry in field["value"]:
                                                field_entry_id = field_entry.get("idShort")
                                                if field_entry_id == "name":
                                                    field_name = field_entry["value"]
                                                elif field_entry_id == "displayName":
                                                    field_display = field_entry["value"]
                                            if not field_display:
                                                field_display = field_name
                                            fields_extracted.append((field_name, field_display))
                                        panel_config["fields"] = fields_extracted
                                    elif "," in fields:
                                        # Workaround for AAS-JSON string output
                                        panel_config["fields"] = [(field_name, field_name) for field_name in fields.split(",")]
                                    else:
                                        # single field name
                                        field_name = fields
                                        panel_config["fields"] = [(field_name, field_name)]

                                elif entry_id == "panel_type":
                                    raw = entry.get("value")
                                    try:
                                        panel_config["panel_type"] = PanelTypesEnum(raw)
                                    except Exception:
                                        logger.error(
                                            "Panel '%s' has invalid panel_type=%r. Skipping panel.",
                                            panel_idshort,
                                            raw,
                                            exc_info=True,
                                        )
                                        panel_config["__invalid__"] = True

                                elif entry_id == "custom_options":
                                    panel_config["custom_options"] = {}
                                    for custom_option in entry["value"]:
                                        custom_key = custom_option["idShort"]
                                        custom_value = custom_option["value"]
                                        panel_config["custom_options"][custom_key] = custom_value

                            if panel_config.get("__invalid__"):
                                continue

                            # Required keys for Panel construction
                            required_keys = [
                                "panel_type",
                                "title",
                                "description",
                                "displayName",
                                "unit",
                                "datasource_uid",
                                "bucket",
                                "measurement",
                                "fields",
                            ]
                            missing = [k for k in required_keys if k not in panel_config or panel_config[k] is None]

                            if missing:
                                logger.error(
                                    "Panel '%s' missing required keys %s. Panel data=%s. Skipping panel.",
                                    panel_idshort,
                                    missing,
                                    panel_config,
                                )
                                continue

                            # Ensure display name:
                            if not panel_config["displayName"]:
                                panel_config["displayName"] = panel_config["title"]

                            # Build the Panel object
                            panel_obj = Panel(
                                panel_type=panel_config["panel_type"],
                                title=panel_config["title"],
                                description=panel_config["description"],
                                display_name=panel_config["displayName"] if len(panel_config["fields"]) <= 1 else None,
                                unit=panel_config["unit"],
                                datasource_uid=panel_config["datasource_uid"],
                                query={
                                    "bucket": panel_config["bucket"],
                                    "measurement": panel_config["measurement"],
                                    "fields": [field[0] for field in panel_config["fields"]],
                                },
                                custom_options=panel_config.get("custom_options"),
                            )

                            # --- Defensive tweak for missing rows ---
                            if "row" in panel_config and panel_config["row"]:
                                row_key = panel_config["row"]

                                if row_key not in rows:
                                    # Create on-the-fly to avoid KeyError
                                    logger.warning(
                                        "Panel '%s' references undefined row '%s'. Creating row implicitly.",
                                        panel_idshort,
                                        row_key,
                                    )
                                    rows[row_key] = []

                                rows[row_key].append(panel_obj)
                            else:
                                panels.append(panel_obj)

    if not found_dashboard_spec:
        logger.error("No submodel with idShort='dashboardSpec' found. Returning empty/default dashboard.")
    elif not found_dashboard_section:
        logger.error("No 'Dashboard' element found within 'dashboardSpec'. Returning dashboard with defaults.")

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
    submodels[]
    -> submodel[idShort="dashboardSpec"]
        -> submodelElements[]
        -> element[idShort="Dashboard"]
            -> value[]
            -> collection[idShort="db"]
                -> db entry (e.g. idShort="InfluxDB_Connector")
                -> values: uid, url, organization, token (optional)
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
