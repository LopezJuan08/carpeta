from rest_framework.test import APITestCase

from carrito.models import Carrito, ItemCarrito
from productos.models import Categoria, Producto
from .models import Pedido


class PedidoAPITests(APITestCase):
    def setUp(self):
        categoria = Categoria.objects.create(nombre="Pokémon", slug="pokemon")
        self.pikachu = Producto.objects.create(
            nombre="Pikachu", precio=1000, stock=5, categoria=categoria
        )
        self.charizard = Producto.objects.create(
            nombre="Charizard", precio=5000, stock=1, categoria=categoria
        )
        self.carrito = Carrito.objects.create()

    def _comprar(self, carrito):
        return self.client.post(
            "/api/pedidos/",
            {"carrito": str(carrito.id), "nombre": "Juan", "email": "juan@example.com"},
            format="json",
        )

    def test_finalizar_compra_crea_pedido_descuenta_stock_y_vacia_carrito(self):
        ItemCarrito.objects.create(carrito=self.carrito, producto=self.pikachu, cantidad=2)
        respuesta = self._comprar(self.carrito)
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.data["total"], "2000.00")
        self.pikachu.refresh_from_db()
        self.assertEqual(self.pikachu.stock, 3)
        self.assertEqual(self.carrito.items.count(), 0)

    def test_stock_insuficiente_deshace_todo_con_rollback(self):
        ItemCarrito.objects.create(carrito=self.carrito, producto=self.pikachu, cantidad=2)
        ItemCarrito.objects.create(carrito=self.carrito, producto=self.charizard, cantidad=3)
        respuesta = self._comprar(self.carrito)
        self.assertEqual(respuesta.status_code, 400)
        self.pikachu.refresh_from_db()
        self.assertEqual(self.pikachu.stock, 5)  # el descuento de Pikachu se revirtió
        self.assertEqual(Pedido.objects.count(), 0)
        self.assertEqual(self.carrito.items.count(), 2)

    def test_historial_solo_muestra_pedidos_del_propio_carrito(self):
        ItemCarrito.objects.create(carrito=self.carrito, producto=self.pikachu, cantidad=1)
        self._comprar(self.carrito)
        otro = Carrito.objects.create()
        propio = self.client.get("/api/pedidos/", {"carrito": str(self.carrito.id)})
        ajeno = self.client.get("/api/pedidos/", {"carrito": str(otro.id)})
        self.assertEqual(propio.data["count"], 1)
        self.assertEqual(ajeno.data["count"], 0)

    def test_historial_exige_el_parametro_carrito(self):
        respuesta = self.client.get("/api/pedidos/")
        self.assertEqual(respuesta.status_code, 400)