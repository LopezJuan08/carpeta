from rest_framework import mixins, viewsets

from .models import Mensaje
from .serializers import MensajeSerializer


class MensajeViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    queryset = Mensaje.objects.all()
    serializer_class = MensajeSerializer