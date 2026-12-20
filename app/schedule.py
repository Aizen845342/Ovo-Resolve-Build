from app.models import Deal, Schedule


def calculate_schedule(deal: Deal) -> Schedule | None:
    if deal.launch_deadline is None:
        return None
    available = (
        deal.launch_deadline - deal.currenttime
    ).total_seconds() / 3600
    durations = [
        deal.policy.production_hours,
        deal.policy.review_hours,
        deal.policy.revision_hours
    ]
    if any(hours is None for hours in durations):

        return Schedule(
            status="at_risk" if available < 0 else "unknown",
            available_hours=available
        )
    required = sum(
        hours for hours in durations
        if hours is not None
    )
    slack = available - required
    return Schedule(
        status="feasible" if slack >= 0 else "at_risk",
        available_hours=available,
        required_hours=required,
        slack_hours=slack
    )