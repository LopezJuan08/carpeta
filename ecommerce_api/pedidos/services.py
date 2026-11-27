from decimal import Decimal

from django.db import transaction
from rest_framework.exceptions import NotFound, ValidationError

from carrito.models import Carrito, ItemCarrito
from productos.models import Producto
from .models import ItemPedido, Pedido


@transaction.atomic
def finalizar_compra(carrito_id, nombre, email):
    """Convierte el carrito en un pedido. Todo o nada: si algo falla, no se guarda nada."""
    try:
        carrito = Carrito.objects.select_for_update().get(pk=carrito_id)
    except Carrito.DoesNotExist:
        raise NotFound("El carrito no existe.")

    items = list(
        ItemCarrito.objects.filter(carrito=carrito).select_related("producto").order_by("id")
    )
    if not items:
        raise ValidationError({"carrito": "El carrito está vacío."})

    # Se bloquean las cartas para que dos compras simultáneas no se pisen el stock.
    productos = {
        p.id: p
        for p in Producto.objects.select_for_update()
        .filter(id__in=[i.producto_id for i in items])
        .order_by("id")
    }

    pedido = Pedido.objects.create(
        carrito=carrito, nombre=nombre, email=email, total=Decimal("0")
    )
    total = Decimal("0")

    for item in items:
        producto = productos[item.producto_id]
        if item.cantidad > producto.stock:
            raise ValidationError(
                {
                    "stock": f"Stock insuficiente para '{producto.nombre}': "
                    f"pediste {item.cantidad} y hay {producto.stock}."
                }
            )
        producto.stock -= item.cantidad
        producto.save(update_fields=["stock"])

        ItemPedido.objects.create(
            pedido=pedido,
            producto=producto,
            nombre_producto=producto.nombre,
            precio_unitario=producto.precio,
            cantidad=item.cantidad,
        )
        total += producto.precio * item.cantidad

    pedido.total = total
    pedido.save(update_fields=["total"])
    ItemCarrito.objects.filter(carrito=carrito).delete()
    return pedido