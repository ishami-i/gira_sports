
import os
import requests

from dotenv import load_dotenv


load_dotenv()

BASE_URL = "https://v3.football.api-sports.io"

API_KEY = os.getenv("API_FOOTBALL_KEY")

if not API_KEY:
    raise ValueError("API_FOOTBALL_KEY is missing from environment variables.")

HEADERS = {
    "x-apisports-key": API_KEY
}


class APIFootballError(Exception):
    """Raised when API-Football returns an error."""
    pass


def make_request(endpoint, params=None):
    """
    Handles HTTP requests to API-Football.

    Args:
        endpoint: API endpoint.
        params: Optional query parameters.

    Returns:
        Parsed JSON response.
    """

    url = f"{BASE_URL}/{endpoint.lstrip('/')}"

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        # Check API-Football errors
        errors = data.get("errors")

        if errors:
            raise APIFootballError(
                f"API-Football error: {errors}"
            )

        return data

    except requests.exceptions.Timeout:
        raise APIFootballError("API request timed out.")

    except requests.exceptions.ConnectionError:
        raise APIFootballError("Could not connect to API-Football.")

    except requests.exceptions.HTTPError as error:
        raise APIFootballError(f"HTTP error: {error}")

    except ValueError:
        raise APIFootballError("Invalid JSON response from API-Football.")


# --------------------------------------------------
# LEAGUES
# --------------------------------------------------

def get_leagues(league_id=None, season=None):
    params = {}

    if league_id:
        params["id"] = league_id

    if season:
        params["season"] = season

    return make_request("leagues", params)


# --------------------------------------------------
# FIXTURES
# --------------------------------------------------

def get_fixtures(
    fixture_id=None,
    league_id=None,
    season=None,
    date=None,
    live=None
):
    params = {}

    if fixture_id:
        params["id"] = fixture_id

    if league_id:
        params["league"] = league_id

    if season:
        params["season"] = season

    if date:
        params["date"] = date

    if live:
        params["live"] = live

    return make_request("fixtures", params)


# --------------------------------------------------
# STANDINGS
# --------------------------------------------------

def get_standings(league_id, season):
    params = {
        "league": league_id,
        "season": season
    }

    return make_request("standings", params)


# --------------------------------------------------
# LINEUPS
# --------------------------------------------------

def get_lineups(fixture_id):
    params = {
        "fixture": fixture_id
    }

    return make_request("fixtures/lineups", params)