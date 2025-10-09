#!/usr/bin/python3

import json
import unittest
import unittest.mock as mock
from pathlib import Path

from regap_app.services.converter import UpdateDashboardRequest, create_dashboard_from_oktoflow


class TestConverter(unittest.TestCase):
    def setUp(self) -> None:
        input_file = Path(__file__).parent / "files" / "ReGaPApp.json"

        with input_file.open("r") as fp:
            content = fp.read()

        self.asset_administration = UpdateDashboardRequest.model_validate(json.loads(content))

    def test_converter(self):
        dashboard = create_dashboard_from_oktoflow(self.asset_administration)

        self.assertEqual(len(dashboard.panels), 4)
        self.assertEqual(dashboard.panels[0].query["fields"], ["state_name"])
        self.assertEqual(dashboard.panels[3].display_name, "Table-based power [W] (LUT)")


if __name__ == "__main__":
    unittest.main()
