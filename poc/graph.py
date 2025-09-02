import logging
from dataclasses import dataclass
from enum import StrEnum
from typing import Dict


class GraphTypesEnum(StrEnum):
    TIMESERIES = "timeseries"


@dataclass
class Graph:
    graph_type: GraphTypesEnum
    id: int
    name: str
    description: str
    unit: str
    datasource: str
    query: str

    def as_grafana_panel(self) -> Dict:
        return {
            "kind": "Panel",
            "spec": {
                "id": self.id,
                "title": self.name,
                "description": "",
                "links": [],
                "data": {
                    "kind": "QueryGroup",
                    "spec": {
                        "queries": [
                            {
                                "kind": "PanelQuery",
                                "spec": {
                                    "query": self.query,  # {"kind": "datasource", "spec": {}},
                                    "datasource": self.datasource,  # {"type": "datasource", "uid": "grafana"},
                                    "refId": "A",
                                    "hidden": False,
                                },
                            }
                        ],
                        "transformations": [],
                        "queryOptions": {},
                    },
                },
                "vizConfig": self._generate_grafana_visualisation_config(),
            },
        }

    def _generate_grafana_visualisation_config(self) -> Dict:
        match self.graph_type:
            case GraphTypesEnum.TIMESERIES:
                return {
                    "kind": "timeseries",
                    "spec": {
                        "pluginVersion": "12.1.0-253002",
                        "options": {
                            "legend": {
                                "calcs": [],
                                "displayMode": "list",
                                "placement": "bottom",
                                "showLegend": True,
                            },
                            "tooltip": {"hideZeros": False, "mode": "single", "sort": "none"},
                        },
                        "fieldConfig": {
                            "defaults": {
                                "thresholds": {
                                    "mode": "absolute",
                                    "steps": [{"value": 0, "color": "green"}, {"value": 80, "color": "red"}],
                                },
                                "color": {"mode": "palette-classic"},
                                "custom": {
                                    "axisBorderShow": False,
                                    "axisCenteredZero": False,
                                    "axisColorMode": "text",
                                    "axisLabel": "",
                                    "axisPlacement": "auto",
                                    "barAlignment": 0,
                                    "barWidthFactor": 0.6,
                                    "drawStyle": "line",
                                    "fillOpacity": 0,
                                    "gradientMode": "none",
                                    "hideFrom": {"legend": False, "tooltip": False, "viz": False},
                                    "insertNulls": False,
                                    "lineInterpolation": "linear",
                                    "lineWidth": 1,
                                    "pointSize": 5,
                                    "scaleDistribution": {"type": "linear"},
                                    "showPoints": "auto",
                                    "spanNulls": False,
                                    "stacking": {"group": "A", "mode": "none"},
                                    "thresholdsStyle": {"mode": "off"},
                                },
                            },
                            "overrides": [],
                        },
                    },
                }
            case _:
                logging.error(
                    "Generation of visualisation config not yet supported for graph type '%s'", self.graph_type
                )


def get_dashboard_canvas(title: str, name: str, uid: int, panels: Dict[str, Dict]) -> Dict:
    return {
        "kind": "Dashboard",
        "apiVersion": "dashboard.grafana.app/v2alpha1",
        "metadata": {
            "name": name,
            "namespace": "default",
            "uid": uid,
            "resourceVersion": "5",
            "generation": 5,
            "creationTimestamp": "2025-07-11T08:45:26Z",
            "labels": {"grafana.app/deprecatedInternalID": "4"},
            "annotations": {},
        },
        "spec": {
            "annotations": [],
            "cursorSync": "Off",
            "editable": True,
            "elements": panels,
            "layout": {
                "kind": "AutoGridLayout",
                "spec": {
                    "maxColumnCount": 3,
                    "columnWidthMode": "standard",
                    "rowHeightMode": "standard",
                    "fillScreen": True,
                    "items": [
                        {
                            "kind": "AutoGridLayoutItem",
                            "spec": {"element": {"kind": "ElementReference", "name": "panel-1"}},
                        }
                    ],
                },
            },
            "links": [],
            "liveNow": False,
            "preload": False,
            "tags": [],
            "timeSettings": {
                "timezone": "browser",
                "from": "now-6h",
                "to": "now",
                "autoRefresh": "",
                "autoRefreshIntervals": ["5s", "10s", "30s", "1m", "5m", "15m", "30m", "1h", "2h", "1d"],
                "hideTimepicker": False,
                "fiscalYearStartMonth": 0,
            },
            "title": title,
            "variables": [],
        },
        "status": {},
    }
