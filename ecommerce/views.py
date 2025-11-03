from django.conf import settings
import json
import requests
from functools import wraps
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F, Count, Sum, Q, ExpressionWrapper, DecimalField
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponse
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from datetime import timedelta

from .forms import (
    CartAddProductForm,
    CheckoutForm,
    ProduitForm,
    VendorApplicationForm,
)
from .admin_forms import (
    AdminUserForm,
    AdminUserCreateForm,
    AdminCategorieForm,
    AdminTagForm,
    AdminProduitForm,
    AdminOrderForm,
    AdminOrderAddressForm,
    AdminVendorApplicationForm,
    AdminProfilUtilisateurForm,
    AdminCartForm,
    AdminCartItemForm,
    AdminProduitImageForm,
)
from .models import (
    Cart,
    CartItem,
    Categorie,
    Conversation,
    Message,
    Payment,
    Order,
    OrderItem,
    OrderAddress,
    Produit,
    ProduitImage,
    ProfilUtilisateur,
    Tag,
    VendorApplication,
)


User = get_user_model()


def product_list(request):
    categorie_slug = request.GET.get("categorie")
    tag_slug = request.GET.get("tag")
    search_query = request.GET.get("q")

    produits = (
        Produit.objects.filter(en_ligne=True, statut=Produit.Statut.PUBLIE, stock__gt=0)
        .select_related("categorie", "vendeur")
        .prefetch_related("tags", "images")
    )

    if categorie_slug:
        produits = produits.filter(categorie__slug=categorie_slug)

    if tag_slug:
        produits = produits.filter(tags__slug=tag_slug)

    if search_query:
        produits = produits.filter(
            Q(titre__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(tags__nom__icontains=search_query)
        ).distinct()

    paginator = Paginator(produits, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    categories = Categorie.objects.all().order_by("nom")
    tags = Tag.objects.all().order_by("nom")

    base_query = request.GET.copy()
    if "page" in base_query:
        base_query.pop("page")
    current_query = base_query.urlencode()

    paginated = page_obj.paginator.num_pages > 1

    context = {
        "produits": page_obj,
        "categories": categories,
        "tags": tags,
        "paginated": paginated,
        "active_category": categorie_slug,
        "active_tag": tag_slug,
        "search_query": search_query or "",
        "current_query": current_query,
    }
    return render(request, "ecommerce/product_list.html", context)


def single_product(request, product_id):
    produit = get_object_or_404(
        Produit.objects.select_related("vendeur", "categorie"),
        pk=product_id,
        en_ligne=True,
        statut=Produit.Statut.PUBLIE,
        stock__gt=0,
    )

    related_products = (
        Produit.objects.filter(categorie=produit.categorie, en_ligne=True, statut=Produit.Statut.PUBLIE)
        .exclude(pk=produit.pk)
        .select_related("categorie")
        .prefetch_related("tags")
        [:4]
    )

    add_to_cart_form = CartAddProductForm(produit=produit, initial={"quantity": 1})

    context = {
        "produit": produit,
        "related_products": related_products,
        "add_to_cart_form": add_to_cart_form,
    }
    return render(request, "ecommerce/single-product.html", context)


def _require_vendor(user):
    profil = getattr(user, "profilutilisateur", None)
    return profil and profil.est_vendeur


@login_required
def mes_produits(request):
    if not _require_vendor(request.user):
        messages.error(request, "Vous devez être un vendeur vérifié pour accéder à cette page.")
        return redirect("ecommerce:product_list")

    produits = (
        Produit.objects.filter(vendeur=request.user)
        .select_related("categorie")
        .prefetch_related("tags")
        .order_by("-created_at")
    )
    return render(request, "ecommerce/mes_produits.html", {"produits": produits})


@login_required
def ajouter_produit(request):
    if not _require_vendor(request.user):
        messages.error(request, "Seuls les vendeurs vérifiés peuvent ajouter des produits.")
        return redirect("ecommerce:product_list")

    if request.method == "POST":
        form = ProduitForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            produit = form.save(commit=False)
            produit.vendeur = request.user
            produit.save()
            form.save_m2m()
            messages.success(request, "Votre article a été ajouté avec succès et est en ligne.")
            return redirect("ecommerce:mes_produits")
    else:
        form = ProduitForm(user=request.user)

    return render(request, "ecommerce/ajouter_produit.html", {"form": form})


@login_required
def modifier_produit(request, produit_id):
    produit = get_object_or_404(Produit, pk=produit_id, vendeur=request.user)
    if not _require_vendor(request.user):
        messages.error(request, "Accès réservé aux vendeurs vérifiés.")
        return redirect("ecommerce:product_list")

    if request.method == "POST":
        form = ProduitForm(request.POST, request.FILES, instance=produit, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Produit mis à jour avec succès.")
            return redirect("ecommerce:mes_produits")
    else:
        form = ProduitForm(instance=produit, user=request.user)

    return render(request, "ecommerce/ajouter_produit.html", {"form": form, "produit": produit})


@login_required
@require_POST
def supprimer_produit(request, produit_id):
    produit = get_object_or_404(Produit, pk=produit_id, vendeur=request.user)
    produit.delete()
    messages.success(request, "Produit supprimé avec succès.")
    return redirect("ecommerce:mes_produits")


@login_required
def devenir_vendeur(request):
    profil = getattr(request.user, "profilutilisateur", None)
    if profil and profil.est_vendeur:
        messages.info(request, "Vous êtes déjà vendeur vérifié.")
        return redirect("ecommerce:mes_produits")

    application = VendorApplication.objects.filter(user=request.user, status=VendorApplication.STATUS_PENDING).first()
    if application:
        messages.info(request, "Votre demande est en cours de traitement.")
        return render(request, "pages/devenir_vendeur.html", {"application": application})

    if request.method == "POST":
        form = VendorApplicationForm(request.POST, user=request.user)
        if form.is_valid():
            application = form.save()
            messages.success(request, "Votre demande pour devenir vendeur a été enregistrée.")
            send_mail(
                subject="Demande reçue - LeDjassa",
                message=(
                    "Bonjour,\n\nVotre demande pour devenir vendeur a bien été reçue. "
                    "Notre équipe la traitera rapidement et vous recevrez un e-mail de confirmation.\n\n"
                    "Merci pour votre confiance."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[application.email],
                fail_silently=True,
            )
            return redirect("ecommerce:product_list")
    else:
        form = VendorApplicationForm(user=request.user)

    return render(request, "pages/devenir_vendeur.html", {"form": form})


def _get_active_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user, active=True)
    return cart


@login_required
def cart_detail(request):
    cart = _get_active_cart(request.user)
    items = cart.items.select_related("produit", "produit__vendeur")
    # Vérifier que les produits sont toujours disponibles
    valid_items = []
    for item in items:
        if item.produit.en_ligne and item.produit.statut == Produit.Statut.PUBLIE and item.produit.stock > 0:
            if item.quantity > item.produit.stock:
                item.quantity = item.produit.stock
                item.save()
            valid_items.append(item)
        else:
            item.delete()
    
    subtotal = sum(item.total for item in valid_items)
    item_count = sum(item.quantity for item in valid_items)
    return render(
        request,
        "ecommerce/cart.html",
        {
            "cart": cart,
            "items": valid_items,
            "subtotal": subtotal,
            "total": subtotal,
            "item_count": item_count,
        },
    )


@login_required
@require_POST
def cart_add(request, product_id):
    produit = get_object_or_404(Produit, pk=product_id, en_ligne=True, statut=Produit.Statut.PUBLIE)
    
    # Vérifier le stock avant d'ajouter
    if produit.stock <= 0:
        messages.error(request, "Ce produit n'est plus en stock.")
        return redirect("ecommerce:single_product", product_id=produit.pk)
    
    form = CartAddProductForm(request.POST, produit=produit)

    if form.is_valid():
        quantity = form.cleaned_data["quantity"]
        cart = _get_active_cart(request.user)
        
        # Vérifier à nouveau le stock avec verrouillage
        try:
            produit = Produit.objects.select_for_update().get(pk=product_id)
        except Produit.DoesNotExist:
            messages.error(request, "Ce produit n'existe plus.")
            return redirect("ecommerce:product_list")
        
        if produit.stock < quantity:
            messages.error(request, "Stock insuffisant pour cette quantité.")
            return redirect("ecommerce:single_product", product_id=produit.pk)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            produit=produit,
            defaults={"quantity": quantity, "unit_price": produit.prix},
        )

        if not created:
            new_quantity = cart_item.quantity + quantity
            if new_quantity > produit.stock:
                messages.error(request, "Stock insuffisant pour cette quantité.")
                return redirect("ecommerce:single_product", product_id=produit.pk)
            cart_item.quantity = new_quantity
        cart_item.unit_price = produit.prix
        cart_item.save()

        messages.success(request, "Produit ajouté au panier.")
        return redirect("ecommerce:cart_detail")

    messages.error(request, "Une erreur est survenue lors de l'ajout au panier.")
    return redirect("ecommerce:single_product", product_id=produit.pk)


@login_required
@require_POST
def cart_remove(request, item_id):
    cart = _get_active_cart(request.user)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    item.delete()
    messages.success(request, "Article retiré du panier.")
    return redirect("ecommerce:cart_detail")


@login_required
def checkout(request):
    cart = _get_active_cart(request.user)
    items = cart.items.select_related("produit", "produit__vendeur").all()

    if not items:
        messages.info(request, "Votre panier est vide.")
        return redirect("ecommerce:product_list")

    # Valider que tous les items sont encore disponibles
    valid_items = []
    for item in items:
        try:
            produit = Produit.objects.get(pk=item.produit_id)
        except Produit.DoesNotExist:
            # Produit supprimé entre temps
            item.delete()
            messages.warning(request, "Un produit a été supprimé et retiré de votre panier.")
            continue
        
        if not (produit.en_ligne and produit.statut == Produit.Statut.PUBLIE and produit.stock > 0):
            messages.warning(request, f"Le produit '{produit.titre}' n'est plus disponible et a été retiré de votre panier.")
            item.delete()
            continue
        if item.quantity > produit.stock:
            messages.warning(request, f"Le stock disponible pour '{produit.titre}' est de {produit.stock} unités. La quantité a été ajustée.")
            item.quantity = produit.stock
            item.save()
        valid_items.append(item)
    
    if not valid_items:
        messages.error(request, "Votre panier ne contient plus d'articles disponibles.")
        return redirect("ecommerce:cart_detail")

    profil = getattr(request.user, "profilutilisateur", None)
    initial_data = {}
    if profil:
        initial_data.update(
            {
                "nom": request.user.get_full_name() or request.user.username,
                "email": request.user.email,
                "telephone": profil.telephone,
                "ville": profil.ville,
            }
        )

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    shipping_address = form.create_address(request.user)
                    billing_address = shipping_address

                    order = Order.objects.create(
                        user=request.user,
                        shipping_address=shipping_address,
                        billing_address=billing_address,
                        cart=cart,
                    )

                    for item in valid_items:
                        # Verrouiller la ligne produit pendant la transaction
                        try:
                            produit = Produit.objects.select_for_update().get(pk=item.produit_id)
                        except Produit.DoesNotExist:
                            raise ValueError("Le produit a été supprimé entre temps.")
                        
                        if item.quantity > produit.stock:
                            raise ValueError("Stock insuffisant pour l'article {0}".format(produit.titre))

                        OrderItem.objects.create(
                            order=order,
                            produit=produit,
                            vendeur=produit.vendeur,
                            product_title=produit.titre,
                            unit_price=produit.prix,
                            quantity=item.quantity,
                        )

                        # Décrément atomique
                        Produit.objects.filter(pk=produit.pk).update(stock=F('stock') - item.quantity)
                        produit.refresh_from_db(fields=["stock", "statut", "en_ligne"])
                        if produit.stock <= 0:
                            produit.stock = 0
                            produit.statut = Produit.Statut.VENDU
                            produit.en_ligne = False
                            produit.save(update_fields=["stock", "statut", "en_ligne", "updated_at"])

                    order.recalculate_totals()

                    cart.items.all().delete()
                    cart.active = False
                    cart.save(update_fields=["active", "updated_at"])
                    Cart.objects.get_or_create(user=request.user, active=True)

                    # Rediriger vers le démarrage du paiement (provider configurable, défaut: mock)
                    provider = getattr(settings, "DEFAULT_PAYMENT_PROVIDER", "mock")
                    return redirect("ecommerce:payment_start", provider=provider, reference=order.reference)
            except ValueError as exc:
                messages.error(request, str(exc))
    else:
        form = CheckoutForm(initial=initial_data)

    subtotal = sum(item.total for item in valid_items)
    return render(
        request,
        "ecommerce/checkout.html",
        {
            "cart": cart,
            "items": valid_items,
            "subtotal": subtotal,
            "total": subtotal,
            "form": form,
        },
    )


@login_required
def order_confirmation(request, reference):
    order = get_object_or_404(Order, reference=reference, user=request.user)
    return render(request, "ecommerce/confirmation.html", {"order": order})


# Paiements
@login_required
def payment_start(request, provider: str, reference: str):
    order = get_object_or_404(Order, reference=reference, user=request.user)
    order.recalculate_totals()
    payment, _ = Payment.objects.get_or_create(
        order=order,
        defaults={
            "provider": provider if provider in dict(Payment.PROVIDERS) else "mock",
            "amount": order.total_amount,
        },
    )
    order.payment_status = "pending"
    order.payment_provider = payment.provider
    order.save(update_fields=["payment_status", "payment_provider", "updated_at"])

    # CinetPay (désactivé par défaut: utilise la page mock si non configuré)
    if payment.provider == "cinetpay":
        base_url = getattr(settings, "CINETPAY_API_BASE", "https://api-checkout.cinetpay.com").rstrip("/")
        init_url = f"{base_url}/v2/payment"
        notify_url = request.build_absolute_uri(reverse("ecommerce:payment_webhook", args=["cinetpay"]))
        return_url = request.build_absolute_uri(reverse("ecommerce:payment_return", args=[order.reference]))

        api_key = getattr(settings, "CINETPAY_API_KEY", None)
        site_id = getattr(settings, "CINETPAY_SITE_ID", None)
        if not api_key or not site_id:
            messages.error(request, "Configuration CinetPay manquante. Utilisation du paiement de démonstration.")
            return render(request, "ecommerce/payment_mock.html", {"order": order, "payment": payment})
        
        payload = {
            "apikey": api_key,
            "site_id": site_id,
            "transaction_id": order.reference,
            "amount": float(order.total_amount),
            "currency": "XOF",
            "description": f"Commande {order.reference}",
            "return_url": return_url,
            "notify_url": notify_url,
            "customer_id": str(request.user.id),
            "customer_name": request.user.get_username(),
            "channels": "ALL",
        }
        try:
            resp = requests.post(init_url, json=payload, timeout=20)
            data = resp.json()
            if data.get("code") == "201" and data.get("data", {}).get("payment_url"):
                payment.status = "pending"
                payment.provider_reference = data["data"].get("payment_token", "")
                payment.return_url = return_url
                payment.save(update_fields=["status", "provider_reference", "return_url", "updated_at"])
                return redirect(data["data"]["payment_url"])
            messages.error(request, "Impossible d'initialiser le paiement CinetPay.")
        except Exception:
            pass
        # Fallback vers page mock
    # Flux de démonstration: page interne simulant le paiement
    return render(request, "ecommerce/payment_mock.html", {"order": order, "payment": payment})


@login_required
def payment_return(request, reference: str):
    order = get_object_or_404(Order, reference=reference, user=request.user)
    payment = getattr(order, "payment", None)
    if payment:
        if payment.provider == "cinetpay":
            # Pour CinetPay, on attend le webhook. Informer l'utilisateur.
            if order.payment_status != "paid":
                messages.info(request, "Paiement en cours de vérification. Vous recevrez une confirmation sous peu.")
            else:
                messages.success(request, "Paiement confirmé. Merci pour votre achat.")
            return redirect("ecommerce:order_confirmation", reference=order.reference)
        # mock
        payment.status = "succeeded"
        payment.provider_reference = payment.provider_reference or f"demo-{order.reference}"
        payment.save(update_fields=["status", "provider_reference", "updated_at"])
        order.mark_paid(provider_ref=payment.provider_reference)
        messages.success(request, "Paiement confirmé. Merci pour votre achat.")
    return redirect("ecommerce:order_confirmation", reference=order.reference)


@csrf_exempt
def payment_webhook(request, provider: str):
    if provider == "cinetpay" and request.method == "POST":
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except Exception:
            payload = {}

        # Optionnel: vérifier un token partagé dans l'en-tête
        expected = getattr(settings, "CINETPAY_NOTIFY_TOKEN", "")
        received = request.headers.get("X-Cinetpay-Token", "")
        if expected and received != expected:
            return HttpResponse(status=401)

        transaction_id = payload.get("transaction_id") or payload.get("data", {}).get("transaction_id")
        if not transaction_id:
            return HttpResponse(status=400)

        # Vérifier le statut auprès de CinetPay
        base_url = getattr(settings, "CINETPAY_API_BASE", "https://api-checkout.cinetpay.com").rstrip("/")
        check_url = f"{base_url}/v2/payment/check"
        api_key = getattr(settings, "CINETPAY_API_KEY", None)
        site_id = getattr(settings, "CINETPAY_SITE_ID", None)
        if not api_key or not site_id:
            return HttpResponse(status=400)
        
        body = {
            "apikey": api_key,
            "site_id": site_id,
            "transaction_id": transaction_id,
        }
        try:
            resp = requests.post(check_url, json=body, timeout=20)
            data = resp.json()
            if data.get("code") == "00" and data.get("data", {}).get("status") == "ACCEPTED":
                order = Order.objects.filter(reference=transaction_id).first()
                if order:
                    order.mark_paid(provider_ref=data["data"].get("payment_token", "cinetpay"))
                return HttpResponse(status=200)
        except Exception:
            pass
        return HttpResponse(status=400)

    return HttpResponse(status=405)


@login_required
def mes_commandes(request):
    orders = (
        Order.objects.filter(user=request.user)
        .select_related("shipping_address", "billing_address")
        .prefetch_related("items", "items__produit", "items__vendeur")
        .order_by("-created_at")
    )
    return render(request, "ecommerce/mes_achats.html", {"orders": orders})


@login_required
def messagerie_accueil(request):
    conversations = Conversation.objects.filter(
        Q(participant1=request.user) | Q(participant2=request.user)
    ).order_by("-updated_at")
    return render(request, "ecommerce/messagerie_accueil.html", {"conversations": conversations})


@login_required
def afficher_conversation(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id)
    if request.user not in {conversation.participant1, conversation.participant2}:
        messages.error(request, "Vous n'avez pas accès à cette conversation.")
        return redirect("ecommerce:messagerie_accueil")

    thread_messages = conversation.messages.select_related("expediteur")

    if request.method == "POST":
        contenu = request.POST.get("contenu", "").strip()
        if contenu:
            Message.objects.create(conversation=conversation, expediteur=request.user, contenu=contenu)
            conversation.save()  # met à jour updated_at
            return redirect("ecommerce:afficher_conversation", conversation_id=conversation.id)

    return render(
        request,
        "ecommerce/afficher_conversation.html",
        {"conversation": conversation, "thread_messages": thread_messages},
    )


@login_required
def demarrer_conversation(request, user_id):
    autre_user = get_object_or_404(User, id=user_id)
    if autre_user == request.user:
        messages.error(request, "Impossible de démarrer une conversation avec vous-même.")
        return redirect("ecommerce:messagerie_accueil")

    if request.user.id < autre_user.id:
        participant1, participant2 = request.user, autre_user
    else:
        participant1, participant2 = autre_user, request.user

    conversation, created = Conversation.objects.get_or_create(
        participant1=participant1,
        participant2=participant2,
    )

    if created:
        messages.success(request, "Conversation créée avec succès.")

    return redirect("ecommerce:afficher_conversation", conversation_id=conversation.id)


# Admin Dashboard
def is_superuser(user):
    return user.is_authenticated and user.is_superuser


@login_required
@user_passes_test(is_superuser)
def admin_dashboard(request):
    """Dashboard admin professionnel avec toutes les fonctionnalités admin."""
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Statistiques globales
    stats = {
        "total_users": User.objects.count(),
        "total_vendors": User.objects.filter(profilutilisateur__is_vendor_verified=True).count(),
        "total_products": Produit.objects.count(),
        "products_online": Produit.objects.filter(en_ligne=True, statut=Produit.Statut.PUBLIE, stock__gt=0).count(),
        "total_orders": Order.objects.count(),
        "orders_today": Order.objects.filter(created_at__date=today).count(),
        "orders_week": Order.objects.filter(created_at__date__gte=week_ago).count(),
        "orders_month": Order.objects.filter(created_at__date__gte=month_ago).count(),
        "total_revenue": Order.objects.filter(payment_status="paid").aggregate(Sum("total_amount"))["total_amount__sum"] or 0,
        "revenue_month": Order.objects.filter(payment_status="paid", created_at__date__gte=month_ago).aggregate(Sum("total_amount"))["total_amount__sum"] or 0,
        "pending_vendor_apps": VendorApplication.objects.filter(status=VendorApplication.STATUS_PENDING).count(),
        "low_stock_products": Produit.objects.filter(stock__lte=3, stock__gt=0).count(),
    }
    
    # Données récentes
    recent_orders = Order.objects.select_related("user", "shipping_address").prefetch_related("items").order_by("-created_at")[:10]
    pending_applications = VendorApplication.objects.select_related("user").filter(status=VendorApplication.STATUS_PENDING).order_by("-created_at")[:10]
    low_stock = Produit.objects.filter(stock__lte=3, stock__gt=0).select_related("vendeur", "categorie").order_by("stock", "-updated_at")[:10]
    recent_products = Produit.objects.select_related("vendeur", "categorie").order_by("-created_at")[:10]
    
    # Top vendeurs - calculer le revenu avec les champs réels
    top_vendors = User.objects.filter(
        sold_items__isnull=False
    ).annotate(
        total_sales=Count("sold_items", distinct=True),
        total_revenue=Sum(
            ExpressionWrapper(
                F('sold_items__unit_price') * F('sold_items__quantity'),
                output_field=DecimalField(max_digits=10, decimal_places=2)
            )
        )
    ).order_by("-total_revenue")[:5]
    
    # Catégories les plus vendues
    top_categories = Categorie.objects.annotate(
        product_count=Count("produits"),
        order_count=Count("produits__order_items")
    ).order_by("-order_count")[:5]
    
    context = {
        "stats": stats,
        "recent_orders": recent_orders,
        "pending_applications": pending_applications,
        "low_stock": low_stock,
        "recent_products": recent_products,
        "top_vendors": top_vendors,
        "top_categories": top_categories,
    }
    
    return render(request, "ecommerce/admin_dashboard.html", context)


# ============================================
# ADMIN CRUD VIEWS - Toutes les fonctionnalités de l'admin Django
# ============================================

# Helper pour vérifier si superuser
def admin_required(view_func):
    """Decorator pour vérifier que l'utilisateur est superuser."""
    @wraps(view_func)
    @login_required
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_superuser:
            messages.error(request, "Accès refusé. Seuls les administrateurs peuvent accéder à cette page.")
            from django.urls import reverse
            try:
                return redirect('ecommerce:admin_dashboard')
            except:
                return redirect('/')
        return view_func(request, *args, **kwargs)
    return wrapped_view


# ============================================
# USER MANAGEMENT
# ============================================

@admin_required
def admin_user_list(request):
    """Liste des utilisateurs avec recherche et filtres."""
    search = request.GET.get('q', '')
    users = User.objects.all()
    
    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )
    
    paginator = Paginator(users, 20)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)
    
    return render(request, 'ecommerce/admin/user_list.html', {
        'users': page_obj,
        'search': search,
    })


