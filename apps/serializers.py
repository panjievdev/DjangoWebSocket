from rest_framework.serializers import ModelSerializer

from apps.models import Match


class MatchModelSerializer(ModelSerializer):
    class Meta:
        model = Match
        fields = "__all__"

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['team1'] = {
            "name": instance.team1.name,
            "goal": len(instance.goals.filter(team=instance.team1).all()),
        }
        data['team2'] = {
            "name": instance.team2.name,
            "goal": len(instance.goals.filter(team=instance.team2).all()),
        }
        return data








