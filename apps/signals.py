from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.models import Goal, Match
from apps.serializers import MatchModelSerializer


@receiver(post_save, sender=Goal)
def matches_signal(sender, instance, **kwargs):
    channel_layer = get_channel_layer()
    matches = Match.objects.all()
    matches_data = MatchModelSerializer(instance=matches, many=True).data
    async_to_sync(channel_layer.group_send)(
        'board_matches_live',
        {
            'type': "send_matches",
            "matches": matches_data
        }
    )
