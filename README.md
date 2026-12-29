# Economic Research Lab

<p align="center">
  <img src="./project_banner.png" alt="Economic Research Lab" width="100%">
</p>

<p align="center">
  <strong>Where Economic Theory Meets Data.</strong><br>
  An open-source Python project for retrieving, processing and exploring official economic statistics.
</p>

<p align="center">
  <a href="https://github.com/Rodrigo-Tripa/Economic">Repository</a> ·
  <a href="https://github.com/Rodrigo-Tripa/Economic/issues">Issues</a> ·
  <a href="https://github.com/Rodrigo-Tripa/Economic/releases">Releases</a>
</p>

---

## Overview

Economic Research Lab (ERL) is an independent project that combines economic research with software development and quantitative analysis. Its current software component provides a local interface for retrieving datasets from **Eurostat**, inspecting their observations and exporting the results for further analysis.

The project is under active development. The current implementation is an early development release, not a production-ready statistical platform or a finished econometrics environment.

## Current capabilities

- Retrieve datasets from the Eurostat Dissemination API through a Python HTTP client.
- Store retrieved source responses as local JSON files.
- Transform JSON-stat responses into structured dimension metadata and observations.
- Discover dataset dimensions and category values from Eurostat metadata.
- Filter dataset dimensions before inspecting results.
- Explore observations in a searchable, sortable and paginated table.
- Visualize data using line, column, horizontal bar and area charts, with selectable dimensions.
- Export retrieved data as CSV, XLSX or JSON, and download chart images as PNG.
- Access the backend through a FastAPI application and its automatically generated OpenAPI documentation.

The built-in dataset catalogue is a small convenience list, not an exhaustive catalogue of Eurostat datasets. Dataset availability, dimensions, values and time coverage depend on Eurostat.

## Architecture

The repository currently separates data acquisition, transformation, API endpoints, tests and the browser interface.

```text
Economic/
├── src/
│   └── erl/
│       ├── api/
│       │   ├── routes/
│       │   │   └── datasets.py
│       │   ├── app.py
│       │   ├── config.py
│       │   └── dependencies.py
│       ├── data/
│       │   ├── eurostat_client.py
│       │   ├── pipeline.py
│       │   └── storage.py
│       └── statistics/
│           └── jsonstat.py
├── tests/
│   ├── integration/
│   └── unit/
├── web/
│   ├── css/
│   ├── js/
│   └── index.html
├── pyproject.toml
├── requirements.txt
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

### Data flow

1. The browser sends a dataset request to the ERL API.
2. The API delegates retrieval to the data pipeline.
3. The Eurostat client requests the dataset from the Eurostat Dissemination API.
4. The pipeline stores the original response as JSON.
5. The statistics layer interprets the JSON-stat structure for metadata, observations and exports.
6. The browser presents the returned data as a table, chart or JSON and provides export options.

## Technology

| Layer | Technologies |
|---|---|
| Language | Python 3.12+ |
| API | FastAPI, Uvicorn |
| HTTP | HTTPX |
| Data transformation | JSON-stat, Python |
| Tabular export | CSV, openpyxl |
| Frontend | HTML, CSS, JavaScript |
| Charts | Chart.js |
| Testing and quality | pytest, Ruff, mypy |

The project metadata also declares scientific-computing dependencies for planned analytical work. Their presence in `pyproject.toml` should not be interpreted as evidence that a complete econometrics or modelling subsystem is already implemented.

## Requirements

- Python 3.12 or newer
- pip
- Internet access to retrieve data from Eurostat

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/Rodrigo-Tripa/Economic.git
cd Economic
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, activate it with:

```powershell
.venv\Scripts\Activate.ps1
```

Install the project with its development and web dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev,web]"
```

## Run the application

Start the local API server from the repository root:

```bash
uvicorn erl.api.app:app --reload
```

Then open:

- **Web interface:** http://127.0.0.1:8000/app/
- **API root:** http://127.0.0.1:8000/
- **Health check:** http://127.0.0.1:8000/health
- **Interactive API documentation:** http://127.0.0.1:8000/docs
- **Alternative API documentation:** http://127.0.0.1:8000/redoc

The application runs locally. It is not currently deployed as a hosted public service.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | API information |
| `GET` | `/health` | Health check |
| `GET` | `/datasets/catalog` | Built-in dataset catalogue |
| `GET` | `/datasets/{dataset_code}` | Retrieve the original Eurostat response |
| `GET` | `/datasets/{dataset_code}/metadata` | Retrieve transformed metadata and observations |
| `GET` | `/datasets/{dataset_code}/export?format=csv` | Export as CSV |
| `GET` | `/datasets/{dataset_code}/export?format=xlsx` | Export as XLSX |
| `GET` | `/datasets/{dataset_code}/export?format=json` | Export transformed and original data as JSON |
| `GET` | `/datasets/{dataset_code}/export?format=json_original` | Export the original Eurostat response |

Dataset-specific query parameters are forwarded to Eurostat. The available parameters and dimension codes depend on the selected dataset. Consult the [Eurostat web services documentation](https://ec.europa.eu/eurostat/web/main/data/web-services) and the dataset metadata when constructing requests.

## Tests

Run the test suite from the repository root:

```bash
pytest
```

Run Ruff and mypy:

```bash
ruff check .
mypy src
```

These commands describe the project's local quality checks. Check the latest repository state before treating any result as a current passing build.

## Data and attribution

ERL retrieves statistical data from the [Eurostat Dissemination API](https://ec.europa.eu/eurostat/web/main/data/web-services). Eurostat is the data provider; Economic Research Lab is an independent software and research project and is not affiliated with or endorsed by Eurostat or the European Commission.

Retrieved datasets remain subject to the source provider's terms, metadata and attribution requirements. Preserve relevant source information when redistributing or publishing derived datasets and analyses.

## Project status and roadmap

**Current stage: early development (0.1.x).**

The current priority is to strengthen the data pipeline and make the data explorer reliable and convenient to use. Possible next development areas include:

- More robust validation of Eurostat dataset codes, query parameters and JSON-stat payloads.
- Better handling of large datasets, missing observations and status flags.
- Clearer error messages and request diagnostics.
- Expanded dataset discovery and metadata-driven query construction.
- More flexible chart configuration and data selection.
- Reproducible analytical workflows and documented statistical methods.
- Automated testing and continuous integration.

These are development directions, not claims that the features are already implemented.

## Contributing

Contributions, bug reports and suggestions are welcome. Please open an issue to discuss substantial changes before submitting a pull request.

The repository includes a [CONTRIBUTING.md](./CONTRIBUTING.md) file. It is currently a placeholder and will be expanded as contribution procedures are established.

## License

This project is distributed under the [Apache License 2.0](./LICENSE). See [NOTICE](./NOTICE) for attribution information.

---

<p align="center">
  <strong>Economic Research Lab</strong><br>
  Independent research · Economics · Quantitative analysis · Computation
</p>
