#!/usr/bin/python3
import json
import unittest
from pathlib import Path
from typing import Optional

from regap_app.services.converter import (
    UpdateDashboardRequest,
    create_dashboard_from_oktoflow,
    create_datasources_from_oktoflow,
)


class TestConverter(unittest.TestCase):
    FIXTURE_FILES = [
        "ReGaPApp-mmv2.json",
        "ReGaPApp-mmv3.json",
        "MdzhApp-mmv2.json",
        "MdzhApp-mmv3.json",
    ]

    def load_request(self, filename: str) -> UpdateDashboardRequest:
        input_file = Path(__file__).parent / "files" / filename
        with input_file.open("r", encoding="utf-8") as fp:
            data = json.load(fp)
        return UpdateDashboardRequest.model_validate(data)

    def panel_by_title(self, dashboard, title: str, row_name: Optional[str] = None):
        if row_name is None:
            for p in dashboard.panels:
                if p.title == title:
                    return p
        else:
            for p in dashboard.rows[row_name]:
                if p.title == title:
                    return p
        return None

    def assert_dashboard_common(self, dashboard):
        # Common invariants across versions
        self.assertEqual(len(dashboard.rows), 1)
        self.assertEqual(len(dashboard.panels), 0)
        self.assertIn("row_0", dashboard.rows)
        panels = dashboard.rows["row_0"]
        self.assertEqual(len(panels), 3)
        self.assertEqual(panels[0].title, "Logo")
        self.assertEqual(panels[0].query["fields"], [])
        self.assertEqual(panels[1].title, "Energy comparison")
        self.assertGreaterEqual(len(panels[1].query["fields"]), 3)
        self.assertEqual(panels[2].title, "Machine States")
        self.assertEqual(panels[2].query["fields"], ["state_name"])

        # A couple of sanity checks
        for i, p in enumerate(dashboard.panels):
            self.assertTrue(p.title, f"panel[{i}] title missing")
            self.assertTrue(p.datasource_uid, f"panel[{i}] datasource_uid missing")
            self.assertIn("bucket", p.query)
            self.assertIn("measurement", p.query)
            self.assertIsInstance(p.query.get("fields"), list)

    def test_dashboard_converter(self):
        for filename in self.FIXTURE_FILES:
            with self.subTest(version_file=filename):
                req = self.load_request(filename)
                dashboard = create_dashboard_from_oktoflow(req)

                self.assert_dashboard_common(dashboard)

                panel_state = self.panel_by_title(dashboard, "Machine States", row_name="row_0")
                self.assertIsNotNone(panel_state)
                self.assertEqual(panel_state.query["fields"], ["state_name"])

                panel_energy = self.panel_by_title(dashboard, "Energy comparison", row_name="row_0")
                self.assertIsNotNone(panel_energy)

    def test_missing_row_is_created_and_logged(self):
        req = self.load_request("ReGaPApp-mmv2.json")

        # Inject a row reference into first panel without defining the row
        req_data = req.model_dump()
        sm = next(sm for sm in req_data["submodels"] if sm.get("idShort") == "dashboardSpec")
        dashboard_el = next(el for el in sm["submodelElements"] if el.get("idShort") == "Dashboard")
        panels_col = next(c for c in dashboard_el["value"] if c.get("idShort") == "panels")
        first_panel = panels_col["value"][0]

        first_panel["value"].append({"idShort": "row", "value": "Row_DOES_NOT_EXIST"})

        req2 = UpdateDashboardRequest.model_validate(req_data)

        with self.assertLogs("regap_app.services.converter", level="WARNING"):
            dashboard = create_dashboard_from_oktoflow(req2)

        self.assertIn("Row_DOES_NOT_EXIST", dashboard.rows)
        self.assertGreaterEqual(len(dashboard.rows["Row_DOES_NOT_EXIST"]), 1)

    def assert_datasource_common(self, datasources):
        # Both mmv2 and mmv3 fixtures define exactly one datasource
        self.assertEqual(len(datasources), 1)

        ds = datasources[0]

        self.assertEqual(ds.name, "InfluxDB_Connector")
        self.assertEqual(ds.uid, "InfluxDB_Connector")
        self.assertEqual(ds.url, "http://localhost:8086")
        self.assertEqual(ds.organization, "oktoflow")

        # Converter always sets token="not sent" unless this is overwritten
        self.assertEqual(ds.token, "not sent")

    def test_datasources_converter(self):
        for filename in self.FIXTURE_FILES:
            with self.subTest(version_file=filename):
                req = self.load_request(filename)
                datasources = create_datasources_from_oktoflow(req)

                self.assert_datasource_common(datasources)


if __name__ == "__main__":
    unittest.main()
