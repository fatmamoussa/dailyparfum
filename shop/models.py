from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils.crypto import get_random_string
from django.utils.text import slugify

GOVERNORATES = [(g, g) for g in [
    "Ariana", "Béja", "Ben Arous", "Bizerte", "Gabès", "Gafsa", "Jendouba", "Kairouan",
    "Kasserine", "Kébili", "Le Kef", "Mahdia", "La Manouba", "Médenine", "Monastir",
    "Nabeul", "Sfax", "Sidi Bouzid", "Siliana", "Sousse", "Tataouine", "Tozeur",
    "Tunis", "Zaghouan"]]


class Product(models.Model):
    # Parfum d'ambiance contient la sous-catégorie « Diffuseur de parfum pour voiture ».
    TYPES = [("parfum", "Parfum"), ("ambiance", "Parfum d’ambiance"),
             ("voiture", "Diffuseur de parfum pour voiture"), ("musc", "Musk pour le corps"), ("brume", "Brume")]
    CATEGORIES = [("Femme", "Femme"), ("Homme", "Homme"), ("Mixte", "Mixte")]
    FAMILIES = [(f, f) for f in ["Floral", "Boisé", "Oriental", "Frais", "Gourmand"]]

    name = models.CharField("nom", max_length=120)
    slug = models.SlugField(unique=True, blank=True)
    product_type = models.CharField("type de produit", max_length=10, choices=TYPES, default="parfum")
    category = models.CharField("Femme / Homme", max_length=10, choices=CATEGORIES, default="Mixte",
                                help_text="Parfum : choisir Femme ou Homme. Autres produits : laisser Mixte.")
    family = models.CharField("famille olfactive", max_length=10, choices=FAMILIES)
    notes = models.CharField("notes", max_length=200, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField("prix (DT)", max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    stock = models.PositiveIntegerField(default=0)
    is_new = models.BooleanField("nouveauté", default=False)
    image = models.ImageField(upload_to="products/", blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "parfum"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def clean(self):
        if self.product_type == "parfum" and self.category not in ("Femme", "Homme"):
            raise ValidationError({"category": "Un parfum est soit pour Femme, soit pour Homme."})

    @property
    def subtitle(self):
        parts = [self.get_product_type_display()]
        if self.product_type in ("parfum", "musc", "brume"):
            parts.append(self.category)
        parts.append(self.family)
        return " · ".join(parts)

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUSES = [("new", "Nouvelle"), ("confirmed", "Confirmée"), ("shipped", "Expédiée"),
                ("delivered", "Livrée et payée"), ("cancelled", "Annulée")]
    ref = models.CharField(max_length=12, unique=True, editable=False)
    name = models.CharField("nom complet", max_length=120)
    phone = models.CharField("téléphone", max_length=15,
                             validators=[RegexValidator(r"^\+?\d{8,12}$", "Numéro de téléphone invalide.")])
    governorate = models.CharField("gouvernorat", max_length=30, choices=GOVERNORATES)
    address = models.CharField("adresse de livraison", max_length=250)
    shipping = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUSES, default="new")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "commande"

    def save(self, *args, **kwargs):
        if not self.ref:
            self.ref = "DP-" + get_random_string(6, "0123456789")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ref} — {self.name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)

    @property
    def subtotal(self):
        return self.quantity * self.unit_price
