# Software Requirements Specification (SRS)
## Solar & Green Energy Estimator (PV Yield & Weather Advisor)

- **Course:** Software Engineering (3205), ECE NTUA
- **Team:** E4 (`softeng26-E4`)
- **Members:** Gabriel Danilov (`MOBpelinie`), Luca-Alexandru Cornaciu (`Gonzales04`)
- **Version:** 1.0 (Deliverable 1)
- **Date:** December 6, 2026

---

## 1. Introduction

### 1.1 Purpose
This document defines the functional, non-functional, and architectural requirements for the **Solar & Green Energy Estimator**, a web and CLI application that aggregates solar radiation data and weather forecasts to estimate photovoltaic (PV) energy output, compare scenarios, and generate weather alerts for saved solar systems.

### 1.2 Scope
The system will be implemented twice using two architectural styles (**Layered** and **MVC**) sharing the same REST API contract and PostgreSQL database schema. Users access the platform via:
- A **Web Frontend** with responsive desktop and mobile views.
- A **Python CLI Client** consuming the same REST API.

### 1.3 Definitions and Acronyms
| Term | Definition |
| :--- | :--- |
| **PV** | Photovoltaic solar panel system |
| **kWp** | Kilowatt-peak, nominal installed capacity under standard test conditions |
| **kWh** | Kilowatt-hour, unit of electrical energy |
| **PVGIS** | Photovoltaic Geographical Information System (European Commission JRC API) |
| **SRS** | Software Requirements Specification |
| **CLI** | Command-Line Interface |
| **REST** | Representational State Transfer |

---

## 2. Overall Description

### 2.1 System Overview Diagram

```plantuml
@startuml
title System Overview - Solar & Green Energy Estimator (Team E4)

actor "User" as U

package "Client Interfaces" {
  [Web Frontend\n(Desktop & Mobile)] as Web
  [Python CLI Client] as CLI
}

package "Backend System (FastAPI - Layered & MVC)" {
  [REST API] as API
  [Solar & Weather Engine] as Core
  database "PostgreSQL" as DB
}

cloud "External Data Sources" {
  [PVGIS API\n(Solar Radiation & Yield)] as PVGIS
  [Open-Meteo API\n(Weather & Geocoding)] as Meteo
}

U --> Web : HTTP/HTTPS
U --> CLI : Terminal Commands
Web --> API : REST (JSON)
CLI --> API : REST (JSON)
API --> Core
Core --> DB : SQL
Core --> PVGIS : HTTP GET (JSON)
Core --> Meteo : HTTP GET (JSON)
@enduml
```

### 2.2 External Data Sources
1. **PVGIS API (European Commission JRC)**
   - **Endpoint:** `https://re.jrc.ec.europa.eu/api/v5_2/PVcalc`
   - **Access:** Public, free, no API key required (`outputformat=json`).
   - **Data Used:** Monthly and annual PV energy output (kWh), solar irradiation ($kWh/m^2$), and system performance based on `lat`, `lon`, `peakpower`, `loss`, `angle`, and `aspect`.
2. **Open-Meteo API**
   - **Forecast Endpoint:** `https://api.open-meteo.com/v1/forecast`
   - **Geocoding Endpoint:** `https://geocoding-api.open-meteo.com/v1/search`
   - **Access:** Public, free, no API key required (JSON).
   - **Data Used:** City-to-coordinate lookup (`latitude`, `longitude`) and 7-day forecasts for cloud cover (%), shortwave solar radiation ($W/m^2$), wind speed (km/h), temperature (°C), and WMO weather codes.

### 2.3 User Profiles
- **Homeowners / Prosumers:** Evaluate rooftop solar potential and monitor weather alerts via the Web interface.
- **Engineering Students / Analysts:** Run quick estimations and compare configurations via the CLI or Web interface.

### 2.4 Technical & Architectural Constraints
- Backend implemented in **Python (FastAPI)** with **PostgreSQL** persistence.
- Dual architectural implementation in `layered/` (Layered Architecture) and `mvc/` (Model-View-Controller).
- No native mobile app is required; responsive mobile views in the web frontend cover smartphone usage.

---

## 3. Use Cases

### 3.1 Use Case Diagram

