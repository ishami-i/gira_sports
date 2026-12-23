
from datetime import datetime


def get_response(data):
    """Safely extract the response list from an API-Football result."""
    if not isinstance(data, dict):
        return []

    return data.get("response", [])


def transform_leagues(data):
    """Transform leagues and their available seasons."""
    results = []

    for item in get_response(data):
        league = item.get("league", {})
        country = item.get("country", {})

        seasons = []

        for season in item.get("seasons", []):
            seasons.append({
                "year": season.get("year"),
                "start_date": season.get("start"),
                "end_date": season.get("end"),
                "current": season.get("current", False),
                "coverage": season.get("coverage") or {},
            })

        results.append({
            "external_id": league.get("id"),
            "name": league.get("name"),
            "country": country.get("name"),
            "country_code": country.get("code"),
            "logo": league.get("logo"),
            "flag": country.get("flag"),
            "seasons": seasons,
        })

    return results


def transform_standings(data):
    """Transform league standings, including multiple groups."""
    results = []

    for item in get_response(data):
        league_data = item.get("league", {})
        season_year = league_data.get("season")

        for group in league_data.get("standings", []):
            for standing in group:
                team = standing.get("team", {})

                results.append({
                    "season_year": season_year,
                    "team": {
                        "external_id": team.get("id"),
                        "name": team.get("name"),
                        "logo": team.get("logo"),
                    },
                    "rank": standing.get("rank"),
                    "points": standing.get("points"),
                    "goals_diff": standing.get("goalsDiff"),
                    "group": standing.get("group") or "",
                    "form": standing.get("form"),
                    "status": standing.get("status"),
                    "description": standing.get("description"),
                    "all_stats": standing.get("all") or {},
                    "home_stats": standing.get("home") or {},
                    "away_stats": standing.get("away") or {},
                    "api_updated_at": standing.get("update"),
                })

    return results


def transform_fixtures(data):
    """Transform fixture details and match results."""
    results = []

    for item in get_response(data):
        fixture = item.get("fixture", {})
        league = item.get("league", {})
        teams = item.get("teams", {})
        goals = item.get("goals", {})
        score = item.get("score", {})
        status = fixture.get("status", {})
        venue = fixture.get("venue") or {}

        home_team = teams.get("home") or {}
        away_team = teams.get("away") or {}

        results.append({
            "external_id": fixture.get("id"),
            "season_year": league.get("season"),
            "league_external_id": league.get("id"),

            "referee": fixture.get("referee"),
            "timezone": fixture.get("timezone"),
            "date": fixture.get("date"),

            "venue_id": venue.get("id"),
            "venue_name": venue.get("name"),
            "venue_city": venue.get("city"),

            "round": league.get("round"),

            "status_long": status.get("long"),
            "status_short": status.get("short"),
            "elapsed": status.get("elapsed"),
            "extra_time": status.get("extra"),

            "home_team": {
                "external_id": home_team.get("id"),
                "name": home_team.get("name"),
                "logo": home_team.get("logo"),
            },
            "away_team": {
                "external_id": away_team.get("id"),
                "name": away_team.get("name"),
                "logo": away_team.get("logo"),
            },

            "home_goals": goals.get("home"),
            "away_goals": goals.get("away"),

            "score": score or {},
            "periods": fixture.get("periods") or {},

            "home_winner": home_team.get("winner"),
            "away_winner": away_team.get("winner"),
        })

    return results


def transform_lineups(data):
    """Transform fixture lineups, coaches, starters and substitutes."""
    results = []

    for item in get_response(data):
        team = item.get("team", {})
        coach = item.get("coach") or {}

        players = []

        for index, player_item in enumerate(item.get("startXI", [])):
            player = player_item.get("player", {})

            players.append({
                "external_id": player.get("id"),
                "name": player.get("name"),
                "number": player.get("number"),
                "position": player.get("pos"),
                "grid": player.get("grid"),
                "is_starting": True,
                "sort_order": index,
            })

        for index, player_item in enumerate(item.get("substitutes", [])):
            player = player_item.get("player", {})

            players.append({
                "external_id": player.get("id"),
                "name": player.get("name"),
                "number": player.get("number"),
                "position": player.get("pos"),
                "grid": player.get("grid"),
                "is_starting": False,
                "sort_order": index,
            })

        results.append({
            "team": {
                "external_id": team.get("id"),
                "name": team.get("name"),
                "logo": team.get("logo"),
            },
            "formation": item.get("formation"),
            "colors": item.get("colors") or {},
            "coach_external_id": coach.get("id"),
            "coach_name": coach.get("name"),
            "coach_photo": coach.get("photo"),
            "players": players,
        })

    return results