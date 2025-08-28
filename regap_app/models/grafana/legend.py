from enum import StrEnum

from grafana_foundation_sdk.builders.common import VizLegendOptions
from grafana_foundation_sdk.cog import builder
from grafana_foundation_sdk.models.common import LegendPlacement as LegendPlacementEnum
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
