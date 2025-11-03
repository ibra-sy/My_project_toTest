from django.conf import settings
import json
import requests
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

from .forms import (
    CartAddProductForm,
    CheckoutForm,
    ProduitForm,
    VendorApplicationForm,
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
        .prefetch_related("tags")[:4]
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
    subtotal = cart.subtotal()
    item_count = cart.total_items()
    return render(
        request,
        "ecommerce/cart.html",
        {
            "cart": cart,
            "items": items,
            "subtotal": subtotal,
            "total": subtotal,
            "item_count": item_count,
        },
    )


@login_required
@require_POST
def cart_add(request, product_id):
    produit = get_object_or_404(Produit, pk=product_id, en_ligne=True, statut=Produit.Statut.PUBLIE)
    form = CartAddProductForm(request.POST, produit=produit)

    if form.is_valid():
        quantity = form.cleaned_data["quantity"]
        cart = _get_active_cart(request.user)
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

                    for item in items:
                        # Verrouiller la ligne produit pendant la transaction
                        produit = Produit.objects.select_for_update().get(pk=item.produit_id)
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

    subtotal = cart.subtotal()
    return render(
        request,
        "ecommerce/checkout.html",
        {
            "cart": cart,
            "items": items,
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

        payload = {
            "apikey": settings.CINETPAY_API_KEY,
            "site_id": settings.CINETPAY_SITE_ID,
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
        body = {
            "apikey": settings.CINETPAY_API_KEY,
            "site_id": settings.CINETPAY_SITE_ID,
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