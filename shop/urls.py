from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("catalogue/", views.catalogue, name="catalogue"),
    path("trouver-mon-parfum/", views.quiz, name="quiz"),
    path("panier/", views.cart_view, name="cart"),
    path("panier/ajouter/<int:pk>/", views.cart_add, name="cart_add"),
    path("panier/maj/<int:pk>/", views.cart_update, name="cart_update"),
    path("commander/", views.checkout, name="checkout"),
    path("merci/<str:ref>/", views.done, name="done"),
]
