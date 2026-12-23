from django.contrib import admin
from .models import SyncState

# Register your models here.
from django.contrib import admin

from .models import (
    League,
    LeagueSeason,
    Team,
    Standing,
    Fixture,
    Lineup,
    LineupPlayer,
)


admin.site.register(League)
admin.site.register(LeagueSeason)
admin.site.register(Team)
admin.site.register(Standing)
admin.site.register(Fixture)
admin.site.register(Lineup)
admin.site.register(LineupPlayer)
admin.site.register(SyncState)