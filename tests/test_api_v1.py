import json
import unittest
import unittest.mock as mock
from pathlib import Path

from regap_app.api.api_v1 import UpdateDashboardRequest, update_dashboard
from regap_app.models.grafana import (
    Dashboard,
    Legend,
    LegendCalculationsEnum,
    LegendPlacementEnum,
    Panel,
    PanelPosition,
    PanelTypesEnum,
    PanelUnitTypesEnum,
)

INFLUX_DATASOURCE_ID = "few9wr4ql6osgb"


class TestAPIv1Generic(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.legend1 = Legend()

        self.panel1 = Panel(
            panel_type=PanelTypesEnum.TIMESERIES,
            title="Test Timeseries Panel",
            description="This is a test panel for timeseries",
            unit=PanelUnitTypesEnum.AMPERE,
            datasource_uid=INFLUX_DATASOURCE_ID,
            query='from(bucket: "test-all")',
            legend=self.legend1,
            position=PanelPosition(height=9, width=6),
        )

        self.legend2 = Legend(
            as_table=True,
            placement=LegendPlacementEnum.RIGHT,
            calculations=[LegendCalculationsEnum.MIN, LegendCalculationsEnum.MAX],
        )

        self.panel2 = Panel(
            panel_type=PanelTypesEnum.BARCHART,
            title="Test Barchart Panel",
            description="This is a test panel for a bar chart",
            unit=PanelUnitTypesEnum.AMPERE,
            datasource_uid=INFLUX_DATASOURCE_ID,
            query='from(bucket: "test-all")',
            legend=self.legend2,
            position=PanelPosition(height=12, width=9),
        )

        self.panel3 = Panel(
            panel_type=PanelTypesEnum.GAUGE,
            title="Test Gauge 1",
            description="This is a test panel for a gauge",
            unit=PanelUnitTypesEnum.AMPERE,
            datasource_uid=INFLUX_DATASOURCE_ID,
            query='from(bucket: "test-all")',
        )

        self.panel4 = Panel(
            panel_type=PanelTypesEnum.GAUGE,
            title="Test Gauge 2",
            description="An other panel",
            unit=PanelUnitTypesEnum.AMPERE,
            datasource_uid=INFLUX_DATASOURCE_ID,
            query='from(bucket: "test-all")',
        )

        rows = {"Additional Graphs": [self.panel3, self.panel4]}

        self.dashboard = Dashboard(
            "Test Dashboard", "test-dashboard", ["test", "unittest"], panels=[self.panel1, self.panel2], rows=rows
        )

        self.config = {
            "base_url": "http://localhost:3000",
            "token": "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d",
            "datasource_uid": "few9wr4ql6osgb",
        }

    async def test_update_dashboard(self):
        with (
            mock.patch("regap_app.api.api_v1.create_dashboard_from_oktoflow", return_value=self.dashboard),
            mock.patch("regap_app.api.api_v1.get_config", return_value=self.config),
        ):
            await update_dashboard(None)


class TestAPIv1Example(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.config = {
            "base_url": "http://localhost:3000",
            "token": "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d",
            "datasource_uid": "few9wr4ql6osgb",
        }

    async def test_update_dashboard(self):
        input_file = Path(__file__).parent / "files" / "dashboard-v3.json"

        with input_file.open("r") as fp:
            input_aas_raw = json.loads(fp.read())

        input_aas = UpdateDashboardRequest(**input_aas_raw)

        with (
            mock.patch("regap_app.api.api_v1.get_config", return_value=self.config),
        ):
            await update_dashboard(input_aas)


class TestAPIv1Real(unittest.IsolatedAsyncioTestCase):
    FIXTURE_FILES = [
        "ReGaPApp-mmv3.json",
        "MdzhApp-mmv3.json",
    ]

    async def asyncSetUp(self) -> None:
        self.config = {
            "base_url": "http://localhost:3000",
            "token": "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d",
            "datasource_uid": "few9wr4ql6osgb",
        }

    async def test_update_dashboard(self):
        for file_name in self.FIXTURE_FILES:
            input_file = Path(__file__).parent / "files" / file_name

            with input_file.open("r") as fp:
                input_aas_raw = json.loads(fp.read())

            input_aas = UpdateDashboardRequest(**input_aas_raw)

            with (
                mock.patch("regap_app.api.api_v1.get_config", return_value=self.config),
            ):
                await update_dashboard(input_aas)