@admin_required
def admin_user_detail(request, user_id):
    """Détail d'un utilisateur."""
    user = get_object_or_404(User, pk=user_id)
    profil = getattr(user, 'profilutilisateur', None)
    return render(request, 'ecommerce/admin/user_detail.html', {
        'user': user,
        'profil': profil,
    })


@admin_required
def admin_user_create(request):
    """Créer un utilisateur."""
    if request.method == 'POST':
        form = AdminUserCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Utilisateur créé avec succès.')
            return redirect('ecommerce:admin_user_list')
    else:
        form = AdminUserCreateForm()
    return render(request, 'ecommerce/admin/user_form.html', {'form': form, 'action': 'Créer'})


@admin_required
def admin_user_update(request, user_id):
    """Modifier un utilisateur."""
    user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        form = AdminUserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Utilisateur modifié avec succès.')
            return redirect('ecommerce:admin_user_detail', user_id=user.id)
    else:
        form = AdminUserForm(instance=user)
    return render(request, 'ecommerce/admin/user_form.html', {'form': form, 'user': user, 'action': 'Modifier'})


@admin_required
@require_POST
def admin_user_delete(request, user_id):
    """Supprimer un utilisateur."""
    user = get_object_or_404(User, pk=user_id)
    username = user.username
    user.delete()
    messages.success(request, f'Utilisateur {username} supprimé.')
    return redirect('ecommerce:admin_user_list')


