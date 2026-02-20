"""
Care Flow Simulator - Patient journey funnel simulation logic.
"""

from typing import Dict, List, Any
import math


def _clamp(value: float, lo: float, hi: float) -> float:
    """Clamp value between lo and hi."""
    return max(lo, min(hi, float(value)))


def _safe_div(num: float, denom: float, default: float = 0.0) -> float:
    """Safe division; returns default if denominator is zero or NaN."""
    if denom is None or denom == 0 or (isinstance(denom, float) and math.isnan(denom)):
        return default
    return num / denom


def simulate_funnel(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Simulate a patient journey funnel for an advanced mental health clinic.

    Stages: Website Visitors -> Consultations -> Insurance Approved ->
            Treatment Started -> Treatment Completed

    Args:
        params: Dictionary with keys:
            - monthly_visitors: int
            - consultation_booking_rate_pct: float 0-100
            - insurance_approval_time_days: int
            - insurance_approval_rate_pct: float 0-100
            - days_from_approval_to_first_session: int
            - missed_session_rate_pct: float 0-50
            - typical_course_length_sessions: int
            - avg_sessions_per_week: float
            - machines_available: int
            - operating_hours_per_day: float
            - days_open_per_week: int
            - avg_session_duration_minutes: float
            - buffer_time_minutes: float

    Returns:
        Dict with visitors, consults, approvals, starts, completes,
        completion_rate, dropoff_rates, momentum_risk_score,
        capacity_sessions_per_week, required_sessions_per_week,
        utilization_pct, notes
    """
    # Safe extraction with defaults
    def get(name: str, default: Any) -> Any:
        val = params.get(name, default)
        if val is None:
            return default
        try:
            return type(default)(val)
        except (TypeError, ValueError):
            return default

    visitors = max(0, int(get("monthly_visitors", 5000)))
    booking_pct = _clamp(float(get("consultation_booking_rate_pct", 20)), 0, 100)
    approval_time_days = _clamp(int(get("insurance_approval_time_days", 10)), 1, 30)
    approval_pct = _clamp(float(get("insurance_approval_rate_pct", 70)), 0, 100)
    days_to_first = _clamp(int(get("days_from_approval_to_first_session", 5)), 0, 21)
    missed_pct = _clamp(float(get("missed_session_rate_pct", 15)), 0, 50)
    course_length = _clamp(int(get("typical_course_length_sessions", 30)), 10, 40)
    avg_sessions_week = _clamp(float(get("avg_sessions_per_week", 5)), 1, 7)
    machines = _clamp(int(get("machines_available", 4)), 1, 20)
    op_hours = _clamp(float(get("operating_hours_per_day", 8)), 4, 16)
    days_open = _clamp(int(get("days_open_per_week", 5)), 3, 7)
    session_mins = _clamp(float(get("avg_session_duration_minutes", 20)), 10, 60)
    buffer_mins = _clamp(float(get("buffer_time_minutes", 10)), 0, 30)

    # Stage counts
    consults = max(0, int(round(visitors * (booking_pct / 100))))
    approvals = max(0, int(round(consults * (approval_pct / 100))))

    start_rate = _clamp(
        0.95
        - 0.01 * (approval_time_days - 10)
        - 0.015 * (days_to_first - 5),
        0.30,
        0.95,
    )
    starts = max(0, int(round(approvals * start_rate)))

    complete_rate = _clamp(
        0.85
        - 0.008 * missed_pct
        - 0.002 * (course_length - 30),
        0.20,
        0.90,
    )
    completes = max(0, int(round(starts * complete_rate)))

    # Completion rate: completes / visitors
    completion_rate = _safe_div(completes, visitors, 0.0)
    completion_rate = _clamp(completion_rate, 0, 1)

    # Drop-off rates by stage (percentage that dropped at each transition)
    dropoff_rates: Dict[str, float] = {}
    dropoff_rates["Visitors → Consultations"] = (
        100 * (1 - _safe_div(consults, visitors, 1)) if visitors > 0 else 0
    )
    dropoff_rates["Consultations → Approvals"] = (
        100 * (1 - _safe_div(approvals, consults, 1)) if consults > 0 else 0
    )
    dropoff_rates["Approvals → Starts"] = (
        100 * (1 - _safe_div(starts, approvals, 1)) if approvals > 0 else 0
    )
    dropoff_rates["Starts → Completions"] = (
        100 * (1 - _safe_div(completes, starts, 1)) if starts > 0 else 0
    )

    # Momentum Risk Score
    risk = 20.0
    if approval_time_days > 10:
        risk += 2 * (approval_time_days - 10)
    if days_to_first > 5:
        risk += 3 * (days_to_first - 5)
    risk += 1.2 * missed_pct
    momentum_risk_score = _clamp(risk, 0, 100)

    # Capacity
    session_slot_minutes = session_mins + buffer_mins
    sessions_per_machine_per_day = max(
        0,
        int(math.floor((op_hours * 60) / max(0.001, session_slot_minutes))),
    )
    capacity_sessions_per_week = max(
        0,
        sessions_per_machine_per_day * days_open * machines,
    )

    required_sessions_per_week = max(0.0, starts * avg_sessions_week)
    utilization_pct = _clamp(
        100 * required_sessions_per_week / max(1, capacity_sessions_per_week),
        0,
        250,
    )

    notes: List[str] = []
    if utilization_pct > 110:
        notes.append("CRITICAL: Utilization > 110%. Capacity severely exceeded.")
    elif utilization_pct > 85:
        notes.append("WARNING: Utilization > 85%. Consider expanding capacity.")
    if momentum_risk_score > 70:
        notes.append("High momentum risk: delays and missed sessions may hurt outcomes.")
    if notes:
        pass  # notes already populated
    else:
        notes.append("Simulation complete. No alerts.")

    return {
        "visitors": visitors,
        "consults": consults,
        "approvals": approvals,
        "starts": starts,
        "completes": completes,
        "completion_rate": completion_rate,
        "dropoff_rates": dropoff_rates,
        "momentum_risk_score": momentum_risk_score,
        "capacity_sessions_per_week": capacity_sessions_per_week,
        "required_sessions_per_week": required_sessions_per_week,
        "utilization_pct": utilization_pct,
        "notes": notes,
    }
