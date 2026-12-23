"""Lineups are fetched the first time someone asks, then served from the database."""
from datetime import timedelta

from django.db.models import Q
from django.utils import timezone

from fixture.models import Fixture

from .api_client import APIFootballError, get_lineups
from .populate_db import populate_lineups

RETRY_AFTER = timedelta(minutes=10)          # not published yet: ask again later
FINISHED_RETRY_AFTER = timedelta(hours=24)   # finished with none: unlikely to appear
ERROR_RETRY_AFTER = timedelta(minutes=1)
FINISHED = ("FT", "AET", "PEN", "AWD", "WO")


def ensure_lineups(fixture):
    """Make sure the fixture's lineups are stored, calling the API only if needed."""
    if fixture.lineups.count() >= 2:
        return

    now = timezone.now()
    wait = FINISHED_RETRY_AFTER if fixture.status_short in FINISHED else RETRY_AFTER

    # Claim the fetch in one UPDATE so simultaneous clicks make only one API call.
    claimed = Fixture.objects.filter(
        Q(lineups_checked_at__isnull=True) | Q(lineups_checked_at__lte=now - wait),
        pk=fixture.pk,
    ).update(lineups_checked_at=now)
    if not claimed:
        return

    try:
        populate_lineups(get_lineups(fixture.external_id), fixture.external_id)
    except APIFootballError:
        Fixture.objects.filter(pk=fixture.pk).update(
            lineups_checked_at=now - wait + ERROR_RETRY_AFTER
        )
        raise