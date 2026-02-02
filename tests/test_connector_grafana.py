import json
import unittest
import unittest.mock as mock

from grafana_foundation_sdk.builders import timeseries
from grafana_foundation_sdk.builders.dashboard import Dashboard as GFSDashboard
from grafana_foundation_sdk.builders.dashboard import Row
from grafana_foundation_sdk.builders.prometheus import Dataquery as PrometheusQuery
from grafana_foundation_sdk.models.common import TimeZoneBrowser

from regap_app.models.grafana import (
    Dashboard,
    InfluxDB2Datasource,
    Legend,
    LegendCalculationsEnum,
    LegendPlacementEnum,
    Panel,
    PanelPosition,
    PanelTypesEnum,
    PanelUnitTypesEnum,
    PieLegend,
    PieLegendValues,
)
from regap_app.models.grafana.dashboard import marshal_dashboard
from regap_app.services.grafana_connector import GrafanaConnectorV1, GrafanaConnectorV2


def create_dashboard_builder_static() -> Dashboard:
    builder = (
        GFSDashboard("[TEST] Node Exporter / Raspberry")
        .uid("test-dashboard-raspberry")
        .tags(["generated", "raspberrypi-node-integration"])
        .refresh("1m")
        .time("now-30m", "now")
        .timezone(TimeZoneBrowser)
        .with_row(Row("Overview"))
        .with_panel(
            timeseries.Panel()
            .title("Network Received")
            .unit("bps")
            .axis_soft_min(0)
            .with_target(
                PrometheusQuery()
                .expr(
                    'rate(node_network_receive_bytes_total{job="integrations/raspberrypi-node", device!="lo"}[$__rate_interval]) * 8'
                )
                .legend_format("{{ device }}")
            )
        )
    )

    return builder


class TestGrafanaConnectorBase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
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

        # Top panels
        self.panels = [
            Panel(
                title="Image: Logo",
                unit=PanelUnitTypesEnum.NONE,
                datasource_uid="unused",
                query="",
                panel_type=PanelTypesEnum.IMAGE,
                description="Static layout",
                position=PanelPosition(x=16, y=0, width=9, height=8),  # Top right
                # Legend not applicable; custom plugin options via .custom(...)
                custom_options={
                    "imageUrl": "https://www.bitmotec.com/wp-content/uploads/2023/03/bitmotec_logo_head.png",
                    "mode": "fit",
                },
            ),
        ]

        self.rows = {
            "Test Row 1": [
                Panel(
                    title="TS: Power (time series)",
                    unit=PanelUnitTypesEnum.AMPERE,
                    datasource_uid="test-influx-datasource",
                    query={"bucket": "oktoflow", "measurement": "energy_predictions", "fields": ["Power_MainSupply"]},
                    panel_type=PanelTypesEnum.TIMESERIES,
                    display_name="Power",
                    description="Timeseries panel",
                    position=PanelPosition(x=0, y=0, width=12, height=8),
                    legend=self.common_legend,
                ),
                Panel(
                    title="Bar: Energy per shift",
                    unit=PanelUnitTypesEnum.NONE,
                    datasource_uid="test-influx-datasource",
                    query={"bucket": "oktoflow", "measurement": "energy_per_shift", "fields": ["shift_a", "shift_b"]},
                    panel_type=PanelTypesEnum.BARCHART,
                    display_name="Energy per shift",
                    description="Bar chart panel",
                    position=PanelPosition(x=0, y=8, width=12, height=8),
                    legend=self.common_legend,
                ),
                Panel(
                    title="Table: Records",
                    unit=PanelUnitTypesEnum.NONE,
                    datasource_uid="test-influx-datasource",
                    query={"bucket": "oktoflow", "measurement": "records", "fields": ["rowcount"]},
                    panel_type=PanelTypesEnum.TABLE,
                    display_name="Records",
                    description="Table panel",
                    position=PanelPosition(x=12, y=8, width=12, height=8),
                    # Table typically has no legend; we will assert legend is absent.
                    legend=self.common_legend,
                ),
            ],
            "Test Row 2": [
                Panel(
                    title="Gauge: Utilization",
                    unit=PanelUnitTypesEnum.PERCENT,
                    datasource_uid="test-influx-datasource",
                    query={"bucket": "oktoflow", "measurement": "energy_predictions", "fields": ["utilization"]},
                    panel_type=PanelTypesEnum.GAUGE,
                    display_name="Utilization",
                    description="Gauge panel",
                    position=PanelPosition(x=12, y=0, width=12, height=8),
                    # Many gauge configurations don’t surface a classic legend; we won't require it.
                    legend=self.common_legend,
                ),
                Panel(
                    title="Stat: Current power",
                    unit=PanelUnitTypesEnum.AMPERE,
                    datasource_uid="test-influx-datasource",
                    query={"bucket": "oktoflow", "measurement": "energy_predictions", "fields": ["Power_MainSupply"]},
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
                    datasource_uid="test-influx-datasource",
                    query={"bucket": "oktoflow", "measurement": "energy_predictions", "fields": ["state_name"]},
                    panel_type=PanelTypesEnum.PIECHART,
                    display_name="Power share",
                    description="Pie chart panel",
                    position=PanelPosition(x=6, y=16, width=9, height=8),
                    legend=self.pie_legend,
                ),
            ],
            "Test Row 3": [
                Panel(
                    title="Random Walk Test",
                    unit=PanelUnitTypesEnum.NONE,
                    datasource_uid="grafana-testdata-datasource",
                    query={
                        "scenarioId": "random_walk",
                        "refId": "A",
                        "startValue": 50,
                        "min": 20,
                        "max": 80,
                        "alias": "My Random Walk",
                    },
                    panel_type=PanelTypesEnum.TIMESERIES,
                )
            ],
        }

        self.dashboard = Dashboard(
            "Test Connection Dashboard",
            "test-connection-dashboard",
            ["test", "unittest"],
            panels=self.panels,
            rows=self.rows,
        )


