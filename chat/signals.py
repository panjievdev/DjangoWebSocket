from django.dispatch import receiver
from django.db.models.signals import post_save
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from chat.models import Category
from chat.serializers import CategoryModelSerializer


@receiver(post_save, sender=Category)
def category_created(sender, instance, **kwargs):
    channel_layer = get_channel_layer()
    categories = Category.objects.all()
    categories_data = CategoryModelSerializer(instance=categories,many=True).data
    async_to_sync(channel_layer.group_send)(
        "board_category_list",
        {
            "type": "send_category_list",
            "categories": categories_data
        }
    )