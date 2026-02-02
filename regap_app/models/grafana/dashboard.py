from typing import Dict, List

from grafana_foundation_sdk.builders.dashboard import Dashboard as GFSDashboard
from grafana_foundation_sdk.builders.dashboard import Row
from grafana_foundation_sdk.cog.encoder import JSONEncoder
from grafana_foundation_sdk.models.common import TimeZoneBrowser
from pydantic.dataclasses import Field, dataclass

from regap_app.models.grafana.panel import Panel


@dataclass
class Dashboard:
    """Internal representation for a dashboard"""

    title: str
    uid: str

    tags: List[str] = Field(default_factory=list)
    time_from: str = "now-1d"
    time_to: str = "now"
    timezone: type(TimeZoneBrowser) = TimeZoneBrowser

    panels: List[Panel] = Field(default_factory=list)
    rows: Dict[str, List[Panel]] = Field(default_factory=list)

    def generate(self) -> GFSDashboard:
        dashboard_obj = GFSDashboard(self.title).uid(self.uid).time("now-30m", "now").timezone(self.timezone)

        # .refresh("1m")

        if self.tags:
            dashboard_obj = dashboard_obj.tags(self.tags)

        if self.panels:
            for panel in self.panels:
                dashboard_obj = dashboard_obj.with_panel(panel.generate())

        if self.rows:
            for row_name, row_panels in self.rows.items():
                row = Row(row_name)
                for panel in row_panels:
                    row = row.with_panel(panel.generate())
                dashboard_obj = dashboard_obj.with_row(row)

        return dashboard_obj


def marshal_dashboard(dashboard_builder: Dashboard) -> str:
    dashboard = dashboard_builder.build()
    encoder = JSONEncoder(sort_keys=True, indent=2)
    return encoder.encode(dashboard)
