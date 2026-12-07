from django.core.management.base import BaseCommand
from shop.models import Product

DATA = [
    ("Ambre Nuit", "Femme", "Oriental", "Ambre, vanille, poivre rose", 189, 6, True),
    ("Oud Doré", "Homme", "Oriental", "Oud, safran, cuir", 240, 3, True),
    ("Fleur de Sel", "Femme", "Floral", "Jasmin, musc blanc, sel marin", 165, 8, False),
    ("Cèdre Blanc", "Homme", "Boisé", "Cèdre, vétiver, bergamote", 142, 10, False),
    ("Agrume Vif", "Homme", "Frais", "Citron, néroli, thé vert", 119, 12, True),
    ("Praline Rose", "Femme", "Gourmand", "Praline, rose, tonka", 155, 0, False),
    ("Santal Velours", "Homme", "Boisé", "Santal, iris, cacao", 210, 4, False),
    ("Pivoine Claire", "Femme", "Floral", "Pivoine, litchi, musc", 132, 9, True),
]


EXTRA = [
    ("Brise de Maison", "ambiance", "Frais", "Linge propre, coton, musc blanc", 45, 15, True),
    ("Bois d’Ambiance", "ambiance", "Boisé", "Cèdre, ambre, vanille", 59, 8, False),
    ("Diffuseur Voiture Ambre", "voiture", "Oriental", "Ambre, bois de santal", 18, 25, True),
    ("Diffuseur Voiture Fraîcheur", "voiture", "Frais", "Menthe, citron, thé blanc", 18, 20, False),
    ("Musk Blanc", "musc", "Floral", "Musc, coton, fleur d’oranger", 35, 14, True),
    ("Musk Doré", "musc", "Oriental", "Musc, ambre, vanille", 38, 2, False),
    ("Brume Rose", "brume", "Floral", "Rose, pivoine, musc", 42, 10, True),
    ("Brume Vanille", "brume", "Gourmand", "Vanille, caramel doux", 42, 0, False),
]


class Command(BaseCommand):
    help = "Ajoute des parfums d’exemple (à remplacer depuis l’admin)."

    def handle(self, *a, **kw):
        for n, c, f, notes, p, s, new in DATA:
            Product.objects.get_or_create(name=n, defaults=dict(
                category=c, family=f, notes=notes, price=p, stock=s, is_new=new))
        for n, t, f, notes, p, s, new in EXTRA:
            Product.objects.get_or_create(name=n, defaults=dict(
                product_type=t, category="Mixte", family=f, notes=notes, price=p, stock=s, is_new=new))
        self.stdout.write(self.style.SUCCESS("Parfums d’exemple ajoutés."))
