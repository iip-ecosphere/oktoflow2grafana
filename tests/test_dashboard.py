import json
import unittest
import unittest.mock as mock

from regap_app.models.grafana import Dashboard, Panel, PanelTypesEnum
from regap_app.models.grafana.dashboard import marshal_dashboard


class TestDashboard(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.panels = (
            Panel(
                panel_type=PanelTypesEnum.TIMESERIES,
                title="Test Timeseries Panel",
                description="This is a test panel for timeseries",
                unit="m/s",
                datasource_uid="few9wr4ql6osgb",
                query='from(bucket: "test-time")',
            ),
            Panel(
                panel_type=PanelTypesEnum.GAUGE,
                title="Test Gauge Panel",
                description="This is a test panel for gauge",
                unit="A",
                datasource_uid="few9wr4ql6osgb",
                query='from(bucket: "test-gauge)',
            ),
        )

        self.dashboard = Dashboard("Test Dashboard", "test-dashboard", ["test", "unittest"], panels=self.panels)

    async def test_dashboard_generation(self) -> None:
        dashboard_target = {
            "annotations": {"list": [...]},
            "editable": True,
            "fiscalYearStartMonth": 0,
            "graphTooltip": 0,
            "id": 16,
            "links": [],
            "panels": [
                {
                    "datasource": {"type": "grafana-postgresql-datasource", "uid": "few9wr4ql6osgb"},
                    "description": "This is a test panel for timeseries",
                    "fieldConfig": {...},
                    "gridPos": {...},
                    "id": 1,
                    "options": {...},
                    "pluginVersion": "12.2.0-258008",
                    "targets": [...],
                    "title": "Test Timeseries Panel",
                    "type": "timeseries",
                },
            ],
            "preload": False,
            "schemaVersion": 41,
            "tags": ["test", "unittest"],
            "templating": {"list": [...]},
            "time": {"from": "now-30m", "to": "now"},
            "timepicker": {},
            "timezone": "browser",
            "title": "Test Connection Dashboard",
            "uid": "test-connection-dashboard",
            "version": 14,
        }

        # Define a row
        row = {"Test Row": self.panels}

        # Create the Foundation SDK dashboard definition
        dashboard_builder = self.dashboard.generate()
        # Convert to JSON using the Foundation SDK encoder
        dashboard_json = marshal_dashboard(dashboard_builder)
        # Create object from json
        dashboard = json.loads(dashboard_json)

        self.assertEqual(
            dashboard["panels"][0]["datasource"]["uid"], dashboard_target["panels"][0]["datasource"]["uid"]
        )
