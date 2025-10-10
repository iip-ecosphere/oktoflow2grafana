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
    Panel,
    PanelTypesEnum,
    PanelUnitTypesEnum,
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
        self.legend = Legend(
            as_table=True, on_right_side=True, calculations=[LegendCalculationsEnum.MIN, LegendCalculationsEnum.MAX]
        )

        self.panel = Panel(
            panel_type=PanelTypesEnum.TIMESERIES,
            title="Test Timeseries Panel",
            description="This is a test panel for timeseries",
            unit=PanelUnitTypesEnum.AMPERE,
            datasource_uid="few9wr4ql6osgb",  # "InfluxDB", #
            query='from(bucket: "test-connection")',
            legend=self.legend,
        )

        self.dashboard = Dashboard(
            "Test Connection Dashboard", "test-connection-dashboard", ["test", "unittest"], panels=[self.panel]
        )


class TestGrafanaConnectorV1(TestGrafanaConnectorBase):
    async def asyncSetUp(self) -> None:
        await super().asyncSetUp()

        self.connector = GrafanaConnectorV1("http://localhost:5000", "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d")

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
            url="http://localhost:1234",
            organisation="test-organisation",
            token="test-token",
        )
        datasource = influxdb_datasource.generate()
        await self.connector.create_or_update_datasource(datasource)

    async def test_get_dashboard(self) -> None:
        dashboard = await self.connector.get_dashboard(uid=self.dashboard.uid)

        self.assertEqual(dashboard["meta"]["apiVersion"], "v0alpha1")


class TestGrafanaConnectorV2(TestGrafanaConnectorBase):
    async def asyncSetUp(self) -> None:
        await super().asyncSetUp()

        self.connector = GrafanaConnectorV2("http://localhost:5000", "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d")

        self.skipTest("Only Grafana API v1 enabled")

    async def test_create_or_update_dashboard(self) -> None:
        dashboard_builder = self.dashboard.generate()
        dashboard_json = marshal_dashboard(dashboard_builder)
        dashboard = json.loads(dashboard_json)
        await self.connector.create_or_update_dashboard(dashboard)

    async def test_get_dashboard(self) -> None:
        dashboard = await self.connector.get_dashboard(uid=self.dashboard.uid)

        self.assertEqual(dashboard["apiVersion"], "dashboard.grafana.app/v2alpha1")