class TestGrafanaConnectorV1(TestGrafanaConnectorBase):
    async def asyncSetUp(self) -> None:
        await super().asyncSetUp()

        self.connector = GrafanaConnectorV1("http://localhost:3000", "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d")

        # self.skipTest("Only Grafana API v2 enabled")

    async def test_create_or_update_dashboard(self) -> None:
        dashboard_builder = self.dashboard.generate()
        dashboard_json = marshal_dashboard(dashboard_builder)
        dashboard = json.loads(dashboard_json)
        await self.connector.create_or_update_dashboard(dashboard)

    async def test_create_or_update_datasource(self) -> None:
        influxdb_datasource = InfluxDB2Datasource(
            name="Test Influx Datasource",
            uid="test-influx-datasource",
            url="http://influxdb:8086",
            organization="oktoflow",
            token="KqH4G9H4v5RTguWae4C5EvxwXlvS2t6DWYYOSuSm436-OFP2vuQ_rGtY1Tuxen6EcNNQTNZTg0LvFnGxoGUZrA==",
        )
        datasource = influxdb_datasource.generate()
        await self.connector.create_or_update_datasource(datasource)

    async def test_get_dashboard(self) -> None:
        dashboard = await self.connector.get_dashboard(uid=self.dashboard.uid)

        self.assertEqual(dashboard["meta"]["apiVersion"], "v0alpha1")


class TestGrafanaConnectorV2(TestGrafanaConnectorBase):
    async def asyncSetUp(self) -> None:
        await super().asyncSetUp()

        self.connector = GrafanaConnectorV2("http://localhost:3000", "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d")

        self.skipTest("Only Grafana API v1 enabled")

    async def test_create_or_update_dashboard(self) -> None:
        dashboard_builder = self.dashboard.generate()
        dashboard_json = marshal_dashboard(dashboard_builder)
        dashboard = json.loads(dashboard_json)
        await self.connector.create_or_update_dashboard(dashboard)

    async def test_get_dashboard(self) -> None:
        dashboard = await self.connector.get_dashboard(uid=self.dashboard.uid)

        self.assertEqual(dashboard["apiVersion"], "dashboard.grafana.app/v2alpha1")