```plantuml
@startuml
left to right direction
actor "User" as U
actor "PVGIS API" as PVGIS
actor "Open-Meteo API" as Meteo

rectangle "Solar & Green Energy Estimator" {
  usecase "UC1: Calculate Solar Yield\n& 7-Day Forecast" as UC1
  usecase "UC2: Compare Solar Scenarios\n& Locations" as UC2
  usecase "UC3: Manage Saved Systems\n& Weather Alerts" as UC3
}

U --> UC1
U --> UC2
U --> UC3
UC1 --> PVGIS
UC1 --> Meteo
UC2 --> PVGIS
UC3 --> Meteo
@enduml
```

### 3.2 Detailed Use Case Specifications

#### UC1: Calculate Solar Yield & 7-Day Forecast
- **Primary Actor:** User (Web or CLI)
- **Endpoint:** `POST /api/simulations`
- **Preconditions:** PVGIS and Open-Meteo APIs are reachable, or cached data exists in PostgreSQL.
- **Main Flow:**
  1. The user enters a location (city name or `lat`/`lon`) and PV parameters: `peak_power_kwp`, `tilt_angle`, `azimuth_angle`, and `system_loss_pct`.
  2. If a city name is given, the backend resolves coordinates via Open-Meteo Geocoding.
  3. The backend queries PVGIS for monthly/annual PV yield and Open-Meteo for the 7-day weather forecast.
  4. The backend calculates the adjusted 7-day yield estimate, stores the simulation in PostgreSQL, and returns JSON results.
- **Alternative Flows:**
  - **A1 (City Not Found):** Geocoding returns no match; API responds with `404 Not Found`.
  - **A2 (Invalid Parameters):** Invalid `kWp`, tilt, or loss values return `400 Bad Request`.
- **Postconditions:** Simulation output is displayed to the user and persisted in the database.

#### UC2: Compare Solar Scenarios & Locations
- **Primary Actor:** User (Web or CLI)
- **Endpoint:** `POST /api/comparisons`
- **Preconditions:** Two valid PV configurations (new inputs or saved systems) are specified.
- **Main Flow:**
  1. The user selects or enters Scenario A and Scenario B along with an optional electricity tariff (€/kWh).
  2. The backend retrieves PVGIS production metrics for both scenarios (from cache or live API).
  3. The backend computes annual energy difference (kWh and %), peak-month comparison, and estimated annual savings difference (€/year).
  4. The result is stored as a `ScenarioComparison` record and returned side by side.
- **Alternative Flows:**
  - **A1 (Upstream Timeout):** If PVGIS times out, the API returns `503 Service Unavailable`.
- **Postconditions:** Side-by-side comparison is displayed and saved.

#### UC3: Manage Saved Systems & Weather Alerts
- **Primary Actor:** User (Web or CLI)
- **Endpoints:** `GET /api/systems`, `POST /api/systems`, `PUT /api/systems/{id}`, `DELETE /api/systems/{id}`, `GET /api/systems/{id}/alerts`
- **Preconditions:** None for creating; at least one saved `SolarSystem` for updating, deleting, or checking alerts.
- **Main Flow:**
  1. The user creates, lists, updates, or deletes saved PV systems in PostgreSQL.
  2. When requesting alerts for a saved system, the backend fetches the 7-day Open-Meteo forecast for that system's location.
  3. The backend checks risk rules (e.g., cloud cover > 85% for 2+ days, wind speed > 60 km/h, or storm WMO codes), persists active `WeatherAlert` records, and returns them.
- **Alternative Flows:**
  - **A1 (System Not Found):** Requesting or modifying a non-existent system ID returns `404 Not Found`.
- **Postconditions:** Saved configurations are updated and active weather alerts are logged.

---

## 4. Functional Requirements

