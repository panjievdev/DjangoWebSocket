from django.contrib import admin

from apps.models import Team, Match, Goal


# Register your models here.

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    pass

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    pass

@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    pass

