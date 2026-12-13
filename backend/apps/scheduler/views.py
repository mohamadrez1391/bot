"""
Scheduler app views.
"""
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone

from .models import ScheduleConfig, Schedule, ScheduleOverride
from .serializers import ScheduleConfigSerializer, ScheduleSerializer, ScheduleOverrideSerializer


class ScheduleConfigView(generics.RetrieveUpdateAPIView):
    """Get/update scheduling configuration."""
    queryset = ScheduleConfig.objects.all()
    serializer_class = ScheduleConfigSerializer

    def get_object(self):
        obj, _ = ScheduleConfig.objects.get_or_create(id=1)
        return obj


class ScheduleListView(generics.ListAPIView):
    """List all schedules."""
    serializer_class = ScheduleSerializer

    def get_queryset(self):
        qs = Schedule.objects.select_related('post').all()
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs


class ScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Schedule CRUD."""
    queryset = Schedule.objects.select_related('post').all()
    serializer_class = ScheduleSerializer


class PauseScheduleView(APIView):
    """Pause the scheduler."""

    def post(self, request):
        reason = request.data.get('reason', 'Manual pause')
        override, _ = ScheduleOverride.objects.get_or_create(id=1)
        override.is_paused = True
        override.reason = reason
        override.paused_at = timezone.now()
        override.save()
        return Response({'status': 'paused', 'reason': reason})


class ResumeScheduleView(APIView):
    """Resume the scheduler."""

    def post(self, request):
        override, _ = ScheduleOverride.objects.get_or_create(id=1)
        override.is_paused = False
        override.resume_at = timezone.now()
        override.save()
        return Response({'status': 'resumed'})


class ScheduleStatusView(APIView):
    """Get current schedule status."""

    def get(self, request):
        from .tasks import get_schedule_status
        import asyncio
        status_data = asyncio.run(get_schedule_status())
        return Response(status_data)
