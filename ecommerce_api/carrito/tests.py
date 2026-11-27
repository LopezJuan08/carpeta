from rest_framework.test import APITestCase

from productos.models import Categoria, Producto


class CarritoAPITests(APITestCase):
    def setUp(self):
        categoria = Categoria.objects.create(nombre="Pokémon", slug="pokemon")
        self.pikachu = Producto.objects.create(
            nombre="Pikachu", precio=1000, stock=3, categoria=categoria
        )
        self.carrito_id = self.client.post("/api/carritos/").data["id"]

    def _agregar(self, cantidad):
        return self.client.post(
            f"/api/carritos/{self.carrito_id}/agregar/",
            {"producto": self.pikachu.id, "cantidad": cantidad},
            format="json",
        )

    def test_agregar_producto_calcula_subtotal_y_total(self):
        respuesta = self._agregar(2)
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.data["items"][0]["subtotal"], "2000.00")
        self.assertEqual(respuesta.data["total"], "2000.00")

    def test_no_permite_superar_el_stock(self):
        respuesta = self._agregar(4)
        self.assertEqual(respuesta.status_code, 400)