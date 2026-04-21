"""
metrics.py — Call analytics and conversion funnel tracker.
Logs every call outcome and computes business metrics aligned with the
NIAT AI Bootcamp success metrics: leads tapped, calls done, registrations, attended.
"""

from collections import Counter
from datetime import datetime

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Estimated cost per automated call (infra + API costs in INR)
COST_PER_CALL_INR = 5.0


class MetricsTracker:
    """Tracks call outcomes and computes conversion funnel metrics."""

    def __init__(self):
        """Initialise with an empty call log."""
        self._logs: list = []

    def log(self, result: dict) -> None:
        """Append a call result to the log with a UTC timestamp."""
        entry = {**result, "timestamp": datetime.utcnow().isoformat()}
        self._logs.append(entry)
        logger.info("[Metrics] outcome=%s  lead=%s",
                    result.get("outcome"), result.get("lead_id"))

    def get_funnel(self) -> dict:
        """
        Return the full conversion funnel matching the document success metrics:
        Leads Tapped -> Successful Call Done -> Registrations -> Attended.
        """
        total = len(self._logs)
        outcomes = Counter(r["outcome"] for r in self._logs)
        connected = total - outcomes.get("NO_ANSWER", 0)
        interested = outcomes.get("INTERESTED", 0) + outcomes.get("REGISTERED", 0)
        registered = outcomes.get("REGISTERED", 0)
        callbacks = outcomes.get("CALLBACK", 0)

        total_cost = total * COST_PER_CALL_INR
        cost_per_reg = round(total_cost / registered, 2) if registered else None
        cost_per_interested = round(total_cost / interested, 2) if interested else None

        return {
            # Primary funnel (matches doc success metrics)
            "leads_tapped": total,
            "successful_calls_done": connected,
            "registrations": registered,
            # Rates
            "connect_rate_pct": round(connected / total * 100, 1) if total else 0,
            "interest_rate_pct": round(interested / connected * 100, 1) if connected else 0,
            "conversion_rate_pct": round(registered / interested * 100, 1) if interested else 0,
            # Cost metrics (secondary goal: reduce cost per registration)
            "total_cost_inr": total_cost,
            "cost_per_registration": cost_per_reg,
            "cost_per_interested": cost_per_interested,
            # Breakdown
            "callbacks_scheduled": callbacks,
            "outcome_breakdown": dict(outcomes),
            # Drop-off analysis (where leads disengage)
            "drop_off_analysis": self._drop_off_analysis(),
        }

    def _drop_off_analysis(self) -> dict:
        """Count NOT_INTERESTED outcomes by the stage they dropped off at."""
        drop_offs: dict = {}
        for entry in self._logs:
            if entry.get("outcome") == "NOT_INTERESTED" and entry.get("drop_off_stage"):
                stage = str(entry["drop_off_stage"])
                # Normalise "Stage.OBJECTION" -> "objection"
                if "." in stage:
                    stage = stage.rsplit(".", maxsplit=1)[-1].lower()
                drop_offs[stage] = drop_offs.get(stage, 0) + 1
        return drop_offs

    def get_logs(self) -> list:
        """Return all raw call logs."""
        return self._logs

    def print_report(self) -> None:
        """Print a formatted analytics report to stdout."""
        f = self.get_funnel()
        print("\n========== CALL ANALYTICS REPORT ==========")
        print(f"  Leads Tapped           : {f['leads_tapped']}")
        print(f"  Successful Calls Done  : {f['successful_calls_done']}  ({f['connect_rate_pct']}%)")
        print(
            f"  Leads Interested       : "
            f"{f['outcome_breakdown'].get('INTERESTED', 0)}  ({f['interest_rate_pct']}%)"
        )
        print(f"  Registrations          : {f['registrations']}  ({f['conversion_rate_pct']}%)")
        print(f"  Callbacks Scheduled    : {f['callbacks_scheduled']}")
        print(f"  Outcome Breakdown      : {f['outcome_breakdown']}")
        print(f"  Drop-off Analysis      : {f['drop_off_analysis']}")
        print(f"  Total Cost (INR)       : Rs {f['total_cost_inr']}")
        print(f"  Cost per Registration  : Rs {f['cost_per_registration']}")
        print("============================================\n")
