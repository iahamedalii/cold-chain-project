"""
demo_decision_engine.py

Manual smoke-test for Phase 6. Run directly:
    python demo_decision_engine.py

Exercises:
  1. The walkthrough scenario -- same risk, different uncertainty --
     confirming they produce different actions.
  2. All 9 risk/uncertainty combinations, using a synthetic cargo type
     with round-number cutoffs so it's easy to see which band each
     input falls into.
"""

from thresholds import InMemoryThresholdProvider, CargoThresholds
from alert_repository import InMemoryAlertRepository
from decision_engine import run_decision_engine


def demo_walkthrough_examples():
    print("=== Same risk (85%), different uncertainty ===")
    tp = InMemoryThresholdProvider()
    repo = InMemoryAlertRepository()

    shipment_a = {
        "shipment_id": 1001,
        "spoilage_risk": 0.85,
        "uncertainty": 0.03,
        "model_version": "lstm_mc_dropout_v1",
        "prediction_timestamp": "2026-08-04T10:00:00Z",
    }
    shipment_b = {
        "shipment_id": 1002,
        "spoilage_risk": 0.85,
        "uncertainty": 0.25,
        "model_version": "lstm_mc_dropout_v1",
        "prediction_timestamp": "2026-08-04T10:00:00Z",
    }

    result_a = run_decision_engine(shipment_a, "frozen_food", tp, repo)
    result_b = run_decision_engine(shipment_b, "frozen_food", tp, repo)

    print("Shipment A (uncertainty=0.03):", result_a)
    print("Shipment B (uncertainty=0.25):", result_b)

    assert result_a["action"] == "REROUTE", "confident high risk should reroute"
    assert result_b["action"] != "REROUTE", "uncertain high risk should NOT reroute"
    print("PASS: identical risk, different uncertainty -> different action\n")


def demo_full_matrix():
    print("=== All 9 risk/uncertainty combinations ===")
    tp = InMemoryThresholdProvider()
    repo = InMemoryAlertRepository()

    tp.set_thresholds(
        "test_cargo",
        CargoThresholds(
            risk_medium_cutoff=0.3,
            risk_high_cutoff=0.7,
            uncertainty_medium_cutoff=0.3,
            uncertainty_high_cutoff=0.7,
        ),
    )

    risk_values = {"LOW": 0.1, "MEDIUM": 0.5, "HIGH": 0.9}
    uncertainty_values = {"LOW": 0.1, "MEDIUM": 0.5, "HIGH": 0.9}

    shipment_id = 2000
    for risk_label, risk_val in risk_values.items():
        for unc_label, unc_val in uncertainty_values.items():
            shipment_id += 1
            prediction = {
                "shipment_id": shipment_id,
                "spoilage_risk": risk_val,
                "uncertainty": unc_val,
                "model_version": "lstm_mc_dropout_v1",
                "prediction_timestamp": "2026-08-04T10:00:00Z",
            }
            result = run_decision_engine(prediction, "test_cargo", tp, repo)
            print(
                f"risk={risk_label:<6} uncertainty={unc_label:<6} "
                f"-> action={result['action']}"
            )

    print(f"\nTotal alert rows recorded: {len(repo.all_alerts())}")


if __name__ == "__main__":
    demo_walkthrough_examples()
    demo_full_matrix()