# ============================================
# CATEGORIE MANAGEMENT
# ============================================

@admin_required
def admin_categorie_list(request):
    """Liste des catégories."""
    search = request.GET.get('q', '')
    categories = Categorie.objects.all()
    
    if search:
        categories = categories.filter(Q(nom__icontains=search) | Q(slug__icontains=search))
    
    paginator = Paginator(categories, 20)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)
    
    return render(request, 'ecommerce/admin/categorie_list.html', {
        'categories': page_obj,
        'search': search,
    })


@admin_required
def admin_categorie_detail(request, categorie_id):
    """Détail d'une catégorie."""
    categorie = get_object_or_404(Categorie, pk=categorie_id)
    return render(request, 'ecommerce/admin/categorie_detail.html', {'categorie': categorie})


@admin_required
def admin_categorie_create(request):
    """Créer une catégorie."""
    if request.method == 'POST':
        form = AdminCategorieForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Catégorie créée avec succès.')
            return redirect('ecommerce:admin_categorie_list')
    else:
        form = AdminCategorieForm()
    return render(request, 'ecommerce/admin/categorie_form.html', {'form': form, 'action': 'Créer'})


@admin_required
def admin_categorie_update(request, categorie_id):
    """Modifier une catégorie."""
    categorie = get_object_or_404(Categorie, pk=categorie_id)
    if request.method == 'POST':
        form = AdminCategorieForm(request.POST, request.FILES, instance=categorie)
        if form.is_valid():
            form.save()
            messages.success(request, 'Catégorie modifiée avec succès.')
            return redirect('ecommerce:admin_categorie_detail', categorie_id=categorie.id)
    else:
        form = AdminCategorieForm(instance=categorie)
    return render(request, 'ecommerce/admin/categorie_form.html', {'form': form, 'categorie': categorie, 'action': 'Modifier'})


