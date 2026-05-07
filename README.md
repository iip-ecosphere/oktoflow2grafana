# ReGaP App - Grafana Auto Configuration

An application to automatically create and edit Grafana dashboards.
https://github.com/iip-ecosphere/oktoflow2grafana

## How to use this app

### Requirements
* docker or podman with compose
* git
* GNU make
* uv

Example for installation:
```
sudo apt update && sudo apt install git make docker.io docker-buildx docker-compose-v2

wget -qO- https://astral.sh/uv/install.sh | sh
```

[Installation Troubleshooting](#installation-troubleshooting)

Example for container runtime permissions:
```
sudo usermod -a -G docker $USER
```

Reboot the system if necessary.

### Info
InfluxDB login:
- User: admin
- Password: adminadmin

Grafana login:
- User: admin
- Password: adminadmin

### Start all required containers
```
$> make run-container-project
OR
$> make run-container-project CONTAINER_CMD=podman
```

### Create an API read access token for the desired InfluxDB bucket(s)
Open `http://localhost:8086` login in and create and save the access token.
This token needs, together with the bucket, to be passed to the app via the JSON.

### Create the dashboard
Open `http://localhost:8080/docs` and try the update route. Post the JSON to the endpoint. For direct posting use `http://localhost:8080/api/v1/update`

### Inspect the dashboard
Open `http://localhost:3000` login in and check the previously created dashboard

## Existing libraries

| Library/Tool                                                                                                      | Classic API *v0alpha1* Support | New *v2alpha1* API Support | Import Existing Dashboards | Pythonic Manipulation |
| ----------------------------------------------------------------------------------------------------------------- | ------------------------------ | -------------------------- | -------------------------- | --------------------- |
| [grafanalib](https://github.com/weaveworks/grafanalib)                                                            | Yes                            | No                         | No                         | Yes                   |
| grafana-client                                                                                                    | Yes                            | No                         | Yes                        | Yes                   |
| grafana_dashboard_manager                                                                                         | Yes                            | No                         | Yes                        | No                    |
| grafana-dashboard-python                                                                                          | Yes                            | ?                          | Yes                        | Yes                   |
| [Grafana Foundation SDK](https://grafana.com/docs/grafana/latest/observability-as-code/foundation-sdk/) (offical) | Yes                            | Not yet                    | No                         | Yes                   |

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
  - [x] Add support for position/placement
  - [x] Add custom DataSource builder for Influx2 flux queries
    - [x] Add flux query generator
- Add mapping classes for Octoflow -> Grafana Datasource conversion
  - [x] Implement functions to create a data source via API
  - [x] Concept for internal representation
- [x] Implement business logic (Internal -> Grafana Foundation SDK)
- [x] Implement business logic (Octoflow -> Internal)
- [ ] Error logging and handling

## Internal Representation

The internal abstraction for the various dashboard parts only support a small subset of all available settings for each element.
This enables rapid implementation of the elements that are most likely to be used at this point in time for the current project plan.
**Additional settings elements can be easily added if required.**

### Data Flow Concept

![data-flow-concept](./docs/img/data-flow-concept.drawio.png)

### Objects and Oktoflow mapping

Available and/or needed parameters from Oktoflow to build internal representation

| Object          | Member         | Datatype                 | Optional | Description                                         | AAS-Target |
| --------------- | -------------- | ------------------------ | -------- | --------------------------------------------------- | ---------- |
| `Dashboard`     | title          | str                      |          |                                                     |            |
|                 | uid            | str                      | -        | could be generated from title                       |            |
|                 | tags           | List[str]                | x        |                                                     |            |
|                 | time_from      | str \| int               | x        | Influx time as string or unix timestamp as integer  |            |
|                 | time_to        | str \| int               | x        | Influx time as string or unix timestamp as integer  |            |
|                 | timezone       | str                      | x        | Needs internal mapping                              |            |
|                 | panels         | List[`Panel`]            | x        |                                                     |            |
|                 | rows           | Dict[str, List[`Panel`]] | x        |                                                     |            |
|                 |                |                          |          |                                                     |            |
| `Panel`         | title          | str                      |          |                                                     |            |
|                 | unit           | str                      |          |                                                     |            |
|                 | datasource_uid | str                      |          | Datasource id from Grafana                          |            |
|                 | bucket         | str                      |          | InfluxDB bucket                                     |            |
|                 | measurement    | str                      |          | InfluxDB measurement in bucket                      |            |
|                 | fields         | str                      |          | InfluxDB fields in measurement                      |            |
|                 | panel_type     | str                      | x        | Needs internal mapping                              |            |
|                 | description    | str                      | x        |                                                     |            |
|                 | display_name   | str                      | x        | Name of graph in panel (needs support for multiple) |            |
|                 | axis_max_soft  | int                      | x        |                                                     |            |
|                 | axis_min_soft  | int                      | x        |                                                     |            |
|                 | axis_label     | str                      | x        |                                                     |            |
|                 | legend         | `Legend`                 | x        | Don't set to hide legend                            |            |
|                 | position       | `PanelPosition`          | x        | Don't set to use auto positioning                   |            |
|                 |                |                          |          |                                                     |            |
| `Legend`        | as_table       | boolean                  | x        |                                                     |            |
|                 | placement      | str                      | x        | ["left"\|"bottom"\|etc] Needs internal mapping      |            |
|                 | calculations   | List[str]                | x        | ["min","max","mean"] Needs internal mapping         |            |
|                 |                |                          |          |                                                     |            |
| `PanelPosition` | x              | int                      | x        |                                                     |            |
|                 | y              | int                      | x        |                                                     |            |
|                 | width          | int                      | x        |                                                     |            |
|                 | height         | int                      | x        |                                                     |            |
|                 |                |                          | x        |                                                     |            |

### Units

[Grafana Unit Format](https://github.com/grafana/grafana/blob/main/packages/grafana-data/src/valueFormats/categories.ts)


### Supported panel types

| Type       | Limitations                     |
| ---------- | ------------------------------- |
| timeseries |                                 |
| gauge      |                                 |
| barchart   |                                 |
| table      |                                 |
| stat       |                                 |
| piechart   |                                 |
| image      | Implemented via Text panel HTML |

## Installation Troubleshooting

### Missing Docker Compose

If Docker was installed previously without Docker Compose. You can install it using the following commands:

```bash
sudo apt update
sudo apt install docker-compose-v2
```

### Legacy Docker Version Issues

Older versions of Docker do not include the `buildx` feature. You can manually install `buildx` by downloading the binary using the following commands:

```
mkdir -p ~/.docker/cli-plugins/
ARCH=amd64  # or arm64, depending on your system
BUILDX_URL=$(curl -s https://raw.githubusercontent.com/docker/actions-toolkit/main/.github/buildx-lab-releases.json | jq -r ".latest.assets[] | select(endswith(\"linux-$ARCH\"))")
curl -L --output ~/.docker/cli-plugins/docker-buildx $BUILDX_URL
chmod a+x ~/.docker/cli-plugins/docker-buildx
```
