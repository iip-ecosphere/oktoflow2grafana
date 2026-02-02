import logging
from enum import StrEnum
from typing import Dict, List, Optional

from grafana_foundation_sdk.builders import barchart, gauge, piechart, stat, table, text, timeseries
from grafana_foundation_sdk.models.dashboard import GridPos
from grafana_foundation_sdk.models.text import TextMode
from pydantic.dataclasses import Field, dataclass

from regap_app.models.grafana.datasource import InfluxQueryBuilder, TestDataQueryBuilder
from regap_app.models.grafana.legend import Legend, PieLegend

logger = logging.getLogger(__name__)


class PanelTypesEnum(StrEnum):
    TIMESERIES = "timeseries"
    GAUGE = "gauge"
    BARCHART = "barchart"
    TABLE = "table"
    STAT = "stat"
    PIECHART = "piechart"
    IMAGE = "image"  # implemented via Text panel HTML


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
class PanelPosition:
    """Internal representation for a panel position"""

    x: int = 0
    y: int = 0
    width: int = 12
    height: int = 9

    def generate(self):
        pos_obj = GridPos(h=self.height, w=self.width, x=self.x, y=self.y)
        return pos_obj


@dataclass
class Panel:
    """Internal representation for a panel/graph"""

    title: str
    unit: PanelUnitTypesEnum | str
    datasource_uid: str
    query: str | Dict[str, str | List[str] | int | float]
    panel_type: PanelTypesEnum = PanelTypesEnum.TIMESERIES

    description: Optional[str] = None
    display_name: Optional[str] = None

    axis_max_soft: Optional[int] = None
    axis_min_soft: Optional[int] = None
    axis_label: Optional[str] = None

    legend: Optional[Legend | PieLegend] = None
    position: PanelPosition = Field(default_factory=PanelPosition)

    # A generic way to pass plugin-specific options
    custom_options: Optional[dict] = None

    def _render_image_html(self) -> str:
        """
        Builds HTML for an 'image panel' using Grafana's Text visualization in HTML mode.
        custom_options supports:
          - imageUrl / url (required)
          - alt (optional)
          - fit: 'contain'|'cover'|'fill'|'none' (optional)
          - width / height (optional, CSS values like '100%', '300px')
          - linkUrl (optional: wrap image in <a>)
        """
        opts = self.custom_options or {}
        url = opts.get("imageUrl") or opts.get("url")
        if not url:
            # Fail safe: show a message instead of breaking dashboard rendering
            return "<div style='color:#d44'>Missing imageUrl for image panel</div>"

        alt = opts.get("alt", self.title or "")
        fit = opts.get("fit", "contain")
        width = opts.get("width", "100%")
        height = opts.get("height", "100%")
        link = opts.get("linkUrl")

        style = f"max-width:{width}; max-height:{height}; width:{width}; height:{height}; object-fit:{fit};"

        img = f"<img src='{url}' alt='{alt}' style='{style}' />"
        if link:
            img = f"<a href='{link}' target='_blank' rel='noopener noreferrer'>{img}</a>"

        # center it nicely
        return (
            f"<div style='display:flex;align-items:center;justify-content:center;width:100%;height:100%;'>{img}</div>"
        )

    def generate(self):
        has_query_support: bool = True

        # 1) Create the correct builder for the requested panel type
        match self.panel_type:
            case PanelTypesEnum.TIMESERIES:
                panel_obj = timeseries.Panel()
            case PanelTypesEnum.GAUGE:
                panel_obj = gauge.Panel()
            case PanelTypesEnum.BARCHART:
                panel_obj = barchart.Panel()
            case PanelTypesEnum.TABLE:
                panel_obj = table.Panel()
            case PanelTypesEnum.STAT:
                panel_obj = stat.Panel()
            case PanelTypesEnum.PIECHART:
                panel_obj = piechart.Panel()
            case PanelTypesEnum.IMAGE:
                panel_obj = text.Panel().mode(TextMode.HTML).content(self._render_image_html())
                has_query_support = False
            case _:
                panel_obj = timeseries.Panel()
                logger.warning("Unknown panel type: %s - Using timeseries as fallback", self.panel_type)

        panel_obj = panel_obj.title(self.title).grid_pos(self.position.generate())

        if hasattr(panel_obj, "unit") and self.unit:
            panel_obj = panel_obj.unit(self.unit)

        if self.description:
            panel_obj = panel_obj.description(self.description)

        if self.display_name and hasattr(panel_obj, "display_name"):
            panel_obj = panel_obj.display_name(self.display_name)

        # check if panel supports queries
        if has_query_support:
            if self.datasource_uid in ("grafana-testdata-datasource", "testdata"):
                # Build a TestData scenario target
                datasource_obj = TestDataQueryBuilder(scenario=self.query, datasource=self.datasource_uid)
                if hasattr(panel_obj, "datasource"):
                    panel_obj = panel_obj.datasource(
                        {"type": "grafana-testdata-datasource", "uid": self.datasource_uid}
                    )
                if hasattr(panel_obj, "with_target"):
                    panel_obj = panel_obj.with_target(datasource_obj)
            else:
                # Default: Build Influx2/Flux target
                datasource_obj = InfluxQueryBuilder(query=self.query, datasource=self.datasource_uid)
                if hasattr(panel_obj, "datasource"):
                    panel_obj = panel_obj.datasource({"uid": self.datasource_uid})
                if hasattr(panel_obj, "with_target"):
                    panel_obj = panel_obj.with_target(datasource_obj)

        # Add axis limits if set
        if self.axis_max_soft and hasattr(panel_obj, "axis_soft_max"):
            panel_obj = panel_obj.axis_soft_max(self.axis_max_soft)

        if self.axis_min_soft and hasattr(panel_obj, "axis_soft_min"):
            panel_obj = panel_obj.axis_soft_min(self.axis_min_soft)

        if self.axis_label and hasattr(panel_obj, "axis_label"):
            panel_obj = panel_obj.axis_label(self.axis_label)

        # For pie chart, legend uses a dedicated type; your Legend() returns VizLegendOptions.
        # We therefore guard by hasattr to avoid passing an incompatible object.
        if self.legend and hasattr(panel_obj, "legend"):
            if self.panel_type == PanelTypesEnum.PIECHART and isinstance(self.legend, PieLegend):
                # Pie chart expects its own legend
                if hasattr(panel_obj, "legend"):
                    legend = self.legend.generate()
                    panel_obj = panel_obj.legend(legend)
            elif isinstance(self.legend, Legend):
                # Other panels use VizLegendOptions
                if hasattr(panel_obj, "legend"):
                    panel_obj = panel_obj.legend(self.legend.generate())

        # Plugin-specific options
        if self.custom_options and hasattr(panel_obj, "custom"):
            panel_obj = panel_obj.custom(self.custom_options)

        return panel_obj