@admin_required
@require_POST
def admin_categorie_delete(request, categorie_id):
    """Supprimer une catégorie."""
    categorie = get_object_or_404(Categorie, pk=categorie_id)
    nom = categorie.nom
    categorie.delete()
    messages.success(request, f'Catégorie {nom} supprimée.')
    return redirect('ecommerce:admin_categorie_list')


# ============================================
# TAG MANAGEMENT
# ============================================

@admin_required
def admin_tag_list(request):
    """Liste des tags."""
    search = request.GET.get('q', '')
    tags = Tag.objects.all()
    
    if search:
        tags = tags.filter(Q(nom__icontains=search) | Q(slug__icontains=search))
    
    paginator = Paginator(tags, 20)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)
    
    return render(request, 'ecommerce/admin/tag_list.html', {
        'tags': page_obj,
        'search': search,
    })


@admin_required
def admin_tag_detail(request, tag_id):
    """Détail d'un tag."""
    tag = get_object_or_404(Tag, pk=tag_id)
    return render(request, 'ecommerce/admin/tag_detail.html', {'tag': tag})


@admin_required
def admin_tag_create(request):
    """Créer un tag."""
    if request.method == 'POST':
        form = AdminTagForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tag créé avec succès.')
            return redirect('ecommerce:admin_tag_list')
    else:
        form = AdminTagForm()
    return render(request, 'ecommerce/admin/tag_form.html', {'form': form, 'action': 'Créer'})


