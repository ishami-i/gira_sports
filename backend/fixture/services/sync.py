from .api_client import (
    get_leagues,
    get_standings,
    get_fixtures,
    get_lineups,
)

from .populate_db import (
    populate_leagues,
    populate_standings,
    populate_fixtures,
    populate_lineups,
)


def sync_leagues():
    """Fetch and save leagues and their seasons."""
    data = get_leagues()
    return populate_leagues(data)


def sync_standings(league_id, season):
    """Fetch and save standings for a league and season."""
    data = get_standings(league_id, season)
    return populate_standings(data, league_id)


def sync_fixtures(league_id=None, season=None):
    """Fetch and save fixtures."""
    data = get_fixtures(
        league_id=league_id,
        season=season,
    )
    return populate_fixtures(data)


def sync_lineups(fixture_id):
    """Fetch and save lineups for a fixture."""
    data = get_lineups(fixture_id)
    return populate_lineups(data, fixture_id)