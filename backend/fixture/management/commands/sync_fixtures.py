import time
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import close_old_connections
from django.utils import timezone

from fixture.models import SyncState
from fixture.services.sync import sync_all


class Command(BaseCommand):
    help = "Fetch fixtures and scores. --loop repeats every FIXTURE_SYNC_HOURS."

    def add_arguments(self, parser):
        parser.add_argument("--loop", action="store_true")

    def handle(self, *args, loop=False, **options):
        if not loop:
            saved, errors = sync_all()
            self.stdout.write(f"Saved {saved} fixtures.")
            if errors:
                raise CommandError("; ".join(errors))
            return

        every = timedelta(hours=settings.FIXTURE_SYNC_HOURS)
        while True:
            close_old_connections()
            state = SyncState.objects.filter(name="fixtures").first()
            # Restarting the server shouldn't spend quota if the data is still fresh.
            wait = state.last_success + every - timezone.now() if state else timedelta()
            if wait <= timedelta():
                wait = every
                try:
                    saved, errors = sync_all()
                    self.stdout.write(f"[sync] saved {saved} fixtures" + (f"; {errors}" if errors else ""))
                except Exception as error:  # keep the scheduler alive
                    self.stderr.write(f"[sync] failed: {error!r}")
            time.sleep(wait.total_seconds())