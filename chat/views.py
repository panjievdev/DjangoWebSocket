from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Match, MatchEvent
import json


def matches_view(request):
    """Asosiy sahifa"""
    return render(request, 'matches.html')


@csrf_exempt
@require_http_methods(['POST'])
def update_match(request, match_id):
    """Match yangilash API"""
    try:
        match = get_object_or_404(Match, id=match_id)
        data = json.loads(request.body)

        # Ma'lumotlarni yangilash
        if 'home_score' in data:
            match.home_score = int(data['home_score'])
        if 'away_score' in data:
            match.away_score = int(data['away_score'])
        if 'status' in data:
            match.status = data['status']
        if 'minute' in data:
            match.minute = data.get('minute')

        match.save()  # Bu signal ishga tushiradi

        return JsonResponse({
            'success': True,
            'message': 'Match updated successfully',
            'match': {
                'id': match.id,
                'home_team': match.home_team,
                'away_team': match.away_team,
                'home_score': match.home_score,
                'away_score': match.away_score,
                'status': match.status,
                'minute': match.minute,
            }
        })

    except Match.DoesNotExist:
        return JsonResponse({'error': 'Match not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(['POST'])
def add_match_event(request, match_id):
    """Match hodisasi qo'shish API"""
    try:
        match = get_object_or_404(Match, id=match_id)
        data = json.loads(request.body)

        event = MatchEvent.objects.create(
            match=match,
            event_type=data['event_type'],
            minute=int(data['minute']),
            player_name=data.get('player_name', ''),
            team=data['team'],
            description=data.get('description', '')
        )  # Bu ham signal ishga tushiradi

        return JsonResponse({
            'success': True,
            'message': 'Event added successfully',
            'event': {
                'id': event.id,
                'event_type': event.event_type,
                'minute': event.minute,
                'player_name': event.player_name,
                'team': event.team,
                'description': event.description,
            }
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(['POST'])
def create_match(request):
    """Yangi match yaratish API"""
    try:
        data = json.loads(request.body)

        match = Match.objects.create(
            home_team=data['home_team'],
            away_team=data['away_team'],
            home_score=data.get('home_score', 0),
            away_score=data.get('away_score', 0),
            status=data.get('status', 'POS'),
            minute=data.get('minute')
        )  # Bu signal ishga tushiradi

        return JsonResponse({
            'success': True,
            'message': 'Match created successfully',
            'match': {
                'id': match.id,
                'home_team': match.home_team,
                'away_team': match.away_team,
                'home_score': match.home_score,
                'away_score': match.away_score,
                'status': match.status,
                'minute': match.minute,
            }
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(['DELETE'])
def delete_match(request, match_id):
    """Match o'chirish API"""
    try:
        match = get_object_or_404(Match, id=match_id)
        match.delete()  # Bu signal ishga tushiradi

        return JsonResponse({
            'success': True,
            'message': 'Match deleted successfully'
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)






