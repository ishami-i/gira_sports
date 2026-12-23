import logging

from django.conf import settings
from django.utils import timezone

from fixture.models import LeagueSeason, SyncState

from .api_client import APIFootballError, get_fixtures, get_leagues, get_standings
from .populate_db import populate_fixtures, populate_leagues, populate_standings

logger = logging.getLogger(__name__)


def sync_leagues(league_id=None):
    """Fetch and save leagues and their seasons."""
    return populate_leagues(get_leagues(league_id=league_id))


def sync_standings(league_id, season):
    """Fetch and save standings for a league and season."""
    return populate_standings(get_standings(league_id, season), league_id)


def sync_fixtures(league_id, season):
    """Fetch and save a season's fixtures and scores."""
    return populate_fixtures(get_fixtures(league_id=league_id, season=season))


def current_season(league_id):
    """The season to follow; asks the API only when the database can't say."""
    if settings.FIXTURE_SEASON:
        year = settings.FIXTURE_SEASON
        if not LeagueSeason.objects.filter(league__external_id=league_id, year=year).exists():
            sync_leagues(league_id)
        return year

    known = LeagueSeason.objects.filter(league__external_id=league_id, current=True)
    season = known.order_by("-year").first()
    if not season or (season.end_date and season.end_date < timezone.now().date()):
        sync_leagues(league_id)
        season = known.order_by("-year").first()
    if not season:
        raise APIFootballError(f"No current season found for league {league_id}.")
    return season.year


def sync_all():
    """Sync every followed league. Returns (fixtures_saved, errors)."""
    saved, errors = 0, []
    for league_id in settings.FIXTURE_LEAGUES:
        try:
            saved += sync_fixtures(league_id, current_season(league_id))
        except APIFootballError as error:
            logger.warning("Sync failed for league %s: %s", league_id, error)
            errors.append(f"league {league_id}: {error}")

    if saved and not errors:
        SyncState.objects.update_or_create(name="fixtures", defaults={"last_success": timezone.now()})
    return saved, errors