@admin_required
def admin_tag_update(request, tag_id):
    """Modifier un tag."""
    tag = get_object_or_404(Tag, pk=tag_id)
    if request.method == 'POST':
        form = AdminTagForm(request.POST, instance=tag)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tag modifié avec succès.')
            return redirect('ecommerce:admin_tag_detail', tag_id=tag.id)
    else:
        form = AdminTagForm(instance=tag)
    return render(request, 'ecommerce/admin/tag_form.html', {'form': form, 'tag': tag, 'action': 'Modifier'})


@admin_required
@require_POST
def admin_tag_delete(request, tag_id):
    """Supprimer un tag."""
    tag = get_object_or_404(Tag, pk=tag_id)
    nom = tag.nom
    tag.delete()
    messages.success(request, f'Tag {nom} supprimé.')
    return redirect('ecommerce:admin_tag_list')


# ============================================
# PRODUIT MANAGEMENT
# ============================================

@admin_required
def admin_produit_list(request):
    """Liste des produits avec recherche et filtres."""
    search = request.GET.get('q', '')
    statut = request.GET.get('statut', '')
    etat = request.GET.get('etat', '')
    en_ligne = request.GET.get('en_ligne', '')
    
    produits = Produit.objects.select_related('vendeur', 'categorie').prefetch_related('tags')
    
    if search:
        produits = produits.filter(Q(titre__icontains=search) | Q(description__icontains=search))
    if statut:
        produits = produits.filter(statut=statut)
    if etat:
        produits = produits.filter(etat=etat)
    if en_ligne == 'true':
        produits = produits.filter(en_ligne=True)
    elif en_ligne == 'false':
        produits = produits.filter(en_ligne=False)
    
    paginator = Paginator(produits, 20)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)
    
    return render(request, 'ecommerce/admin/produit_list.html', {
        'produits': page_obj,
        'search': search,
        'statut': statut,
        'etat': etat,
        'en_ligne': en_ligne,
    })


