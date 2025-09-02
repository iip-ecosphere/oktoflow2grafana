from enum import StrEnum
from typing import Dict, List, Optional

from grafana_foundation_sdk.builders import barchart, gauge, table, timeseries
from pydantic.dataclasses import dataclass

from regap_app.models.grafana.datasource import InfluxQueryBuilder
from regap_app.models.grafana.legend import Legend


class PanelTypesEnum(StrEnum):
    TIMESERIES = "timeseries"
    GAUGE = "gauge"
    BARCHART = "barchart"
    TABLE = "table"


class PanelUnitTypesEnum(StrEnum):
    """
    https://github.com/grafana/grafana/blob/main/packages/grafana-data/src/valueFormats/categories.ts
    """

    NONE = "none"
    PERCENT = "percent"
    PERCENTUNIT = "percentunit"
    VOLT = "volt"
    AMPERE = "amp"


@dataclass
class Panel:
    """Internal representation for a panel/graph"""

    title: str
    unit: PanelUnitTypesEnum | str
    datasource_uid: str
    query: str | Dict[str, str | List[str]]

    panel_type: PanelTypesEnum = PanelTypesEnum.TIMESERIES
    description: Optional[str] = None
    display_name: Optional[str] = None
    axis_max_soft: Optional[int] = None
    axis_min_soft: Optional[int] = None
    axis_label: Optional[str] = None

    legend: Optional[Legend] = None

    def generate(self):
        match self.panel_type:
            case PanelTypesEnum.TIMESERIES:
                panel_obj = timeseries.Panel()
            case PanelTypesEnum.GAUGE:
                panel_obj = gauge.Panel()
            case PanelTypesEnum.BARCHART:
                panel_obj = barchart.Panel()
            case PanelTypesEnum.TABLE:
                panel_obj = table.Panel()
            case _:
                panel_obj = timeseries.Panel()

        datasource_obj = InfluxQueryBuilder(query=self.query, datasource=self.datasource_uid)

        panel_obj = (
            panel_obj.title(self.title)
            .unit(self.unit)
            .with_target(datasource_obj)
            .datasource({"uid": self.datasource_uid})
        )

        if self.description:
            panel_obj = panel_obj.description(self.description)

        if self.display_name:
            panel_obj = panel_obj.display_name(self.display_name)

        if self.axis_max_soft:
            panel_obj = panel_obj.axis_soft_max(self.axis_max_soft)
        if self.axis_min_soft:
            panel_obj = panel_obj.axis_soft_min(self.axis_min_soft)

        if self.axis_label:
            panel_obj = panel_obj.axis_label(self.axis_label)

        if self.legend:
            panel_obj = panel_obj.legend(self.legend.generate())

        return panel_obj
