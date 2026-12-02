from django.core.management.base import BaseCommand

from catalog.models import Category, Product


class Command(BaseCommand):
    help = "Populate the demonstration catalog."

    def handle(self, *args, **options):
        products = [('Audio', 'Auriculares Studio', 109), ('Audio', 'Parlante Mini', 89), ('Audio', 'Micrófono USB', 125), ('Escritorio', 'Teclado Compacto', 139), ('Escritorio', 'Ratón Óptico', 55), ('Escritorio', 'Soporte de Laptop', 74), ('Energía', 'Cargador USB-C', 69), ('Energía', 'Batería Portátil', 115)]
        for index, (group, name, price) in enumerate(products, start=1):
            category, _ = Category.objects.get_or_create(
                name=group, defaults={"description": f"Accesorios de {group.lower()}"}
            )
            Product.objects.get_or_create(name=name, defaults={
                "category": category, "price": price, "stock": 1 if index == 1 else 10,
                "description": "Producto de demostración del catálogo.",
                "image": f"http://localhost:5173/products/{index}.svg",
            })
        self.stdout.write(self.style.SUCCESS("Catálogo de demostración disponible."))