@admin_required
def admin_produit_detail(request, produit_id):
    """Détail d'un produit."""
    produit = get_object_or_404(Produit.objects.select_related('vendeur', 'categorie').prefetch_related('tags', 'images'), pk=produit_id)
    return render(request, 'ecommerce/admin/produit_detail.html', {'produit': produit})


@admin_required
def admin_produit_create(request):
    """Créer un produit."""
    if request.method == 'POST':
        form = AdminProduitForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Produit créé avec succès.')
            return redirect('ecommerce:admin_produit_list')
    else:
        form = AdminProduitForm()
        # Filtrer les vendeurs vérifiés
        vendeurs_ids = ProfilUtilisateur.objects.filter(
            role=ProfilUtilisateur.Roles.VENDEUR,
            is_vendor_verified=True
        ).values_list('user_id', flat=True)
        form.fields['vendeur'].queryset = User.objects.filter(id__in=vendeurs_ids)
    return render(request, 'ecommerce/admin/produit_form.html', {'form': form, 'action': 'Créer'})


@admin_required
def admin_produit_update(request, produit_id):
    """Modifier un produit."""
    produit = get_object_or_404(Produit, pk=produit_id)
    if request.method == 'POST':
        form = AdminProduitForm(request.POST, request.FILES, instance=produit)
        if form.is_valid():
            form.save()
            messages.success(request, 'Produit modifié avec succès.')
            return redirect('ecommerce:admin_produit_detail', produit_id=produit.id)
    else:
        form = AdminProduitForm(instance=produit)
        vendeurs_ids = ProfilUtilisateur.objects.filter(
            role=ProfilUtilisateur.Roles.VENDEUR,
            is_vendor_verified=True
        ).values_list('user_id', flat=True)
        form.fields['vendeur'].queryset = User.objects.filter(id__in=vendeurs_ids)
    return render(request, 'ecommerce/admin/produit_form.html', {'form': form, 'produit': produit, 'action': 'Modifier'})


