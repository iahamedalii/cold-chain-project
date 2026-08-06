"""
thresholds.py

Defines cargo-type-specific risk/uncertainty thresholds for the Decision
Engine (Phase 6). Thresholds are NOT hardcoded into decision logic --
they are looked up through a ThresholdProvider, so:

  1. Different cargo types (vaccines, frozen food, etc.) can have
     different policies without touching decision_engine.py.
  2. When the Foundation track's DB schema has a thresholds table,
     we swap InMemoryThresholdProvider for a DBThresholdProvider
     without changing any code that calls get_thresholds().
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass(frozen=True)
class CargoThresholds:
    """
    Four cutoffs fully define the LOW / MEDIUM / HIGH bands for both
    risk and uncertainty, for one cargo type.

        risk <  risk_medium_cutoff                    -> LOW
        risk >= risk_medium_cutoff, < risk_high_cutoff -> MEDIUM
        risk >= risk_high_cutoff                       -> HIGH

    (same pattern for uncertainty_medium_cutoff / uncertainty_high_cutoff)

    frozen=True makes instances immutable -- once a policy is looked
    up mid-decision, nothing downstream can accidentally mutate it.
    """
    risk_medium_cutoff: float
    risk_high_cutoff: float
    uncertainty_medium_cutoff: float
    uncertainty_high_cutoff: float


class ThresholdProvider(ABC):
    """
    Abstract interface. decision_engine.py only ever talks to this
    interface -- never to a concrete implementation directly. That's
    what lets us swap the in-memory version for a real DB-backed one
    later without touching decision logic.
    """

    @abstractmethod
    def get_thresholds(self, cargo_type: str) -> CargoThresholds:
        raise NotImplementedError


class InMemoryThresholdProvider(ThresholdProvider):
    """
    Default implementation for now: a Python dict of
    cargo_type -> CargoThresholds. This is what the Decision Engine
    uses today, since Foundation's DB schema doesn't have a
    thresholds table yet.
    """

    def __init__(self):
        self._thresholds = {
            # Vaccines: low tolerance for spoilage -> act on a
            # moderate signal (60%) rather than wait for certainty.
            "vaccine": CargoThresholds(
                risk_medium_cutoff=0.35,
                risk_high_cutoff=0.60,
                uncertainty_medium_cutoff=0.10,
                uncertainty_high_cutoff=0.20,
            ),
            # Frozen food: more margin, false reroutes are pure cost
            # with no safety upside -> require stronger evidence (80%).
            "frozen_food": CargoThresholds(
                risk_medium_cutoff=0.50,
                risk_high_cutoff=0.80,
                uncertainty_medium_cutoff=0.10,
                uncertainty_high_cutoff=0.20,
            ),
            # Fallback policy for any cargo_type not explicitly
            # configured -- keeps the system from crashing on an
            # unrecognized cargo type. Sits between the two above.
            "default": CargoThresholds(
                risk_medium_cutoff=0.40,
                risk_high_cutoff=0.70,
                uncertainty_medium_cutoff=0.10,
                uncertainty_high_cutoff=0.20,
            ),
        }

    def get_thresholds(self, cargo_type: str) -> CargoThresholds:
        return self._thresholds.get(cargo_type, self._thresholds["default"])

    def set_thresholds(self, cargo_type: str, thresholds: CargoThresholds) -> None:
        """
        Lets a policy be updated at runtime -- e.g. from a future
        admin API route like PUT /admin/thresholds/<cargo_type> --
        without a code deploy.
        """
        self._thresholds[cargo_type] = thresholds
