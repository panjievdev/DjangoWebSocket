# from django.db import models
# from django.db.models.signals import post_save, post_delete, pre_save
# from django.dispatch import receiver
# from channels.layers import get_channel_layer
# from asgiref.sync import async_to_sync
# import json
# from datetime import datetime
#
#
# class Match(models.Model):
#     team1 = models.CharField(max_length=100)
#     team2 = models.CharField(max_length=100)
#     score = models.CharField(max_length=20, default="0 - 0")
#     status = models.CharField(max_length=20, choices=[
#         ("upcoming", "Upcoming"),
#         ("live", "Live"),
#         ("ended", "Ended")
#     ])
#     start_time = models.DateTimeField()
#
#     def __str__(self):
#         return f"{self.team1} vs {self.team2}"
#
#
# class Match(models.Model):
#     STATUS_CHOICES = [
#         ('POS', 'Postponed'),
#         ('LIVE', 'Live'),
#         ('FT', 'Full Time'),
#         ('HT', 'Half Time'),
#         ('BREAK', 'Break'),
#     ]
#
#     home_team = models.CharField(max_length=100)
#     away_team = models.CharField(max_length=100)
#     home_score = models.IntegerField(default=0)
#     away_score = models.IntegerField(default=0)
#     status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='POS')
#     minute = models.IntegerField(null=True, blank=True)  # O'yin daqiqasi
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#
#     class Meta:
#         ordering = ['-updated_at']
#
#     def __str__(self):
#         return f"{self.home_team} {self.home_score} - {self.away_score} {self.away_team}"
#
#
# # Global o'zgaruvchi - oldingi holatni saqlash uchun
# _match_previous_state = {}
#
#
# # SIGNAL 1: Ma'lumot saqlanishdan oldin (o'zgarishlarni kuzatish uchun)
# @receiver(pre_save, sender=Match)
# def match_pre_save(sender, instance, **kwargs):
#     """
#     Ma'lumot saqlanishdan oldin eski holatni saqlash
#     """
#     if instance.pk:  # Agar yangilanayotgan bo'lsa
#         try:
#             old_match = Match.objects.get(pk=instance.pk)
#             _match_previous_state[instance.pk] = {
#                 'home_score': old_match.home_score,
#                 'away_score': old_match.away_score,
#                 'status': old_match.status,
#                 'minute': old_match.minute,
#             }
#         except Match.DoesNotExist:
#             pass
#
#
# # SIGNAL 2: Ma'lumot saqlangandan keyin (WebSocket orqali yuborish)
# @receiver(post_save, sender=Match)
# def match_post_save(sender, instance, created, **kwargs):
#     """
#     Match saqlangandan keyin WebSocket orqali xabar yuborish
#     """
#     channel_layer = get_channel_layer()
#
#     # O'zgarishlarni aniqlash
#     changes = {}
#     if not created and instance.pk in _match_previous_state:
#         old_state = _match_previous_state[instance.pk]
#
#         # Gol o'zgarishini tekshirish
#         if old_state['home_score'] != instance.home_score:
#             changes['home_score_changed'] = {
#                 'old': old_state['home_score'],
#                 'new': instance.home_score
#             }
#
#         if old_state['away_score'] != instance.away_score:
#             changes['away_score_changed'] = {
#                 'old': old_state['away_score'],
#                 'new': instance.away_score
#             }
#
#         # Status o'zgarishi
#         if old_state['status'] != instance.status:
#             changes['status_changed'] = {
#                 'old': old_state['status'],
#                 'new': instance.status
#             }
#
#         # Daqiqa o'zgarishi
#         if old_state['minute'] != instance.minute:
#             changes['minute_changed'] = {
#                 'old': old_state['minute'],
#                 'new': instance.minute
#             }
#
#     # Match ma'lumotlarini tayyorlash
#     match_data = {
#         'id': instance.id,
#         'home_team': instance.home_team,
#         'away_team': instance.away_team,
#         'home_score': instance.home_score,
#         'away_score': instance.away_score,
#         'status': instance.status,
#         'minute': instance.minute,
#         'action': 'created' if created else 'updated',
#         'changes': changes,
#         'timestamp': datetime.now().isoformat(),
#     }
#
#     # WebSocket orqali yuborish
#     if channel_layer:
#         async_to_sync(channel_layer.group_send)(
#             'matches_updates',
#             {
#                 'type': 'match_update',
#                 'message': match_data
#             }
#         )
#
#         # Agar gol bo'lsa, alohida gol signali yuborish
#         if changes.get('home_score_changed') or changes.get('away_score_changed'):
#             async_to_sync(channel_layer.group_send)(
#                 'matches_updates',
#                 {
#                     'type': 'goal_scored',
#                     'message': {
#                         'match_id': instance.id,
#                         'home_team': instance.home_team,
#                         'away_team': instance.away_team,
#                         'current_score': f"{instance.home_score} - {instance.away_score}",
#                         'changes': changes,
#                         'timestamp': datetime.now().isoformat(),
#                     }
#                 }
#             )
#
#     # Eski holatni tozalash
#     if instance.pk in _match_previous_state:
#         del _match_previous_state[instance.pk]
#
#
# # SIGNAL 3: Ma'lumot o'chirilganda
# @receiver(post_delete, sender=Match)
# def match_post_delete(sender, instance, **kwargs):
#     """
#     Match o'chirilganda WebSocket orqali xabar yuborish
#     """
#     channel_layer = get_channel_layer()
#
#     if channel_layer:
#         async_to_sync(channel_layer.group_send)(
#             'matches_updates',
#             {
#                 'type': 'match_deleted',
#                 'message': {
#                     'id': instance.id,
#                     'home_team': instance.home_team,
#                     'away_team': instance.away_team,
#                     'action': 'deleted',
#                     'timestamp': datetime.now().isoformat(),
#                 }
#             }
#         )
#
#
# # Qo'shimcha model - Match hodisalari uchun
# class MatchEvent(models.Model):
#     EVENT_TYPES = [
#         ('GOAL', 'Goal'),
#         ('YELLOW_CARD', 'Yellow Card'),
#         ('RED_CARD', 'Red Card'),
#         ('SUBSTITUTION', 'Substitution'),
#         ('PENALTY', 'Penalty'),
#     ]
#
#     match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name='events')
#     event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
#     minute = models.IntegerField()
#     player_name = models.CharField(max_length=100, blank=True)
#     team = models.CharField(max_length=10, choices=[('HOME', 'Home'), ('AWAY', 'Away')])
#     description = models.TextField(blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#
#     class Meta:
#         ordering = ['-minute']
#
#     def __str__(self):
#         return f"{self.match} - {self.event_type} ({self.minute}')"
#
#
# # SIGNAL 4: Match hodisalari uchun
# @receiver(post_save, sender=MatchEvent)
# def match_event_post_save(sender, instance, created, **kwargs):
#     """
#     Match event yaratilganda WebSocket orqali yuborish
#     """
#     if created:
#         channel_layer = get_channel_layer()
#
#         if channel_layer:
#             async_to_sync(channel_layer.group_send)(
#                 'matches_updates',
#                 {
#                     'type': 'match_event',
#                     'message': {
#                         'event_id': instance.id,
#                         'match_id': instance.match.id,
#                         'event_type': instance.event_type,
#                         'minute': instance.minute,
#                         'player_name': instance.player_name,
#                         'team': instance.team,
#                         'description': instance.description,
#                         'match_info': {
#                             'home_team': instance.match.home_team,
#                             'away_team': instance.match.away_team,
#                             'current_score': f"{instance.match.home_score} - {instance.match.away_score}"
#                         },
#                         'timestamp': datetime.now().isoformat(),
#                     }
#                 }
#             )