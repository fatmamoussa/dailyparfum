from django import forms
from .models import GOVERNORATES, Order, Product


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["name", "phone", "governorate", "address"]


class QuizForm(forms.Form):
    category = forms.ChoiceField(label="Pour qui ?", choices=[("Femme", "Femme"), ("Homme", "Homme")])
    family = forms.ChoiceField(label="Quelle ambiance ?", choices=[
        ("Floral", "Douce et romantique"), ("Boisé", "Élégante et posée"),
        ("Oriental", "Intense et marquante"), ("Frais", "Légère et fraîche"),
        ("Gourmand", "Sucrée et réconfortante")])
    max = forms.ChoiceField(label="Budget", choices=[
        ("60", "Jusqu’à 60 DT"), ("90", "Jusqu’à 90 DT"), ("", "Peu importe")], required=False)
