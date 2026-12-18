from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from models.database import check_db_connection, get_db
from models.domain import (
    compare_scenarios,
    create_saved_system,
    delete_saved_system,
    evaluate_system_alerts,
    list_saved_systems,
    run_simulation,
    update_saved_system,
)
from models.external_apis import CityNotFoundError, ExternalAPIError
from views.serializers import (
    ComparisonRequest,
    ComparisonResponse,
    SimulationRequest,
    SimulationResponse,
    SolarSystemRequest,
    SolarSystemResponse,
    SystemAlertsResponse,
    format_alerts,
    format_comparison,
    format_health,
    format_simulation,
    format_system,
)

router = APIRouter(prefix="/api")


@router.get("/health", tags=["Health"])
def health_check():
    return format_health(check_db_connection())


@router.post(
    "/simulations",
    response_model=SimulationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Simulations"],
)
def create_simulation_endpoint(
    payload: SimulationRequest, db: Session = Depends(get_db)
):
    try:
        sim, system, loc = run_simulation(db, payload.model_dump())
        return format_simulation(sim, system, loc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExternalAPIError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post(
    "/comparisons",
    response_model=ComparisonResponse,
    status_code=status.HTTP_200_OK,
    tags=["Comparisons"],
)
def compare_scenarios_endpoint(
    payload: ComparisonRequest, db: Session = Depends(get_db)
):
    try:
        result = compare_scenarios(
            db,
            payload.scenario_a.model_dump(),
            payload.scenario_b.model_dump(),
            payload.tariff_eur_kwh,
        )
        return format_comparison(
            result["comparison"], result["scenario_a"], result["scenario_b"]
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExternalAPIError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get(
    "/systems",
    response_model=List[SolarSystemResponse],
    tags=["Systems"],
)
def list_systems_endpoint(db: Session = Depends(get_db)):
    systems = list_saved_systems(db)
    return [format_system(s) for s in systems]


@router.post(
    "/systems",
    response_model=SolarSystemResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Systems"],
)
def create_system_endpoint(
    payload: SolarSystemRequest, db: Session = Depends(get_db)
):
    try:
        system = create_saved_system(db, payload.model_dump())
        return format_system(system)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExternalAPIError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.put(
    "/systems/{system_id}",
    response_model=SolarSystemResponse,
    tags=["Systems"],
)
def update_system_endpoint(
    system_id: UUID, payload: SolarSystemRequest, db: Session = Depends(get_db)
):
    try:
        system = update_saved_system(db, system_id, payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except CityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExternalAPIError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    if not system:
        raise HTTPException(status_code=404, detail="Solar system not found.")
    return format_system(system)


@router.delete(
    "/systems/{system_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Systems"],
)
def delete_system_endpoint(system_id: UUID, db: Session = Depends(get_db)):
    deleted = delete_saved_system(db, system_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Solar system not found.")
    return None


@router.get(
    "/systems/{system_id}/alerts",
    response_model=SystemAlertsResponse,
    tags=["Systems"],
)
def get_system_alerts_endpoint(system_id: UUID, db: Session = Depends(get_db)):
    try:
        result = evaluate_system_alerts(db, system_id)
    except ExternalAPIError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    if result is None:
        raise HTTPException(status_code=404, detail="Solar system not found.")
    status_label, alerts = result
    return format_alerts(system_id, status_label, alerts)