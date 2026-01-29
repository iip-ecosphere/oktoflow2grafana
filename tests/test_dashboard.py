#!/usr/bin/python3

import json
import unittest
import unittest.mock as mock

from grafana_foundation_sdk.cog.encoder import JSONEncoder
from grafana_foundation_sdk.models.common import LegendPlacement as LegendPlacementEnum

from regap_app.models.grafana.dashboard import Dashboard, marshal_dashboard
from regap_app.models.grafana.legend import (
    Legend,
    LegendCalculationsEnum,
    PieLegend,
    PieLegendValues,
)
from regap_app.models.grafana.panel import (
    Panel,
    PanelPosition,
    PanelTypesEnum,
    PanelUnitTypesEnum,
)


def _encode_dashboard_to_dict(builder):
    """Builds and encodes the Foundation SDK dashboard builder to a Python dict."""
    encoder = JSONEncoder(sort_keys=True, indent=2)
    raw = encoder.encode(builder.build())
    return json.loads(raw)


def _panel_by_title(panels, title):
    for p in panels:
        if p.get("title") == title:
            return p
    return None


class TestDashboard(unittest.TestCase):
    def setUp(self) -> None:
        self.common_legend = Legend(
            as_table=False,
            placement=LegendPlacementEnum.BOTTOM,
            calculations=[LegendCalculationsEnum.MEAN],
        )

        # Pie-specific legend: show both VALUE + PERCENT
        self.pie_legend = PieLegend(
            values=[PieLegendValues.VALUE, PieLegendValues.PERCENT],
            placement=LegendPlacementEnum.BOTTOM,
            show_legend=True,
        )

        panels = [
            Panel(
                title="TS: Power (time series)",
                unit=PanelUnitTypesEnum.AMPERE,
                datasource_uid="InfluxDB_Connector",
                query={"bucket": "regap_data", "measurement": "energy_predictions", "fields": ["Power_MainSupply"]},
                panel_type=PanelTypesEnum.TIMESERIES,
                display_name="Power",
                description="Timeseries panel",
                position=PanelPosition(x=0, y=0, width=12, height=8),
                legend=self.common_legend,
            ),
            Panel(
                title="Gauge: Utilization",
                unit=PanelUnitTypesEnum.PERCENT,
                datasource_uid="InfluxDB_Connector",
                query={"bucket": "regap_data", "measurement": "energy_predictions", "fields": ["utilization"]},
                panel_type=PanelTypesEnum.GAUGE,
                display_name="Utilization",
                description="Gauge panel",
                position=PanelPosition(x=12, y=0, width=12, height=8),
                # Many gauge configurations don’t surface a classic legend; we won't require it.
                legend=self.common_legend,
            ),
            Panel(
                title="Bar: Energy per shift",
                unit=PanelUnitTypesEnum.NONE,
                datasource_uid="InfluxDB_Connector",
                query={"bucket": "regap_data", "measurement": "energy_per_shift", "fields": ["shift_a", "shift_b"]},
                panel_type=PanelTypesEnum.BARCHART,
                display_name="Energy per shift",
                description="Bar chart panel",
                position=PanelPosition(x=0, y=8, width=12, height=8),
                legend=self.common_legend,
            ),
            Panel(
                title="Table: Records",
                unit=PanelUnitTypesEnum.NONE,
                datasource_uid="InfluxDB_Connector",
                query={"bucket": "regap_data", "measurement": "records", "fields": ["rowcount"]},
                panel_type=PanelTypesEnum.TABLE,
                display_name="Records",
                description="Table panel",
                position=PanelPosition(x=12, y=8, width=12, height=8),
                # Table typically has no legend; we will assert legend is absent.
                legend=self.common_legend,
            ),
            Panel(
                title="Stat: Current power",
                unit=PanelUnitTypesEnum.AMPERE,
                datasource_uid="InfluxDB_Connector",
                query={"bucket": "regap_data", "measurement": "energy_predictions", "fields": ["Power_MainSupply"]},
                panel_type=PanelTypesEnum.STAT,
                display_name="Current power",
                description="Single value (stat) panel",
                position=PanelPosition(x=0, y=16, width=6, height=6),
                # Stat doesn't rely on a legend; we'll not require it in assertions.
                legend=self.common_legend,
            ),
            Panel(
                title="Pie: Power share by state",
                unit=PanelUnitTypesEnum.PERCENT,
                datasource_uid="InfluxDB_Connector",
                query={"bucket": "regap_data", "measurement": "energy_predictions", "fields": ["state_name"]},
                panel_type=PanelTypesEnum.PIECHART,
                display_name="Power share",
                description="Pie chart panel",
                position=PanelPosition(x=6, y=16, width=9, height=8),
                legend=self.pie_legend,
            ),
            Panel(
                title="Image: Logo",
                unit=PanelUnitTypesEnum.NONE,
                datasource_uid="unused",
                query="",
                panel_type=PanelTypesEnum.IMAGE,
                description="Static layout",
                position=PanelPosition(x=15, y=16, width=9, height=8),
                # Legend not applicable; custom plugin options via .custom(...)
                custom_options={
                    "imageUrl": "https://www.bitmotec.com/wp-content/uploads/2023/03/bitmotec_logo_head.png",
                    "mode": "fit",
                },
            ),
        ]

        dashboard = Dashboard(
            title="[TEST] All Panels & Legends",
            uid="test-all-panels-legends",
            tags=["generated", "tests"],
            panels=panels,
        )

        self.json = _encode_dashboard_to_dict(dashboard.generate())
        self.panels_json = self.json.get("panels", [])

    def assert_panel_type(self, title: str, expected_type: str):
        p = _panel_by_title(self.panels_json, title)
        self.assertIsNotNone(p, f"Panel '{title}' not found")
        self.assertEqual(p.get("type"), expected_type, f"Panel '{title}' type mismatch")

    def assert_has_targets(self, title: str, expect: bool = True):
        p = _panel_by_title(self.panels_json, title)
        self.assertIsNotNone(p, f"Panel '{title}' not found")
        targets = p.get("targets")
        if expect:
            self.assertIsInstance(targets, list, f"Panel '{title}' expected targets list")
            self.assertGreaterEqual(len(targets), 1, f"Panel '{title}' expected at least one target")
        else:
            self.assertTrue(targets is None or len(targets) == 0, f"Panel '{title}' should not have targets")

    def assert_legend_generic(self, title: str, expect_present: bool):
        p = _panel_by_title(self.panels_json, title)
        self.assertIsNotNone(p, f"Panel '{title}' not found")
        options = p.get("options") or {}
        legend = options.get("legend")
        if expect_present:
            self.assertIsInstance(legend, dict, f"Panel '{title}' should have legend options")
            self.assertTrue(legend.get("showLegend") in (True, False))
            self.assertEqual(legend.get("placement"), "bottom")
            calcs = legend.get("calcs")
            self.assertIsInstance(calcs, list)
            self.assertIn("mean", calcs)
        else:
            self.assertTrue(legend is None, f"Panel '{title}' should not have legend options")

    def assert_legend_pie(self, title: str):
        p = _panel_by_title(self.panels_json, title)
        self.assertIsNotNone(p, f"Panel '{title}' not found")
        options = p.get("options") or {}
        legend = options.get("legend")
        self.assertIsInstance(legend, dict, f"Panel '{title}' should have pie legend")
        self.assertTrue(legend.get("showLegend") in (True, False))
        self.assertEqual(legend.get("placement"), "bottom")
        # values is a list containing 'value' and/or 'percent'
        self.assertIsInstance(legend.get("values"), list)
        self.assertTrue(set(legend["values"]).issuperset({"value", "percent"}))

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

        # Define panels
        panels = (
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

        # Define a row
        row = {"Test Row": panels}

        dashboard = Dashboard("Test Dashboard", "test-dashboard", ["test", "unittest"], panels=panels)

        # Create the Foundation SDK dashboard definition
        dashboard_builder = self.dashboard.generate()
        # Convert to JSON using the Foundation SDK encoder
        dashboard_json = marshal_dashboard(dashboard_builder)
        # Create object from json
        dashboard = json.loads(dashboard_json)

        self.assertEqual(
            dashboard["panels"][0]["datasource"]["uid"], dashboard_target["panels"][0]["datasource"]["uid"]
        )

    def test_all_panel_types(self):
        self.assert_panel_type("TS: Power (time series)", "timeseries")
        self.assert_panel_type("Gauge: Utilization", "gauge")
        self.assert_panel_type("Bar: Energy per shift", "barchart")
        self.assert_panel_type("Table: Records", "table")
        self.assert_panel_type("Stat: Current power", "stat")
        self.assert_panel_type("Pie: Power share by state", "piechart")
        self.assert_panel_type("Image: Floor plan", "text")

    def test_targets_presence(self):
        # Image should not produce query targets; others (except Image) should
        self.assert_has_targets("TS: Power (time series)", expect=True)
        self.assert_has_targets("Gauge: Utilization", expect=True)
        self.assert_has_targets("Bar: Energy per shift", expect=True)
        self.assert_has_targets("Table: Records", expect=True)
        self.assert_has_targets("Stat: Current power", expect=True)
        self.assert_has_targets("Pie: Power share by state", expect=True)
        self.assert_has_targets("Image: Floor plan", expect=False)

    def test_legends(self):
        # Timeseries: generic legend present with calcs + placement
        self.assert_legend_generic("TS: Power (time series)", expect_present=True)

        # Pie: pie-specific legend present with placement + values list
        self.assert_legend_pie("Pie: Power share by state")

        # Table and Image: should not have legend options
        self.assert_legend_generic("Table: Records", expect_present=False)
        self.assert_legend_generic("Image: Floor plan", expect_present=False)


if __name__ == "__main__":
    unittest.main()
