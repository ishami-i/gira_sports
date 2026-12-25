from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone

from .models import Fixture, Lineup, SyncState
from .services.api_client import APIFootballError
from .services.sync import sync_all

LEAGUES = {"response": [{"league": {"id": 39, "name": "Premier League", "logo": None},
                         "country": {"name": "England", "code": None, "flag": None},
                         "seasons": [{"year": 2026, "current": True}]}]}
FIXTURES = {"response": [{
    "fixture": {"id": 1, "date": "2030-01-01T15:00:00+00:00", "referee": None,
                "venue": {"name": None, "city": None}, "status": {"short": "NS", "long": "Not Started"}},
    "league": {"id": 39, "season": 2026},
    "teams": {"home": {"id": 10, "name": "Home"}, "away": {"id": 11, "name": "Away"}},
    "goals": {"home": None, "away": None},
}]}
LINEUPS = {"response": [
    {"team": {"id": t, "name": n}, "formation": None, "coach": {"name": None},
     "startXI": [{"player": {"id": t * 100, "name": "P", "number": None, "pos": None}}], "substitutes": []}
    for t, n in ((10, "Home"), (11, "Away"))
]}


class FixtureTests(TestCase):
    url = "/api/v1/fixtures/1/lineups/"

    def setUp(self):
        with patch("fixture.services.sync.get_leagues", return_value=LEAGUES), \
             patch("fixture.services.sync.get_fixtures", return_value=FIXTURES):
            self.result = sync_all()

    def test_sync_stores_and_lists(self):
        self.assertEqual(self.result, (1, []))
        self.assertTrue(SyncState.objects.filter(name="fixtures").exists())
        data = self.client.get("/api/v1/fixtures/").json()
        self.assertEqual(data["results"][0]["league"], "Premier League")
        self.assertIsNotNone(data["last_synced"])

    def test_all_view_includes_old_unfinished_matches(self):
        Fixture.objects.update(date=timezone.now() - timezone.timedelta(days=400), status_short="PST")
        for view, expected in (("all", 1), ("upcoming", 0), ("results", 0)):
            data = self.client.get(f"/api/v1/fixtures/?view={view}").json()
            self.assertEqual(data["count"], expected, view)

    def test_lineups_fetched_once_then_served_from_database(self):
        with patch("fixture.services.lineups.get_lineups", return_value=LINEUPS) as api:
            first = self.client.get(self.url).json()
            second = self.client.get(self.url).json()
        self.assertEqual(api.call_count, 1)
        self.assertEqual(first, second)
        self.assertEqual(Lineup.objects.count(), 2)
        self.assertEqual(first["results"][0]["team"]["name"], "Home")

    def test_empty_answer_is_not_hammered_but_is_retried_later(self):
        with patch("fixture.services.lineups.get_lineups", return_value={"response": []}) as api:
            self.client.get(self.url)
            self.client.get(self.url)
            self.assertEqual(api.call_count, 1)
            Fixture.objects.update(lineups_checked_at=timezone.now() - timezone.timedelta(minutes=11))
            self.client.get(self.url)
        self.assertEqual(api.call_count, 2)

    def test_api_failure_and_unknown_fixture(self):
        with patch("fixture.services.lineups.get_lineups", side_effect=APIFootballError("x")):
            self.assertEqual(self.client.get(self.url).status_code, 503)
        self.assertEqual(self.client.get("/api/v1/fixtures/999/lineups/").status_code, 404)