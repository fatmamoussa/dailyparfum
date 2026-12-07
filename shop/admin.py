from django.contrib import admin
from django.utils.html import format_html
from .models import Order, OrderItem, Product

admin.site.site_header = "Daily Perfume — Administration"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "product_type", "category", "family", "price", "stock", "availability", "is_new")
    list_editable = ("price", "stock", "is_new")   # gestion rapide du stock
    list_filter = ("product_type", "category", "family", "is_new")
    search_fields = ("name", "notes")
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Disponibilité")
    def availability(self, obj):
        if obj.stock == 0:
            color, text = "#b3261e", "Épuisé"
        elif obj.stock <= 3:
            color, text = "#c77a2e", "Stock faible"
        else:
            color, text = "#2e7d4f", "En stock"
        return format_html('<b style="color:{}">● {}</b>', color, text)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "unit_price")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("ref", "name", "phone", "governorate", "total", "badge", "status", "created")
    list_editable = ("status",)
    list_filter = ("status", "governorate")
    search_fields = ("ref", "name", "phone")
    readonly_fields = ("ref", "total", "shipping", "created")
    inlines = [OrderItemInline]

    @admin.display(description="Suivi")
    def badge(self, obj):
        colors = {"new": "#c77a2e", "confirmed": "#3a6ea5", "shipped": "#7a4fa0",
                  "delivered": "#2e7d4f", "cancelled": "#b3261e"}
        return format_html('<span style="background:{};color:#fff;padding:3px 10px;border-radius:12px;font-size:12px">{}</span>',
                           colors[obj.status], obj.get_status_display())
