from typing import Any, Dict, List, Optional, Self

from grafana_foundation_sdk.cog import builder
from grafana_foundation_sdk.cog import runtime as cogruntime
from grafana_foundation_sdk.cog import variants as cogvariants
from grafana_foundation_sdk.cog.runtime import register_dataquery_variant
from pydantic.dataclasses import Field, dataclass


@dataclass
class Datasource:
    name: str
    uid: str


class TestDataQuery(cogvariants.Dataquery):
    """
    Dataquery payload for Grafana's built-in TestData datasource.

    Expected top-level keys include (depending on the selected scenario):
      - scenarioId: e.g. "random_walk", "predictable_pulse", ...
      - refId: "A", "B", ...
      - alias, startValue, min, max, spread, etc.

    """

    ref_id: Optional[str]
    hide: Optional[bool]
    scenario: Dict[str, Any]
    datasource: Optional[str] = None  # UID of the TestData datasource

    def __init__(
        self,
        scenario: Dict[str, Any],
        datasource: Optional[str] = None,
        ref_id: Optional[str] = None,
        hide: Optional[bool] = None,
    ):
        self.scenario = scenario or {}
        self.datasource = datasource
        self.ref_id = ref_id
        self.hide = hide

    def to_json(self) -> dict[str, object]:
        payload: dict[str, object] = dict(self.scenario)
        if self.datasource is not None:
            payload["datasource"] = {"type": "grafana-testdata-datasource", "uid": self.datasource}
        if self.ref_id is not None:
            payload["refId"] = self.ref_id
        if self.hide is not None:
            payload["hide"] = self.hide
        return payload

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> Self:
        args: dict[str, Any] = {}
        scenario = dict(data)
        if "datasource" in scenario:
            ds = scenario.pop("datasource")
            if isinstance(ds, dict) and "uid" in ds:
                args["datasource"] = ds["uid"]
        if "refId" in scenario:
            args["ref_id"] = scenario.pop("refId")
        if "hide" in scenario:
            args["hide"] = scenario.pop("hide")

        args["scenario"] = scenario
        return cls(**args)


def testdata_query_variant_config() -> cogruntime.DataqueryConfig:
    # Register TestData under its plugin id so the SDK knows how to (un)marshal it
    return cogruntime.DataqueryConfig(
        identifier="grafana-testdata-datasource",  # Grafana datasource plugin ID
        from_json_hook=TestDataQuery.from_json,
    )


class TestDataQueryBuilder(builder.Builder[TestDataQuery]):
    _internal: TestDataQuery

    def __init__(self, scenario: Dict[str, Any], datasource: Optional[str] = None):
        self._internal = TestDataQuery(scenario=scenario, datasource=datasource)

    def build(self) -> TestDataQuery:
        return self._internal

    def ref_id(self, ref_id: str) -> Self:
        self._internal.ref_id = ref_id
        return self

    def hide(self, hide: bool) -> Self:
        self._internal.hide = hide
        return self


# Register the new variant so with_target(...) accepts it like other queries
register_dataquery_variant(testdata_query_variant_config())


@dataclass
class InfluxDB2Datasource(Datasource):
    url: str
    organization: str
    token: str
    default_bucket: Optional[str] = Field(default=None)

    def generate(self) -> Dict[str, Any]:
        datasource = {
            "uid": self.uid,
            "name": self.name,
            "type": "influxdb",
            "access": "proxy",
            "url": self.url,
            "jsonData": {
                "tlsSkipVerify": True,
                "pdcInjected": False,
                "httpMode": "POST",
                "organization": self.organization,
                "defaultBucket": self.default_bucket if self.default_bucket else self.organization,
                "version": "Flux",
            },
            "secureJsonData": {"token": self.token},
        }
        return datasource


class InfluxQuery(cogvariants.Dataquery):
    ref_id: Optional[str]
    hide: Optional[bool]

    query: str
    datasource: Optional[str] = None

    def __init__(
        self,
        query: str | Dict[str, str],
        datasource: Optional[str] = None,
        ref_id: Optional[str] = None,
        hide: Optional[bool] = None,
    ):
        self.query = query
        self.datasource = datasource
        self.ref_id = ref_id
        self.hide = hide

    def to_json(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "query": self.ensure_flux_query(),
        }
        if self.datasource is not None:
            payload["datasource"] = {"uid": self.datasource}
        if self.ref_id is not None:
            payload["refId"] = self.ref_id
        if self.hide is not None:
            payload["hide"] = self.hide
        return payload

    @classmethod
    def from_json(cls, data: dict[str, List[str]]) -> Self:
        args: dict[str, Any] = {}

        if "query" in data:
            args["query"] = data["query"]
        if "datasource" in data:
            args["datasource"] = data["datasource"]["uid"]
        if "refId" in data:
            args["ref_id"] = data["refId"]
        if "hide" in data:
            args["hide"] = data["hide"]

        return cls(**args)

    def ensure_flux_query(self) -> str:
        if isinstance(self.query, str):
            return self.query

        flux_query = ""

        # Bucket
        if "bucket" not in self.query:
            raise ValueError("'bucket' is missing from query parameters")
        flux_query += f'from(bucket: "{self.query["bucket"]}")'

        # Time range
        if "start" not in self.query:
            start_date = "v.timeRangeStart"
        else:
            start_date = self.query["start"]
        if "stop" not in self.query:
            stop_date = "v.timeRangeStop"
        else:
            stop_date = self.query["stop"]
        flux_query += f" |> range(start: {start_date}, stop: {stop_date})"

        # Measurement
        if "measurement" not in self.query:
            raise ValueError("'measurement' is missing from query parameters")
        flux_query += f' |> filter(fn: (r) => r["_measurement"] == "{self.query["measurement"]}")'

        # Field
        if "fields" not in self.query:
            raise ValueError("'fields' is missing from query parameters")
        field_filter = ""
        for index, field in enumerate(self.query["fields"]):
            field_filter += f'r["_field"] == "{field}"' if index == 0 else f' or r["_field"] == "{field}"'
        flux_query += f" |> filter(fn: (r) => {field_filter})"

        if "drop" in self.query:
            flux_query += f" |> drop(columns: [{' ,'.join(f'"{column}"' for column in self.query['drops'])}])"

        if "last" in self.query and self.query["last"]:
            flux_query += " |> last()"

        return flux_query


def influx_query_variant_config() -> cogruntime.DataqueryConfig:
    return cogruntime.DataqueryConfig(
        identifier="influxdb",  # Grafana datasource plugin ID
        from_json_hook=InfluxQuery.from_json,
    )


class InfluxQueryBuilder(builder.Builder[InfluxQuery]):
    _internal: InfluxQuery

    def __init__(self, query: str | Dict[str, str | List[str]], datasource: str):
        self._internal = InfluxQuery(query=query, datasource=datasource)

    def build(self) -> InfluxQuery:
        return self._internal

    def ref_id(self, ref_id: str) -> Self:
        self._internal.ref_id = ref_id

        return self

    def hide(self, hide: bool) -> Self:
        self._internal.hide = hide

        return self


# This lets cog know about the newly created query type and how to unmarshal it.
register_dataquery_variant(influx_query_variant_config())