| ID | Mapped UC | Requirement Description |
| :--- | :--- | :--- |
| **FR-01** | UC1 | The system shall accept either a city name or geographic coordinates (`latitude`, `longitude`) as location input. |
| **FR-02** | UC1 | The system shall resolve city names to coordinates using the Open-Meteo Geocoding API. |
| **FR-03** | UC1 | The system shall validate PV inputs (`peak_power_kwp > 0`, `0 <= tilt_angle <= 90`, `-180 <= azimuth_angle <= 180`, `0 <= system_loss_pct <= 50`). |
| **FR-04** | UC1 | The system shall fetch monthly and annual PV yield data from the PVGIS API. |
| **FR-05** | UC1 | The system shall fetch 7-day cloud cover, radiation, temperature, and wind forecasts from Open-Meteo. |
| **FR-06** | UC1 | The system shall persist simulation inputs and outputs in PostgreSQL. |
| **FR-07** | UC2 | The system shall compare two PV scenarios side by side across locations or configurations. |
| **FR-08** | UC2 | The system shall compute energy output deltas (kWh and %) and estimated annual financial savings (€/year) using a user-provided electricity tariff. |
| **FR-09** | UC3 | The system shall support CRUD operations (`GET`, `POST`, `PUT`, `DELETE`) on saved `SolarSystem` records. |
| **FR-10** | UC3 | The system shall evaluate 7-day forecasts against weather risk thresholds and generate `WeatherAlert` entries. |
| **FR-11** | UC3 | The system shall store and return weather alerts associated with each saved system. |
| **FR-12** | UC1–UC3 | The system shall expose all operations via a unified JSON REST API consumed by both the Web Frontend and the Python CLI. |

---

## 5. Non-Functional Requirements

- **NFR-01 (Performance):** Database-cached responses shall complete under 500 ms; live external API requests (PVGIS + Open-Meteo) shall complete within 5 seconds under normal network conditions.
- **NFR-02 (Responsive UI):** The web interface shall render cleanly on desktop (1280px+) and mobile (360px–430px) screens without horizontal scrolling.
- **NFR-03 (Error Handling):** External API failures or timeouts shall return structured JSON error messages (`4xx`/`5xx`) without crashing the server.
- **NFR-04 (Dual Architecture Separation):** Business logic, data access, and presentation layers shall be cleanly separated in both the `layered/` and `mvc/` implementations.
- **NFR-05 (API Standards):** All endpoints shall follow RESTful HTTP conventions and return `application/json`.
- **NFR-06 (Data Validation):** All input payloads shall be validated on the backend (via Pydantic/FastAPI schemas) prior to external API calls or database writes.

---

## 6. Conceptual Data Model

```plantuml
@startuml
title Conceptual Data Model - Solar & Green Energy Estimator

entity "Location" as Loc {
  * location_id : UUID
  --
  city_name : String
  country : String
  latitude : Float
  longitude : Float
}

entity "SolarSystem" as Sys {
  * system_id : UUID
  --
  name : String
  peak_power_kwp : Float
  tilt_angle : Float
  azimuth_angle : Float
  system_loss_pct : Float
  is_saved : Boolean
  created_at : DateTime
}

entity "YieldSimulation" as Sim {
  * simulation_id : UUID
  --
  annual_kwh : Float
  monthly_kwh_json : JSON
  avg_daily_irradiation : Float
  simulated_at : DateTime
}

entity "WeatherForecast" as Wx {
  * forecast_id : UUID
  --
  forecast_date : Date
  cloud_cover_pct : Float
  wind_speed_kmh : Float
  shortwave_radiation : Float
  weather_code : Integer
}

entity "WeatherAlert" as Alert {
  * alert_id : UUID
  --
  severity : String
  alert_type : String
  message : String
  triggered_at : DateTime
  is_active : Boolean
}

entity "ScenarioComparison" as Comp {
  * comparison_id : UUID
  --
  tariff_eur_kwh : Float
  annual_kwh_diff : Float
  annual_savings_diff_eur : Float
  created_at : DateTime
}

Loc ||--o{ Sys : "hosts"
Loc ||--o{ Wx : "has forecasts"
Sys ||--o{ Sim : "produces"
Sys ||--o{ Alert : "receives"
Sim ||--o{ Comp : "compared in"
@enduml
```

---

## 7. Diagram-as-Code Artifacts
Standalone PlantUML source files (`.puml`) for both architectures are stored in:
- `documentation/diagram-as-code/layered/`
- `documentation/diagram-as-code/mvc/`

Each folder contains:
1. `softeng26-E4-data-conceptual.puml`
2. `softeng26-E4-activity.puml`
3. `softeng26-E4-state.puml`
4. `softeng26-E4-class.puml`
5. `softeng26-E4-api.puml`

---

## 8. AI Tool Usage Disclosure
AI assistants were used to help draft this SRS document, structure the functional requirements, and generate initial PlantUML diagrams. All external API endpoints (PVGIS and Open-Meteo), entity models, and architectural differences between Layered and MVC were reviewed and verified by the team. Detailed logs are stored in `documentation/ai-logs/`.  
