# legend.py

from enum import StrEnum

from grafana_foundation_sdk.builders.common import VizLegendOptions
from grafana_foundation_sdk.builders.piechart import PieChartLegendOptions
from grafana_foundation_sdk.cog import builder
from grafana_foundation_sdk.models.common import LegendDisplayMode
from grafana_foundation_sdk.models.common import LegendPlacement as LegendPlacementEnum
from grafana_foundation_sdk.models.piechart import PieChartLegendValues as PieLegendValuesEnum
from pydantic.dataclasses import Field, dataclass


class LegendCalculationsEnum(StrEnum):
    MEAN = "mean"
    MIN = "min"
    MAX = "max"


@dataclass
class Legend:
    as_table: bool = False
    placement: LegendPlacementEnum = LegendPlacementEnum.BOTTOM
    calculations: list[LegendCalculationsEnum] = Field(default_factory=list)

    def generate(self) -> builder.Builder[VizLegendOptions]:
        legend_obj = (
            VizLegendOptions()
            .show_legend(True)
            .as_table(self.as_table)
            .placement(self.placement)
            .calcs([calc.value for calc in self.calculations])
        )
        return legend_obj


class PieLegendValues(StrEnum):
    VALUE = "value"
    PERCENT = "percent"


@dataclass
class PieLegend:
    values: list[PieLegendValues] = Field(default_factory=lambda: [PieLegendValues.VALUE, PieLegendValues.PERCENT])
    placement: LegendPlacementEnum = LegendPlacementEnum.BOTTOM
    show_legend: bool = True
    display_mode: LegendDisplayMode = LegendDisplayMode.LIST
    # optional fields exposed by SDK builder/model
    as_table: bool | None = None
    is_visible: bool | None = None
    sort_by: str | None = None
    sort_desc: bool | None = None
    width: float | None = None
    calcs: list[str] = Field(default_factory=list)

    def generate(self) -> builder.Builder[PieChartLegendOptions]:
        # Map our enum list to SDK enum instances
        mapped = [
            PieLegendValuesEnum.VALUE if v == PieLegendValues.VALUE else PieLegendValuesEnum.PERCENT
            for v in self.values
        ]
        # Return a *builder* object (has .build()) for pie chart legend
        legend_obj = (
            PieChartLegendOptions()
            .show_legend(self.show_legend)
            .placement(self.placement)
            .display_mode(self.display_mode)
            .values(mapped)
        )
        if self.as_table is not None:
            legend_obj = legend_obj.as_table(self.as_table)
        if self.is_visible is not None:
            legend_obj = legend_obj.is_visible(self.is_visible)
        if self.sort_by is not None:
            legend_obj = legend_obj.sort_by(self.sort_by)
        if self.sort_desc is not None:
            legend_obj = legend_obj.sort_desc(self.sort_desc)
        if self.width is not None:
            legend_obj = legend_obj.width(self.width)
        if self.calcs:
            legend_obj = legend_obj.calcs(self.calcs)
        return legend_obj
