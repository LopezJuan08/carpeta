from django.shortcuts import get_object_or_404
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Carrito, ItemCarrito
from .serializers import (
    ActualizarCantidadSerializer,
    AgregarItemSerializer,
    CarritoSerializer,
)


class CarritoViewSet(
    mixins.CreateModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    queryset = Carrito.objects.prefetch_related("items__producto__categoria")
    serializer_class = CarritoSerializer

    @staticmethod
    def _validar_stock(producto, cantidad):
        if cantidad > producto.stock:
            raise ValidationError(
                {
                    "cantidad": f"Stock insuficiente: solo hay {producto.stock} "
                    f"unidades de '{producto.nombre}'."
                }
            )

    def _responder(self, carrito, codigo=status.HTTP_200_OK):
        # Se vuelve a consultar para devolver el carrito ya actualizado.
        carrito = self.get_queryset().get(pk=carrito.pk)
        data = CarritoSerializer(carrito, context=self.get_serializer_context()).data
        return Response(data, status=codigo)

    @action(detail=True, methods=["post"], serializer_class=AgregarItemSerializer)
    def agregar(self, request, pk=None):
        carrito = self.get_object()
        serializer = AgregarItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        producto = serializer.validated_data["producto"]
        cantidad = serializer.validated_data["cantidad"]

        item = ItemCarrito.objects.filter(carrito=carrito, producto=producto).first()
        nueva_cantidad = (item.cantidad if item else 0) + cantidad
        self._validar_stock(producto, nueva_cantidad)

        if item:
            item.cantidad = nueva_cantidad
            item.save()
        else:
            ItemCarrito.objects.create(
                carrito=carrito, producto=producto, cantidad=nueva_cantidad
            )
        return self._responder(carrito, status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["patch", "delete"],
        url_path=r"items/(?P<item_id>\d+)",
        serializer_class=ActualizarCantidadSerializer,
    )
    def item(self, request, pk=None, item_id=None):
        carrito = self.get_object()
        item_obj = get_object_or_404(ItemCarrito, pk=item_id, carrito=carrito)

        if request.method == "DELETE":
            item_obj.delete()
            return self._responder(carrito)

        serializer = ActualizarCantidadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cantidad = serializer.validated_data["cantidad"]
        self._validar_stock(item_obj.producto, cantidad)
        item_obj.cantidad = cantidad
        item_obj.save()
        return self._responder(carrito)

    @action(detail=True, methods=["post"])
    def vaciar(self, request, pk=None):
        carrito = self.get_object()
        ItemCarrito.objects.filter(carrito=carrito).delete()
        return self._responder(carrito)