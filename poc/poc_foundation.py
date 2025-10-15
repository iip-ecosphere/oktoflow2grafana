import requests
import json
from grafana_foundation_sdk.builders.dashboard import Dashboard, Row
from grafana_foundation_sdk.builders import prometheus, timeseries
from grafana_foundation_sdk.cog.encoder import JSONEncoder
from grafana_foundation_sdk.models.common import TimeZoneBrowser
from grafana_foundation_sdk.models import units

# Add your Grafana URL and API token here
GRAFANA_URL = "http://localhost:3000"  # Replace with your Grafana instance URL
API_TOKEN = "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d"  # Replace with your API token

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

def build_dashboard():
    builder = (
        Dashboard("[TEST] Node Exporter / Raspberry")
        .uid("test-dashboard-raspberry")
        .tags(["generated", "raspberrypi-node-integration"])
        .refresh("1m")
        .time("now-30m", "now")
        .timezone(TimeZoneBrowser)
        .with_row(Row("Overview"))
        .with_panel(
            timeseries.Panel()
            .title("Network Received")
            .unit(units.BitsPerSecondSI)
            .min(0)
            .with_target(
                prometheus.Dataquery()
                .expr(
                    'rate(node_network_receive_bytes_total{job="integrations/raspberrypi-node", device!="lo"}[$__rate_interval]) * 8'
                )
                .legend_format("{{ device }}")
            )
        )
    )
    return builder.build()

def create_dashboard():
    dashboard = build_dashboard()
    encoder = JSONEncoder(sort_keys=True, indent=2)
    dashboard_json_str = encoder.encode(dashboard)
    dashboard_json = {
        "dashboard": json.loads(dashboard_json_str),
        "overwrite": True,
    }

    url = f"{GRAFANA_URL}/api/dashboards/db"
    response = requests.post(url, headers=HEADERS, json=dashboard_json)

    if response.status_code == 200:
        print("Dashboard created or updated successfully!")
        print("Response:", response.json())
    else:
        print(f"Failed to create/update dashboard: {response.status_code}")
        print("Error:", response.text)

if __name__ == "__main__":
    create_dashboard()
