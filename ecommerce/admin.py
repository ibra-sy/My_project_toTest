from django.contrib import admin
from django.contrib.auth import get_user_model

from .models import (
    Cart,
    CartItem,
    Categorie,
    Conversation,
    Message,
    Order,
    OrderAddress,
    OrderItem,
    Produit,
    ProduitImage,
    ProfilUtilisateur,
    Tag,
    VendorApplication,
)


User = get_user_model()


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("nom", "slug", "created_at")
    search_fields = ("nom", "slug")


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("nom", "slug", "created_at")
    search_fields = ("nom", "slug")


class ProduitImageInline(admin.TabularInline):
    model = ProduitImage
    extra = 1


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ("titre", "vendeur", "prix", "stock", "etat", "statut", "en_ligne")
    list_filter = ("statut", "etat", "en_ligne", "categorie")
    search_fields = ("titre", "description")
    autocomplete_fields = ("categorie",)
    inlines = [ProduitImageInline]

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "vendeur":
            vendeurs_ids = (
                ProfilUtilisateur.objects.filter(
                    role=ProfilUtilisateur.Roles.VENDEUR,
                    is_vendor_verified=True,
                ).values_list("user_id", flat=True)
            )
            kwargs["queryset"] = User.objects.filter(id__in=vendeurs_ids)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("participant1", "participant2", "created_at", "updated_at")
    search_fields = ("participant1__username", "participant2__username")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("conversation", "expediteur", "created_at", "lu")
    list_filter = ("lu", "created_at")
    search_fields = ("expediteur__username", "contenu")


@admin.register(ProfilUtilisateur)
class ProfilUtilisateurAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "is_vendor_verified", "vendor_since", "created_at")
    list_filter = ("role", "is_vendor_verified")
    search_fields = ("user__username", "user__email")


@admin.register(VendorApplication)
class VendorApplicationAdmin(admin.ModelAdmin):
    list_display = ("user", "email", "status", "created_at", "reviewed_at")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "email")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product_title", "unit_price", "quantity", "vendeur")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("reference", "user", "status", "total_amount", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("reference", "user__username")
    autocomplete_fields = ("user", "shipping_address", "billing_address")
    inlines = [OrderItemInline]


@admin.register(OrderAddress)
class OrderAddressAdmin(admin.ModelAdmin):
    list_display = ("nom", "email", "ville", "commune", "created_at")
    search_fields = ("nom", "email", "ville", "commune")


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "active", "total_items", "created_at")
    list_filter = ("active",)
    search_fields = ("user__username",)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("cart", "produit", "quantity", "unit_price")
    search_fields = ("produit__titre", "cart__user__username")