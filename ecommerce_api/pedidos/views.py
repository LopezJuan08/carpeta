import uuid

from rest_framework import mixins, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Pedido
from .serializers import FinalizarCompraSerializer, PedidoSerializer
from .services import finalizar_compra


class PedidoViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    queryset = Pedido.objects.prefetch_related("items")

    def get_serializer_class(self):
        if self.action == "create":
            return FinalizarCompraSerializer
        return PedidoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list":
            # El historial solo se puede pedir con el id del carrito de quien compró.
            carrito = self.request.query_params.get("carrito")
            if not carrito:
                raise ValidationError({"carrito": "Este parámetro es obligatorio."})
            try:
                carrito = uuid.UUID(carrito)
            except ValueError:
                raise ValidationError({"carrito": "No es un identificador válido."})
            return queryset.filter(carrito_id=carrito)
        return queryset

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        pedido = finalizar_compra(datos["carrito"], datos["nombre"], datos["email"])
        return Response(PedidoSerializer(pedido).data, status=status.HTTP_201_CREATED)