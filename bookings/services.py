from datetime import datetime, timedelta, timezone

from .models import Booking


def has_booking_conflict(staff, start_datetime, end_datetime, exclude_booking_id=None):
    """
    Returns True if the given staff member has an existing active booking
    that overlaps with the requested [start_datetime, end_datetime] window.

    Overlap condition: existing.start < new.end AND existing.end > new.start
    """
    qs = Booking.objects.filter(
        staff=staff,
        status__in=[Booking.Status.CONFIRMED],
        start_datetime__lt=end_datetime,
        end_datetime__gt=start_datetime,
    )

    if exclude_booking_id is not None:
        qs = qs.exclude(pk=exclude_booking_id)

    return qs.exists()


def get_available_slots(staff, service, date):
    """
    Returns a list of available start datetimes for a given staff, service, and date.

    Steps:
    1. Get staff working hours for that day of the week.
    2. Generate all possible slots of service.duration_minutes length.
    3. Remove slots that conflict with existing confirmed bookings.
    """
    from staff.models import WorkingHours

    day_of_week = date.weekday()  # 0=Monday … 6=Sunday

    try:
        wh = WorkingHours.objects.get(staff=staff, day_of_week=day_of_week)
    except WorkingHours.DoesNotExist:
        return []

    duration = timedelta(minutes=service.duration_minutes)
    slot_start = datetime.combine(date, wh.start_time, tzinfo=timezone.utc)
    work_end = datetime.combine(date, wh.end_time, tzinfo=timezone.utc)

    # Fetch existing confirmed bookings for this staff on this date
    confirmed = Booking.objects.filter(
        staff=staff,
        status=Booking.Status.CONFIRMED,
        start_datetime__date=date,
    )

    available = []
    while slot_start + duration <= work_end:
        slot_end = slot_start + duration
        conflict = confirmed.filter(
            start_datetime__lt=slot_end,
            end_datetime__gt=slot_start,
        ).exists()
        if not conflict:
            available.append(slot_start.isoformat())
        slot_start += duration

    return available
