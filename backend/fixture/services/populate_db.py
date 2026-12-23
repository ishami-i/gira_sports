
from django.db import transaction
from django.utils.dateparse import parse_date, parse_datetime

from fixture.models import (
    League,
    LeagueSeason,
    Team,
    Standing,
    Fixture,
    Lineup,
    LineupPlayer,
)

from .transformer import (
    transform_leagues,
    transform_standings,
    transform_fixtures,
    transform_lineups,
)


def get_or_create_team(team_data):
    """Create or update a team using its API-Football ID."""
    external_id = team_data.get("external_id")

    if not external_id:
        return None

    team, _ = Team.objects.update_or_create(
        external_id=external_id,
        defaults={
            "name": team_data.get("name") or "",
            "logo": team_data.get("logo") or "",
        },
    )

    return team


def get_season(league, year):
    """Find or create a league season."""
    if not league or not year:
        return None

    season, _ = LeagueSeason.objects.get_or_create(
        league=league,
        year=year,
        defaults={
            "coverage": {},
        },
    )

    return season


@transaction.atomic
def populate_leagues(data):
    """Save leagues and their available seasons."""
    transformed_data = transform_leagues(data)
    saved_count = 0

    for item in transformed_data:
        external_id = item.get("external_id")

        if not external_id:
            continue

        league, _ = League.objects.update_or_create(
            external_id=external_id,
            defaults={
                "name": item.get("name") or "",
                "country": item.get("country") or "",
                "country_code": item.get("country_code") or "",
                "logo": item.get("logo") or "",
                "flag": item.get("flag") or "",
            },
        )

        for season_data in item.get("seasons", []):
            year = season_data.get("year")

            if not year:
                continue

            LeagueSeason.objects.update_or_create(
                league=league,
                year=year,
                defaults={
                    "start_date": parse_date(season_data["start_date"])
                    if season_data.get("start_date") else None,
                    "end_date": parse_date(season_data["end_date"])
                    if season_data.get("end_date") else None,
                    "current": season_data.get("current", False),
                    "coverage": season_data.get("coverage") or {},
                },
            )

        saved_count += 1

    return saved_count


@transaction.atomic
def populate_standings(data, league_id):
    """Save standings for a particular league."""
    transformed_data = transform_standings(data)

    league = League.objects.get(external_id=league_id)
    saved_count = 0

    for item in transformed_data:
        season = get_season(league, item.get("season_year"))

        if not season:
            continue

        team = get_or_create_team(item.get("team", {}))

        if not team:
            continue

        Standing.objects.update_or_create(
            season=season,
            team=team,
            group=item.get("group") or "",
            defaults={
                "rank": item.get("rank"),
                "points": item.get("points"),
                "goals_diff": item.get("goals_diff"),
                "form": item.get("form"),
                "status": item.get("status"),
                "description": item.get("description"),
                "all_stats": item.get("all_stats") or {},
                "home_stats": item.get("home_stats") or {},
                "away_stats": item.get("away_stats") or {},
                "api_updated_at": parse_datetime(item["api_updated_at"])
                if item.get("api_updated_at") else None,
            },
        )

        saved_count += 1

    return saved_count


@transaction.atomic
def populate_fixtures(data):
    """Save fixtures and their home and away teams."""
    transformed_data = transform_fixtures(data)
    saved_count = 0

    for item in transformed_data:
        external_id = item.get("external_id")
        league_id = item.get("league_external_id")
        season_year = item.get("season_year")

        if not external_id or not league_id or not season_year:
            continue

        league = League.objects.filter(
            external_id=league_id
        ).first()

        if not league:
            continue

        season = get_season(league, season_year)

        home_team = get_or_create_team(item.get("home_team", {}))
        away_team = get_or_create_team(item.get("away_team", {}))

        if not season or not home_team or not away_team:
            continue

        Fixture.objects.update_or_create(
            external_id=external_id,
            defaults={
                "season": season,
                "home_team": home_team,
                "away_team": away_team,
                "referee": item.get("referee") or "",
                "timezone": item.get("timezone") or "",
                "date": parse_datetime(item["date"])
                if item.get("date") else None,
                "venue_id": item.get("venue_id"),
                "venue_name": item.get("venue_name") or "",
                "venue_city": item.get("venue_city") or "",
                "round": item.get("round") or "",
                "status_long": item.get("status_long") or "",
                "status_short": item.get("status_short") or "",
                "elapsed": item.get("elapsed"),
                "extra_time": item.get("extra_time"),
                "home_goals": item.get("home_goals"),
                "away_goals": item.get("away_goals"),
                "score": item.get("score") or {},
                "periods": item.get("periods") or {},
                "home_winner": item.get("home_winner"),
                "away_winner": item.get("away_winner"),
            },
        )

        saved_count += 1

    return saved_count


@transaction.atomic
def populate_lineups(data, fixture_id):
    """Save lineups and their starting and substitute players."""
    transformed_data = transform_lineups(data)

    fixture = Fixture.objects.get(external_id=fixture_id)
    saved_count = 0

    for item in transformed_data:
        team = get_or_create_team(item.get("team", {}))

        if not team:
            continue

        lineup, _ = Lineup.objects.update_or_create(
            fixture=fixture,
            team=team,
            defaults={
                "formation": item.get("formation") or "",
                "colors": item.get("colors") or {},
                "coach_external_id": item.get("coach_external_id"),
                "coach_name": item.get("coach_name") or "",
                "coach_photo": item.get("coach_photo") or "",
            },
        )

        for player_data in item.get("players", []):
            external_id = player_data.get("external_id")

            if not external_id:
                continue

            LineupPlayer.objects.update_or_create(
                lineup=lineup,
                external_id=external_id,
                defaults={
                    "name": player_data.get("name") or "",
                    "number": player_data.get("number"),
                    "position": player_data.get("position") or "",
                    "grid": player_data.get("grid"),
                    "is_starting": player_data.get("is_starting", False),
                    "sort_order": player_data.get("sort_order", 0),
                },
            )

        saved_count += 1

    return saved_count