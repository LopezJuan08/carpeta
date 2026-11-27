from django.contrib import admin
from .models import ItemPedido, Pedido


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ("subtotal",)


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "email", "estado", "total", "creado")
    list_filter = ("estado",)
    search_fields = ("nombre", "email")
    inlines = [ItemPedidoInline]