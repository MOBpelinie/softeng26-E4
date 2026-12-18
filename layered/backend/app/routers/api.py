from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.clients.open_meteo_client import OpenMeteoClient
from app.clients.pvgis_client import PVGISClient
from app.database import check_db_connection, get_db
from app.repositories.solar_repository import SolarRepository
from app.schemas import (
    ComparisonRequest,
    ComparisonResponse,
    SimulationRequest,
    SimulationResponse,
    SolarSystemRequest,
    SolarSystemResponse,
    SystemAlertsResponse,
)
from app.services.solar_service import (
    AlertService,
    ComparisonService,
    ExternalServiceError,
    NotFoundError,
    SimulationService,
    SystemService,
)

router = APIRouter(prefix="/api")


def _get_repo(db: Session = Depends(get_db)) -> SolarRepository:
    return SolarRepository(db)


@router.get("/health", tags=["Health"])
def health_check():
    db_ok = check_db_connection()
    return {
        "status": "ok" if db_ok else "degraded",
        "architecture": "layered",
        "database": "connected" if db_ok else "disconnected",
    }


@router.post(
    "/simulations",
    response_model=SimulationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Simulations"],
)
def create_simulation(
    req: SimulationRequest, repo: SolarRepository = Depends(_get_repo)
):
    svc = SimulationService(repo, PVGISClient(), OpenMeteoClient())
    try:
        return svc.run_simulation(req)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExternalServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post(
    "/comparisons",
    response_model=ComparisonResponse,
    tags=["Comparisons"],
)
def compare_scenarios(
    req: ComparisonRequest, repo: SolarRepository = Depends(_get_repo)
):
    sim_svc = SimulationService(repo, PVGISClient(), OpenMeteoClient())
    comp_svc = ComparisonService(repo, sim_svc)
    try:
        return comp_svc.compare(req)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExternalServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/systems", response_model=List[SolarSystemResponse], tags=["Systems"])
def list_systems(repo: SolarRepository = Depends(_get_repo)):
    svc = SystemService(repo, OpenMeteoClient())
    return svc.list_systems()


@router.post(
    "/systems",
    response_model=SolarSystemResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Systems"],
)
def create_system(
    req: SolarSystemRequest, repo: SolarRepository = Depends(_get_repo)
):
    svc = SystemService(repo, OpenMeteoClient())
    try:
        return svc.create_system(req)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExternalServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.put("/systems/{system_id}", response_model=SolarSystemResponse, tags=["Systems"])
def update_system(
    system_id: UUID,
    req: SolarSystemRequest,
    repo: SolarRepository = Depends(_get_repo),
):
    svc = SystemService(repo, OpenMeteoClient())
    try:
        return svc.update_system(system_id, req)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExternalServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.delete(
    "/systems/{system_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Systems"]
)
def delete_system(system_id: UUID, repo: SolarRepository = Depends(_get_repo)):
    svc = SystemService(repo, OpenMeteoClient())
    try:
        svc.delete_system(system_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/systems/{system_id}/alerts",
    response_model=SystemAlertsResponse,
    tags=["Systems"],
)
def get_system_alerts(system_id: UUID, repo: SolarRepository = Depends(_get_repo)):
    svc = AlertService(repo, OpenMeteoClient())
    try:
        return svc.evaluate_weather_risks(system_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExternalServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
