import logging
from dataclasses import dataclass
from enum import IntEnum
from typing import Dict

from grafana_foundation_sdk.builders.timeseries import Panel as Timeseries
from grafana_foundation_sdk.builders.gauge import Panel as Gauge
from grafana_foundation_sdk.models.common import TimeZoneBrowser

class GraphTypesEnum(IntEnum):
    TIMESERIES = 0
    GAUGE = 1

@dataclass
class Panel:
    panel_type: GraphTypesEnum
    title: str
    description: str
    unit: str
    datasource: str
    query: str