@admin_required
@require_POST
def admin_produit_delete(request, produit_id):
    """Supprimer un produit."""
    produit = get_object_or_404(Produit, pk=produit_id)
    titre = produit.titre
    produit.delete()
    messages.success(request, f'Produit {titre} supprimé.')
    return redirect('ecommerce:admin_produit_list')


# ============================================
# ORDER MANAGEMENT
# ============================================

@admin_required
def admin_order_list(request):
    """Liste des commandes avec recherche et filtres."""
    search = request.GET.get('q', '')
    status = request.GET.get('status', '')
    payment_status = request.GET.get('payment_status', '')
    
    orders = Order.objects.select_related('user', 'shipping_address', 'billing_address').prefetch_related('items')
    
    if search:
        orders = orders.filter(
            Q(reference__icontains=search) |
            Q(user__username__icontains=search) |
            Q(user__email__icontains=search)
        )
    if status:
        orders = orders.filter(status=status)
    if payment_status:
        orders = orders.filter(payment_status=payment_status)
    
    paginator = Paginator(orders, 20)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)
    
    return render(request, 'ecommerce/admin/order_list.html', {
        'orders': page_obj,
        'search': search,
        'status': status,
        'payment_status': payment_status,
    })


@admin_required
def admin_order_detail(request, order_id):
    """Détail d'une commande."""
    order = get_object_or_404(Order.objects.select_related('user', 'shipping_address', 'billing_address').prefetch_related('items', 'items__produit', 'items__vendeur'), pk=order_id)
    return render(request, 'ecommerce/admin/order_detail.html', {'order': order})


@admin_required
def admin_order_update(request, order_id):
    """Modifier une commande."""
    order = get_object_or_404(Order, pk=order_id)
    if request.method == 'POST':
        form = AdminOrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, 'Commande modifiée avec succès.')
            return redirect('ecommerce:admin_order_detail', order_id=order.id)
    else:
        form = AdminOrderForm(instance=order)
    return render(request, 'ecommerce/admin/order_form.html', {'form': form, 'order': order, 'action': 'Modifier'})


@admin_required
@require_POST
def admin_order_delete(request, order_id):
    """Supprimer une commande."""
    order = get_object_or_404(Order, pk=order_id)
    reference = order.reference
    order.delete()
    messages.success(request, f'Commande {reference} supprimée.')
    return redirect('ecommerce:admin_order_list')


# ============================================
# VENDOR APPLICATION MANAGEMENT
# ============================================

@admin_required
def admin_vendor_application_list(request):
    """Liste des demandes vendeurs."""
    search = request.GET.get('q', '')
    status = request.GET.get('status', '')
    
    applications = VendorApplication.objects.select_related('user', 'reviewed_by')
    
    if search:
        applications = applications.filter(
            Q(user__username__icontains=search) |
            Q(email__icontains=search)
        )
    if status:
        applications = applications.filter(status=status)
    
    paginator = Paginator(applications, 20)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)
    
    return render(request, 'ecommerce/admin/vendor_application_list.html', {
        'applications': page_obj,
        'search': search,
        'status': status,
    })


