import json
import unittest
import unittest.mock as mock
from pathlib import Path

from regap_app.models.grafana.dashboard import marshal_dashboard
from regap_app.models.grafana.datasource import InfluxQueryBuilder


class TestDatasource(unittest.IsolatedAsyncioTestCase):
    async def test_influx_query_builder(self):
        query = {
            "bucket": "test-bucket",
            "measurement": "test-measurement",
            "start": "now()-1d",
            "stop": "now()",
            "fields": ["test-field-1", "test-field-2"],
            "drops": ["testTag1", "TestTag2"],
            "last": True,
        }

        datasource_obj = InfluxQueryBuilder(query=query, datasource="test-datasource")

        datasource_json = marshal_dashboard(datasource_obj)
        datasource = json.loads(datasource_json)

        self.assertEqual(
            datasource["query"],
            'from(bucket: "test-bucket") |> range(start: now()-1d, stop: now()) |> filter(fn: (r) => r["_measurement"] == "test-measurement") |> filter(fn: (r) => r["_field"] == "test-field-1" or r["_field"] == "test-field-2") |> last()',
        )
