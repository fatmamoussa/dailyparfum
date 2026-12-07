from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from urllib.parse import urlencode

from .forms import CheckoutForm, QuizForm
from .models import Order, OrderItem, Product


# ---------- panier (stocké en session : {id_produit: quantité}) ----------
def cart_lines(request):
    cart = request.session.get("cart", {})
    products = Product.objects.in_bulk([int(i) for i in cart])
    lines = [{"product": products[int(i)], "qty": q, "subtotal": products[int(i)].price * q}
             for i, q in cart.items() if int(i) in products]
    subtotal = sum((l["subtotal"] for l in lines), Decimal(0))
    
    # 👇 Livraison FIXE à 7 DT (sauf si le panier est totalement vide)
    shipping = Decimal("7.00") if lines else Decimal("0.00")
    
    return lines, subtotal, shipping


TYPE_GROUPS = {"ambiance": ["ambiance", "voiture"]}
TYPE_OPTIONS = [("parfum", "Parfums"), ("ambiance", "Parfums d’ambiance"),
                 ("musc", "Musk"), ("brume", "Brumes")]


def catalogue_header(g):
    """Titre de la page et boutons de sous-catégories selon le filtre choisi."""
    t, cat = g.get("type", ""), g.get("cat", "")

    def chip(label, **params):
        return {"label": label, "qs": urlencode(params), "on": all(g.get(k) == v for k, v in params.items())
                and (len(params) > 1 or not g.get("cat"))}

    chips = []
    if t == "parfum":
        chips = [chip("Tous les parfums", type="parfum"), chip("Parfums femme", type="parfum", cat="Femme"),
                 chip("Parfums homme", type="parfum", cat="Homme")]
    elif t in ("ambiance", "voiture"):
        chips = [chip("Tous les parfums d’ambiance", type="ambiance"),
                 chip("Diffuseur de parfum pour voiture", type="voiture")]
    if t == "parfum":
        title = {"Femme": "Parfums femme", "Homme": "Parfums homme"}.get(cat, "Parfums")
    else:
        title = {"ambiance": "Parfums d’ambiance", "voiture": "Diffuseur de parfum pour voiture",
                 "musc": "Musk", "brume": "Brumes"}.get(t, "Nouveautés" if cat == "new" else "Notre collection")
    return {"title": title, "chips": chips}


def home(request):
    return render(request, "shop/home.html", {"new": Product.objects.filter(is_new=True)[:4]})


def catalogue(request):
    qs = Product.objects.all()
    g = request.GET
    if g.get("type"):
        # « Parfum d'ambiance » inclut ses sous-catégories (ici : les diffuseurs de voiture)
        qs = qs.filter(product_type__in=TYPE_GROUPS.get(g["type"], [g["type"]]))
    if g.get("cat") == "new":
        qs = qs.filter(is_new=True)
    elif g.get("cat"):
        qs = qs.filter(category=g["cat"])
    if g.get("fam"):
        qs = qs.filter(family=g["fam"])
    if g.get("max", "").isdigit():
        qs = qs.filter(price__lte=g["max"])
    if g.get("q"):
        qs = qs.filter(Q(name__icontains=g["q"]) | Q(notes__icontains=g["q"]))
    qs = qs.order_by({"asc": "price", "desc": "-price"}.get(g.get("sort"), "-created"))
    return render(request, "shop/catalogue.html", {
        "products": qs, "g": g, "categories": [("Femme", "Femme"), ("Homme", "Homme")],
        "families": Product.FAMILIES, "types": TYPE_OPTIONS, **catalogue_header(g)})


def quiz(request):
    form = QuizForm(request.GET or None)
    if form.is_valid():
        d = form.cleaned_data
        params = {"type": "parfum", "cat": d["category"], "fam": d["family"], "max": d["max"]}
        return redirect("/catalogue/?" + urlencode({k: v for k, v in params.items() if v}))
    return render(request, "shop/quiz.html", {"form": QuizForm()})


def cart_view(request):
    lines, subtotal, shipping = cart_lines(request)
    return render(request, "shop/cart.html", {"lines": lines, "subtotal": subtotal,
                                              "shipping": shipping, "total": subtotal + shipping})


@require_POST
def cart_add(request, pk):
    p = get_object_or_404(Product, pk=pk)
    cart = request.session.get("cart", {})
    qty = cart.get(str(pk), 0)
    if qty + 1 > p.stock:
        messages.error(request, f"Stock insuffisant pour « {p.name} ».")
    else:
        cart[str(pk)] = qty + 1
        request.session["cart"] = cart
        messages.success(request, f"« {p.name} » ajouté au panier.")
    return redirect(request.POST.get("next") or "cart")


@require_POST
def cart_update(request, pk):
    p = get_object_or_404(Product, pk=pk)
    cart = request.session.get("cart", {})
    qty = cart.get(str(pk), 0)
    action = request.POST.get("action")
    if action == "plus" and qty < p.stock:
        qty += 1
    elif action == "minus":
        qty -= 1
    elif action == "remove":
        qty = 0
    if qty > 0:
        cart[str(pk)] = qty
    else:
        cart.pop(str(pk), None)
    request.session["cart"] = cart
    return redirect("cart")


def checkout(request):
    lines, subtotal, shipping = cart_lines(request)
    if not lines:
        return redirect("cart")
    form = CheckoutForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            locked = Product.objects.select_for_update().in_bulk([l["product"].pk for l in lines])
            for l in lines:  # re-vérifier le stock au moment de commander
                if locked[l["product"].pk].stock < l["qty"]:
                    messages.error(request, f"« {l['product'].name} » n’est plus disponible en quantité suffisante.")
                    return redirect("cart")
            order = form.save(commit=False)
            order.shipping, order.total = shipping, subtotal + shipping
            order.save()
            for l in lines:
                p = locked[l["product"].pk]
                OrderItem.objects.create(order=order, product=p, quantity=l["qty"], unit_price=p.price)
                p.stock -= l["qty"]
                p.save(update_fields=["stock"])
        request.session["cart"] = {}
        return redirect("done", ref=order.ref)
    return render(request, "shop/checkout.html", {"form": form, "lines": lines, "subtotal": subtotal,
                                                  "shipping": shipping, "total": subtotal + shipping})


def done(request, ref):
    return render(request, "shop/done.html", {"order": get_object_or_404(Order, ref=ref)})
