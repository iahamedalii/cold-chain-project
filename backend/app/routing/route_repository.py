"""
route_repository.py

Stub persistence layer for the `routes` table (schema fixed in Phase
3). Same pattern as alert_repository.py from Phase 6 -- an interface
plus an in-memory stand-in for now, swappable for a real DB-backed
implementation once wired to Postgres.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Route:
    route_id: int
    shipment_id: int
    original_destination: str
    recommended_destination: str
    path: list
    distance_km: float
    estimated_arrival_minutes: float
    risk_reduction_pct: float


class RouteRepository(ABC):
    @abstractmethod
    def create_route(
        self,
        shipment_id: int,
        original_destination: str,
        recommended_destination: str,
        path: list,
        distance_km: float,
        estimated_arrival_minutes: float,
        risk_reduction_pct: float,
    ) -> int:
        """Persists a route row and returns the new route_id."""
        raise NotImplementedError


class InMemoryRouteRepository(RouteRepository):
    def __init__(self):
        self._routes: list[Route] = []
        self._next_id = 1

    def create_route(
        self,
        shipment_id: int,
        original_destination: str,
        recommended_destination: str,
        path: list,
        distance_km: float,
        estimated_arrival_minutes: float,
        risk_reduction_pct: float,
    ) -> int:
        route = Route(
            route_id=self._next_id,
            shipment_id=shipment_id,
            original_destination=original_destination,
            recommended_destination=recommended_destination,
            path=path,
            distance_km=distance_km,
            estimated_arrival_minutes=estimated_arrival_minutes,
            risk_reduction_pct=risk_reduction_pct,
        )
        self._routes.append(route)
        self._next_id += 1
        return route.route_id

    def all_routes(self) -> list:
        """Test helper -- not part of the RouteRepository interface."""
        return list(self._routes)