
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Alert:
    alert_id: int
    shipment_id: int
    risk_level: str
    uncertainty_level: str
    action: str
    decision_timestamp: str


class AlertRepository(ABC):
    @abstractmethod
    def create_alert(
        self,
        shipment_id: int,
        risk_level: str,
        uncertainty_level: str,
        action: str,
        decision_timestamp: str,
    ) -> int:
        """Persists an alert row and returns the new alert_id."""
        raise NotImplementedError


class InMemoryAlertRepository(AlertRepository):
    """
    Test/dev stand-in for the real `alerts` table. Keeps rows in a
    Python list so unit tests can assert against them with no DB
    connection required.
    """

    def __init__(self):
        self._alerts: list[Alert] = []
        self._next_id = 1

    def create_alert(
        self,
        shipment_id: int,
        risk_level: str,
        uncertainty_level: str,
        action: str,
        decision_timestamp: str,
    ) -> int:
        alert = Alert(
            alert_id=self._next_id,
            shipment_id=shipment_id,
            risk_level=risk_level,
            uncertainty_level=uncertainty_level,
            action=action,
            decision_timestamp=decision_timestamp,
        )
        self._alerts.append(alert)
        self._next_id += 1
        return alert.alert_id

    def all_alerts(self) -> list[Alert]:
        """Test helper -- not part of the AlertRepository interface."""
        return list(self._alerts)
