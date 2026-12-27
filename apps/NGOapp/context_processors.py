from django.apps import apps
from django.contrib.sessions.models import Session
from django.db.models import Max
from django.utils import timezone


def footer_stats(request):
    latest_updated = None

    for model in apps.get_models():
        if model._meta.app_label != 'admin_panel':
            continue

        fields = [field.name for field in model._meta.get_fields() if hasattr(field, 'attname')]
        if 'updated_at' not in fields:
            continue

        value = model.objects.aggregate(Max('updated_at'))['updated_at__max']
        if value and (latest_updated is None or value > latest_updated):
            latest_updated = value

    visitor_count = Session.objects.count()

    return {
        'footer_last_updated': latest_updated or timezone.now(),
        'visitor_count': visitor_count,
    }
