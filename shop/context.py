from django.conf import settings


def shop_globals(request):
    cart = request.session.get("cart", {})
    return {"cart_count": sum(cart.values()), "WHATSAPP_NUMBER": settings.WHATSAPP_NUMBER}
