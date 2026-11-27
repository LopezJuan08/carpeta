import json
from decimal import Decimal
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.core.management.color import no_style
from django.db import connection

from productos.models import Categoria, Producto

# La marca de cada carta es la editorial de su juego.
MARCAS = {
    "yugioh": "Konami",
    "magic": "Wizards of the Coast",
    "onepiece": "Bandai",
    "pokemon": "The Pokémon Company",
}

# Nombre visible de cada categoría (el slug es el "juego" del frontend).
NOMBRES = {
    "yugioh": "Yu-Gi-Oh!",
    "magic": "Magic: The Gathering",
    "onepiece": "One Piece",
    "pokemon": "Pokémon",
}


class Command(BaseCommand):
    help = "Carga las cartas del frontend (cartas.json) en la base de datos"

    def add_arguments(self, parser):
        parser.add_argument("archivo", nargs="?", default="productos/data/cartas.json")

    def handle(self, *args, **options):
        ruta = Path(options["archivo"])
        if not ruta.exists():
            raise CommandError(f"No se encontró el archivo: {ruta}")

        cartas = json.loads(ruta.read_text(encoding="utf-8"))
        creadas = 0
        actualizadas = 0

        for carta in cartas:
            slug = carta["juego"]
            categoria, _ = Categoria.objects.get_or_create(
                slug=slug,
                defaults={"nombre": NOMBRES.get(slug, slug.title())},
            )

            _, creada = Producto.objects.update_or_create(
                id=carta["id"],
                defaults={
                    "nombre": carta["nombre"],
                    "descripcion": carta.get("descripcion", ""),
                    "imagen": carta["imagen"],
                    "marca": MARCAS.get(slug, ""),
                    "precio": Decimal(str(carta["precio"])),
                    "stock": carta["stock"],
                    "categoria": categoria,
                },
            )
            if creada:
                creadas += 1
            else:
                actualizadas += 1

        # Como cargamos ids explícitos, hay que reacomodar el contador de ids
        # (en SQLite no hace nada; en PostgreSQL evita choques al crear productos nuevos).
        with connection.cursor() as cursor:
            for sql in connection.ops.sequence_reset_sql(no_style(), [Producto]):
                cursor.execute(sql)

        self.stdout.write(
            self.style.SUCCESS(
                f"Listo: {creadas} cartas creadas, {actualizadas} actualizadas."
            )
        )
