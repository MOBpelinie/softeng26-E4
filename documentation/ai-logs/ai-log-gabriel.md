# AI Tool Usage Log — Gabriel Danilov (`MOBpelinie`)

- **Course:** Software Engineering (3205), ECE NTUA
- **Team:** E4 (`softeng26-E4`)
- **Deliverable:** Deliverable 1 (Requirements & Diagram-as-Code)
- **Date:** December 6, 2026

## Tools Used
- **Gemini** (architecture planning, SRS drafting, and PlantUML generation)

## Summary of AI-Assisted Tasks
1. **Topic & API Selection:** Evaluated candidate free public APIs from the course appendix and selected **PVGIS** (`PVcalc`) and **Open-Meteo** (`forecast` + `geocoding`) for the *Solar & Green Energy Estimator* application.
2. **SRS Drafting (`documentation/requirements/srs-softeng26-E4.md`):** Generated the initial Markdown structure, 3 Use Cases (`UC1`–`UC3`), functional requirements table (`FR-01`–`FR-12`), non-functional requirements (`NFR-01`–`NFR-06`), and embedded PlantUML overview/use-case/data diagrams.
3. **Layered Architecture Diagrams (`documentation/diagram-as-code/layered/`):** Generated and structured the 5 standalone `.puml` files:
   - `softeng26-E4-data-conceptual.puml`
   - `softeng26-E4-activity.puml`
   - `softeng26-E4-state.puml`
   - `softeng26-E4-class.puml` (Presentation / Service / Repository / External Client layers)
   - `softeng26-E4-api.puml`

## Manual Verification & Adjustments
- Verified that all external endpoints (PVGIS and Open-Meteo) are publicly accessible without API keys and return JSON.
- Aligned tech stack choices across the team (`Python/FastAPI` + `PostgreSQL`) and ensured consistent entity names and REST API routes between the Layered (`MOBpelinie`) and MVC (`Gonzales04`) diagram sets.
- Reviewed PlantUML syntax and repository folder naming against Deliverable 1 guidelines.
