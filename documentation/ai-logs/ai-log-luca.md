# AI Interaction & Verification Log — Luca-Alexandru Cornaciu (`Gonzales04`)
**Project:** Solar & Green Energy Estimator (`softeng26-E4`)  
**Deliverable:** Deliverable 1 (SRS & Diagram-as-Code)  
**AI Tool Used:** Gemini  

---

## 1. Scope of AI Assistance
As encouraged by the course guidelines, Gemini was used to accelerate the specification and diagram-as-code authoring process for the **Model-View-Controller (MVC)** architectural documentation and project management setup:
1. **Requirements & Theme Analysis:** Evaluated candidate public APIs from the course catalogue (PVGIS and Open-Meteo) to ensure zero-key authentication, clean JSON payloads, and alignment with the 3 required use cases for a 2-person team.
2. **MVC PlantUML Generation:** Generated initial PlantUML source code for the 5 MVC diagrams (`softeng26-E4-data-conceptual.puml`, `softeng26-E4-activity.puml`, `softeng26-E4-state.puml`, `softeng26-E4-class.puml`, and `softeng26-E4-api.puml`).
3. **Project Board Decomposition:** Structured GitHub Projects tasks across both team members (`MOBpelinie` and `Gonzales04`).

---

## 2. Key Prompts Used
* *Prompt 1 (Topic & Use Case Scoping):* "Analyze the NTUA Software Engineering Deliverable 1 requirements for a 2-member team and propose a realistic application combining PVGIS and Open-Meteo APIs with 3 clear use cases."
* *Prompt 2 (MVC Diagram-as-Code Generation):* "Generate valid PlantUML diagrams (conceptual data model, activity, state, MVC class diagram separating Models/Views/Controllers/ExternalClients, and REST API diagram) aligned with FastAPI, PostgreSQL, and the 6 domain entities: Location, SolarSystem, YieldSimulation, WeatherForecast, WeatherAlert, ScenarioComparison."

---

## 3. Manual Review & Verification Steps
To avoid blind copy-paste and ensure full consistency across the repository:
* **Cross-Architecture Consistency Check:** Verified that entity names (`Location`, `SolarSystem`, `YieldSimulation`, `WeatherForecast`, `WeatherAlert`, `ScenarioComparison`) and REST endpoint paths (`/api/simulations`, `/api/comparisons`, `/api/systems`, `/api/systems/{id}/alerts`) match the SRS document and Layered architecture diagrams authored by Gabriel (`MOBpelinie`).
* **MVC Separation Check:** Confirmed that the class diagram explicitly isolates `WebDesktopView`, `WebMobileView`, and `CLIView` from `Controllers` and `Models`.
* **Syntax & Rendering Validation:** Rendered all 5 `.puml` files using PlantUML to verify zero syntax errors and clear visual layout.
- **Repository & Board Verification:** Verified public repository visibility, GitHub Projects Kanban board completion, and contributor attribution on 2026-12-06.