@admin_required
def admin_vendor_application_detail(request, app_id):
    """Détail d'une demande vendeur."""
    app = get_object_or_404(VendorApplication.objects.select_related('user', 'reviewed_by'), pk=app_id)
    return render(request, 'ecommerce/admin/vendor_application_detail.html', {'application': app})


@admin_required
def admin_vendor_application_update(request, app_id):
    """Modifier une demande vendeur."""
    app = get_object_or_404(VendorApplication, pk=app_id)
    if request.method == 'POST':
        form = AdminVendorApplicationForm(request.POST, instance=app)
        if form.is_valid():
            instance = form.save(commit=False)
            if instance.status == VendorApplication.STATUS_APPROVED and not instance.reviewed_at:
                instance.reviewed_by = request.user
                instance.reviewed_at = timezone.now()
                # Activer le vendeur
                profil = getattr(instance.user, 'profilutilisateur', None)
                if profil:
                    profil.activer_vendeur()
            elif instance.status == VendorApplication.STATUS_REJECTED and not instance.reviewed_at:
                instance.reviewed_by = request.user
                instance.reviewed_at = timezone.now()
            instance.save()
            messages.success(request, 'Demande modifiée avec succès.')
            return redirect('ecommerce:admin_vendor_application_detail', app_id=app.id)
    else:
        form = AdminVendorApplicationForm(instance=app)
    return render(request, 'ecommerce/admin/vendor_application_form.html', {'form': form, 'application': app, 'action': 'Modifier'})


@admin_required
@require_POST
def admin_vendor_application_delete(request, app_id):
    """Supprimer une demande vendeur."""
    app = get_object_or_404(VendorApplication, pk=app_id)
    app.delete()
    messages.success(request, 'Demande supprimée.')
    return redirect('ecommerce:admin_vendor_application_list')


# ============================================
# PROFIL UTILISATEUR MANAGEMENT
# ============================================

@admin_required
def admin_profil_list(request):
    """Liste des profils utilisateurs."""
    search = request.GET.get('q', '')
    role = request.GET.get('role', '')
    is_verified = request.GET.get('is_verified', '')
    
    profils = ProfilUtilisateur.objects.select_related('user')
    
    if search:
        profils = profils.filter(
            Q(user__username__icontains=search) |
            Q(user__email__icontains=search)
        )
    if role:
        profils = profils.filter(role=role)
    if is_verified == 'true':
        profils = profils.filter(is_vendor_verified=True)
    elif is_verified == 'false':
        profils = profils.filter(is_vendor_verified=False)
    
    paginator = Paginator(profils, 20)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)
    
    return render(request, 'ecommerce/admin/profil_list.html', {
        'profils': page_obj,
        'search': search,
        'role': role,
        'is_verified': is_verified,
    })


@admin_required
def admin_profil_detail(request, profil_id):
    """Détail d'un profil."""
    profil = get_object_or_404(ProfilUtilisateur.objects.select_related('user'), pk=profil_id)
    return render(request, 'ecommerce/admin/profil_detail.html', {'profil': profil})


@admin_required
def admin_profil_update(request, profil_id):
    """Modifier un profil."""
    profil = get_object_or_404(ProfilUtilisateur, pk=profil_id)
    if request.method == 'POST':
        form = AdminProfilUtilisateurForm(request.POST, instance=profil)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil modifié avec succès.')
            return redirect('ecommerce:admin_profil_detail', profil_id=profil.id)
    else:
        form = AdminProfilUtilisateurForm(instance=profil)
    return render(request, 'ecommerce/admin/profil_form.html', {'form': form, 'profil': profil, 'action': 'Modifier'})


# ============================================
# CART MANAGEMENT
# ============================================

@admin_required
def admin_cart_list(request):
    """Liste des paniers."""
    search = request.GET.get('q', '')
    active = request.GET.get('active', '')
    
    carts = Cart.objects.select_related('user')
    
    if search:
        carts = carts.filter(user__username__icontains=search)
    if active == 'true':
        carts = carts.filter(active=True)
    elif active == 'false':
        carts = carts.filter(active=False)
    
    paginator = Paginator(carts, 20)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)
    
    return render(request, 'ecommerce/admin/cart_list.html', {
        'carts': page_obj,
        'search': search,
        'active': active,
    })


@admin_required
def admin_cart_detail(request, cart_id):
    """Détail d'un panier."""
    cart = get_object_or_404(Cart.objects.select_related('user').prefetch_related('items', 'items__produit'), pk=cart_id)
    return render(request, 'ecommerce/admin/cart_detail.html', {'cart': cart})


@admin_required
@require_POST
def admin_cart_delete(request, cart_id):
    """Supprimer un panier."""
    cart = get_object_or_404(Cart, pk=cart_id)
    cart.delete()
    messages.success(request, 'Panier supprimé.')
    return redirect('ecommerce:admin_cart_list')
