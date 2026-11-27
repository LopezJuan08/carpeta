from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Categoria, Producto


class ProductoAPITests(APITestCase):
    def setUp(self):
        self.pokemon = Categoria.objects.create(nombre="Pokémon", slug="pokemon")
        self.magic = Categoria.objects.create(nombre="Magic", slug="magic")
        Producto.objects.create(nombre="Pikachu", precio=1000, stock=5, categoria=self.pokemon)
        Producto.objects.create(nombre="Charizard", precio=5000, stock=2, categoria=self.pokemon)
        Producto.objects.create(nombre="Black Lotus", precio=9000, stock=1, categoria=self.magic)
        self.datos_nuevo = {
            "nombre": "Mew", 
            "precio": "2500", 
            "stock": 3, 
            "categoria": self.pokemon.id, 
            "imagen": "https://example.com/mew.jpg",
        }

    def test_listar_productos(self):
        respuesta = self.client.get("/api/productos/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.data["count"], 3)

    def test_filtrar_por_categoria_y_precio_minimo(self):
        respuesta = self.client.get("/api/productos/", {"categoria": "pokemon", "precio_min": 2000})
        self.assertEqual(respuesta.data["count"], 1)
        self.assertEqual(respuesta.data["results"][0]["nombre"], "Charizard")

    def test_ordenar_por_precio_descendente(self):
        respuesta = self.client.get("/api/productos/", {"ordering": "-precio"})
        self.assertEqual(respuesta.data["results"][0]["nombre"], "Black Lotus")

    def test_visitante_no_puede_crear_productos(self):
        respuesta = self.client.post("/api/productos/", self.datos_nuevo, format="json")
        self.assertEqual(respuesta.status_code, 403)

    def test_admin_puede_crear_productos(self):
        admin = get_user_model().objects.create_user("admin", password="x", is_staff=True)
        self.client.force_authenticate(admin)
        respuesta = self.client.post("/api/productos/", self.datos_nuevo, format="json")
        self.assertEqual(respuesta.status_code, 201)