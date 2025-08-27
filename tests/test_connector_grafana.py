import unittest
import unittest.mock as mock

import json

from regap_app.models.connector_grafana import GrafanaConnectorV1, GrafanaConnectorV2
from regap_app.models.dashboard_builder import create_dashboard_builder, marshal_dashboard


class TestGrafanaConnectorV1(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:

        self.connector = GrafanaConnectorV1("http://localhost:5000", "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d")

    async def test_create_or_update_dashboard(self) -> None:
        dashboard_builder = create_dashboard_builder()
        dashboard_json = marshal_dashboard(dashboard_builder)
        dashboard = json.loads(dashboard_json)
        await self.connector.create_or_update_dashboard(dashboard)

    async def test_get_dashboard(self) -> None:
        dashboard = await self.connector.get_dashboard(uid="test-dashboard-raspberry")

        self.assertEqual(dashboard["meta"]["apiVersion"], "v0alpha1")


class TestGrafanaConnectorV2(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:

        self.connector = GrafanaConnectorV2("http://localhost:5000", "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d")

    async def test_create_or_update_dashboard(self) -> None:
        dashboard_builder = create_dashboard_builder()
        dashboard_json = marshal_dashboard(dashboard_builder)
        dashboard = json.loads(dashboard_json)
        await self.connector.create_or_update_dashboard(dashboard)

    async def test_get_dashboard(self) -> None:
        dashboard = await self.connector.get_dashboard(uid="adbf4zl")

        self.assertEqual(dashboard["apiVersion"], "dashboard.grafana.app/v2alpha1")
