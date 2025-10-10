import logging
from abc import ABC, abstractclassmethod
from typing import Dict

import aiohttp

logger = logging.getLogger(__name__)


class GrafanaConnector(ABC):
    API_VERSION = 0

    def __init__(self, base_url: str, token: str, namespace: str = "default") -> None:
        self.token = token
        self.namespace = namespace

        self.api_base_url = None
        self.api_dashboard_db_url = None
        self.api_dashboard_url = None
        self.api_datasource_url = None

    @abstractclassmethod
    async def create_or_update_dashboard(self, dashboard: Dict) -> None:
        raise NotImplementedError

    @abstractclassmethod
    async def create_or_update_datasource(self, datasource: Dict) -> None:
        raise NotImplementedError

    async def get_dashboard(self, uid: str) -> Dict:
        headers = {"Authorization": f"Bearer {self.token}", "Accept": "application/json"}
        url = self.api_dashboard_url + "/" + uid
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                response.raise_for_status()
                dashboard_json = await response.json()
                return dashboard_json

    async def get_datasource(self, uid: str) -> Dict:
        headers = {"Authorization": f"Bearer {self.token}", "Accept": "application/json"}
        url = self.api_datasource_url + "/uid/" + uid
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                response.raise_for_status()
                dashboard_json = await response.json()
                return dashboard_json


class GrafanaConnectorV1(GrafanaConnector):
    API_VERSION = 1

    def __init__(self, base_url: str, token: str, namespace: str = "default") -> None:
        super().__init__(base_url, token, namespace)

        self.api_base_url = base_url + "/api"
        self.api_dashboard_url = self.api_base_url + "/dashboards/uid"
        self.api_dashboard_db_url = self.api_base_url + "/dashboards/db"
        self.api_datasource_url = self.api_base_url + "/datasources"

    async def create_or_update_dashboard(self, dashboard: Dict) -> None:
        url = self.api_dashboard_db_url
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        data = {"dashboard": dashboard, "overwrite": True}
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=data) as response:
                response.raise_for_status()
                logger.info("Dashboard updated successfully.")

    async def create_or_update_datasource(self, datasource: Dict) -> None:
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        async with aiohttp.ClientSession() as session:
            # check if data source exists:
            url = self.api_datasource_url + "/uid/" + datasource["uid"]
            async with session.get(url, headers=headers, json=datasource) as get_response:
                if get_response.status == 404:
                    # Create new data source
                    url = self.api_datasource_url
                    async with session.post(url, headers=headers, json=datasource) as response:
                        response.raise_for_status()
                        logger.info("Datasource created successfully.")
                else:
                    # Update data source
                    async with session.put(url, headers=headers, json=datasource) as response:
                        response.raise_for_status()
                        logger.info("Datasource updated successfully.")


class GrafanaConnectorV2(GrafanaConnector):
    """
    GRAFANA_URL = "http://localhost:5000"
    GRAFANA_NAMESPACE = "default"
    GRAFANA_API_BASE = "/apis/dashboard.grafana.app/v2alpha1"
    GRAFANA_DASHBOARD_API = f"{GRAFANA_API_BASE}/namespaces/{GRAFANA_NAMESPACE}/dashboards/"
    """

    API_VERSION = 2

    def __init__(self, base_url: str, token: str, namespace: str = "default") -> None:
        super().__init__(base_url, token, namespace)

        self.api_base_url = base_url + "/apis/dashboard.grafana.app/v2alpha1"
        self.api_dashboard_url = f"{self.api_base_url}/namespaces/{self.namespace}/dashboards"

    async def create_or_update_dashboard(self, dashboard: Dict) -> None:
        url = f"{self.api_dashboard_url}/{dashboard['uid']}"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        data = {
            "apiVersion": "dashboard.grafana.app/v2alpha1",
            "kind": "Dashboard",
            "metadata": {
                "name": dashboard["uid"],
                "namespace": self.namespace,
                "uid": dashboard["uid"],
            },
            "spec": dashboard,
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=data) as response:
                response.raise_for_status()
                logger.info("Dashboard updated successfully.")
