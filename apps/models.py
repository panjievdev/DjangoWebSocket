from django.db import models
from django.db.models import Model, CharField, ForeignKey, CASCADE


# Create your models here.


class Team(Model):
    name = CharField(max_length=255)

class Match(Model):
    team1 = ForeignKey("apps.Team", CASCADE, related_name="team1_matches")
    team2 = ForeignKey("apps.Team", CASCADE, related_name="team2_matches")


class Goal(Model):
    team = ForeignKey("apps.Team", CASCADE, related_name="goals")
    match = ForeignKey("apps.Match", CASCADE, related_name="goals")
    time = CharField(max_length=255)

