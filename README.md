# ReGaP App - Grafana Auto Configuration

An application to automatically create and edit Grafana dashboards.


## Existing libraries

|Library/Tool|Classic API *v0alpha1* Support|New *v2alpha1* API Support|Import Existing Dashboards|Pythonic Manipulation|
|-|-|-|-|-|
|[grafanalib](https://github.com/weaveworks/grafanalib)|Yes|No|No|Yes|
|grafana-client|Yes|No|Yes|Yes|
|grafana_dashboard_manager|Yes|No|Yes|No|
|grafana-dashboard-python|Yes|?|Yes|Yes|
|[Grafana Foundation SDK](https://grafana.com/docs/grafana/latest/observability-as-code/foundation-sdk/) (offical)|Yes|Not yet|No|Yes|

> *last updated: 08.2025*

## ToDos


### Pre requirements
- [x] Dashboards can be accessed by an API
- [x] Enable experimental feature `dashboardNewLayouts` for [latest Grafana dashboard layouts](https://grafana.com/docs/grafana/latest/observability-as-code/schema-v2/)
- [x] API for experimental features available
  - [x] API endpoint to get a dashboard (JSON)
  - [x] API endpoint to update a dashboard (JSON)
- [x] Create a developing workspace
  - [x] Add a Grafana instance with enabled API *v2alpha1*
- [x] Evaluate existing libraries -> [Grafana Foundation SDK](https://grafana.com/docs/grafana/latest/observability-as-code/foundation-sdk/)

### App
- [x] Create PoC app project
- [x] Manipulate an existing dashboard using API *v2alpha1*
- [x] Integrate Grafana Foundation SDK
- [x] Manipulate an existing dashboard using API *v0alpha1* (for Grafana Foundation SDK)
- [x] Add an API
  - [x] Add a restful API to receive AAS-JSON
  - [x] Add input validation
- Add mapping classes for Octoflow -> Grafana Foundation SDK conversion
  - [x] Implement functions to create a simple graph with data from random walk
  - [x] Concept for internal representation
  - [x] Create Classes for internal dashboard, panel, legend, etc. representation
  - [x] Add support for timeseries, gauges and bar charts
  - [x] Add support for custom legends with min, max, mean
  - [ ] Add support for position/placement
  - [x] Add custom DataSource builder for Influx2 flux queries
    - [x] Add flux query generator
- [x] Implement business logic (Internal -> Grafana Foundation SDK)
- [ ] Implement business logic (Octoflow -> Internal)
- [ ] Error logging and handling


## Data Flow Concept

![data-flow-concept](./docs/img/data-flow-concept.drawio.png)


## Internal Representation

The internal abstraction for the various dashboard parts only support a small subset of all available settings for each element.
This enables rapid implementation of the elements that are most likely to be used at this point in time for the current project plan.
**Additional settings elements can be easily added if required.**