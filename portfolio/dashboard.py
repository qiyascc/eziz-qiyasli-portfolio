from .models import Message


def new_messages(request):
    return Message.objects.filter(read=False).count() or None
