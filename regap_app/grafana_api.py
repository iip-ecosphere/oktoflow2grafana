import logging
from typing import Dict

import aiohttp

GRAFANA_URL = "http://localhost:5000"
GRAFANA_NAMESPACE = "default"
GRAFANA_API_BASE = "/apis/dashboard.grafana.app/v2alpha1"
GRAFANA_DASHBOARD_API = f"{GRAFANA_API_BASE}/namespaces/{GRAFANA_NAMESPACE}/dashboards/"
API_KEY = "glsa_eLneKBWr9fyBBkSkUMJn4PLzz7iWfE2c_63c93a5d"
DASHBOARD_UID = "adbf4zl"


logger = logging.getLogger(__name__)


async def get_dashboard():
    headers = {"Authorization": f"Bearer {API_KEY}", "Accept": "application/json"}
    url = f"{GRAFANA_URL}{GRAFANA_DASHBOARD_API}{DASHBOARD_UID}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as response:
            response.raise_for_status()
            dashboard_json = await response.json()
            return dashboard_json


async def update_dashboard(dashboard: Dict):
    headers = {"Authorization": f"Bearer {API_KEY}", "Accept": "application/json", "Content-Type": "application/json"}
    url = f"{GRAFANA_URL}{GRAFANA_DASHBOARD_API}{DASHBOARD_UID}"
    async with aiohttp.ClientSession() as session:
        async with session.put(url, headers=headers, json=dashboard) as response:
            if response.status == 200:
                logger.info("Dashboard updated successfully.")
            else:
                logger.error(f"Failed to update dashboard: {await response.text()}")


async def manipulate_dashboard():
    """PoC"""

    # Get a dashboard
    dashboard = await get_dashboard()

    # Toggle panel name
    if dashboard["spec"]["elements"]["panel-1"]["spec"]["title"] == "TestPanel":
        dashboard["spec"]["elements"]["panel-1"]["spec"]["title"] = "TestPanel Toggled"
    else:
        dashboard["spec"]["elements"]["panel-1"]["spec"]["title"] = "TestPanel"

    print(dashboard)

    await update_dashboard(dashboard)
