from typing import Any, Optional, Self

from grafana_foundation_sdk.cog import builder
from grafana_foundation_sdk.cog import runtime as cogruntime
from grafana_foundation_sdk.cog import variants as cogvariants
from grafana_foundation_sdk.cog.runtime import register_dataquery_variant


class InfluxQuery(cogvariants.Dataquery):
    ref_id: Optional[str]
    hide: Optional[bool]

    query: str
    datasource: Optional[str] = None

    def __init__(
        self, query: str, datasource: Optional[str] = None, ref_id: Optional[str] = None, hide: Optional[bool] = None
    ):
        self.query = query
        self.datasource = datasource
        self.ref_id = ref_id
        self.hide = hide

    def to_json(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "query": self.query,
        }
        if self.datasource is not None:
            payload["datasource"] = {"uid": self.datasource}
        if self.ref_id is not None:
            payload["refId"] = self.ref_id
        if self.hide is not None:
            payload["hide"] = self.hide
        return payload

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> Self:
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


def influx_query_variant_config() -> cogruntime.DataqueryConfig:
    return cogruntime.DataqueryConfig(
        identifier="influxdb",  # Grafana datasource plugin ID
        from_json_hook=InfluxQuery.from_json,
    )


class InfluxQueryBuilder(builder.Builder[InfluxQuery]):
    _internal: InfluxQuery

    def __init__(self, query: str, datasource: str):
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
