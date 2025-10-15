import requests
import json

# Add your Grafana URL and API token here
GRAFANA_URL = "http://localhost:3000"  # Replace with your Grafana instance URL
API_TOKEN = "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d"  # Replace with your API token

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

# Example minimal dashboard JSON payload
dashboard_payload = {
    "dashboard": {
        "id": None,
        "uid": None,
        "title": "Test Dashboard from API",
        "tags": ["api", "test"],
        "panels": [
            {
                "type": "timeseries",
                "title": "Example Panel",
                "gridPos": {"x": 0, "y": 0, "w": 24, "h": 8},
                "id": 1,
                "targets": [
                    {
                        "expr": "rate(http_requests_total[5m])",
                        "refId": "A"
                    }
                ]
            }
        ],
        "schemaVersion": 41,
        "version": 0,
        "time": {
            "from": "now-6h",
            "to": "now"
        }
    },
    "overwrite": True
}

def create_dashboard():
    url = f"{GRAFANA_URL}/api/dashboards/db"
    response = requests.post(url, headers=HEADERS, json=dashboard_payload)
    if response.status_code == 200:
        print("Dashboard created or updated successfully!")
        print("Response:", response.json())
    else:
        print(f"Failed to create dashboard: {response.status_code}")
        print("Error:", response.text)


if __name__ == "__main__":
    create_dashboard()