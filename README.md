# ReGaP App - Grafana Auto Configuration

An application to automatically create and edit Grafana dashboards.


## Existing libraries

|Library/Tool|Classic API Support|v2alpha1 API Support|Import Existing Dashboards|Pythonic Manipulation|
|-|-|-|-|-|
|[grafanalib](https://github.com/weaveworks/grafanalib)|Yes|No|No|Yes|
|grafana-client|Yes|No|Yes|Yes|
|grafana_dashboard_manager|Yes|No|Yes|No|
|grafana-dashboard-python|Yes|?|Yes|Yes|

> *last updated: 07.2025*

## ToDos


### Pre requirements
- [x] Dashboards can be accessed by an API
- [x] Enable experimental feature `dashboardNewLayouts` for [latest Grafana dashboard layouts](https://grafana.com/docs/grafana/latest/observability-as-code/schema-v2/)
- [x] API for experimental features available
  - [x] API endpoint to get a dashboard (JSON)
  - [x] API endpoint to update a dashboard (JSON)
- [x] Create a developing workspace
  - [x] Add a Grafana instance with enabled API *v2alpha1*
- [ ] Evaluate existing libraries

### App
- [x] Create PoC app project
- [x] Manipulate an existing dashboard using API *v2alpha1*
- [ ] Add an API
  - [ ] Add a restful API to receive AAS-JSON
- [ ] Implement business logic
- [ ] Add graphs library
  - [ ] Implement functions to create a simple graph with data from random walk
    - [ ] Concept for internal graph representation
    - [ ] Create Class(es) for internal graph representation
