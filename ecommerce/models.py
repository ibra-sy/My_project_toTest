"""Modèles de l'application e-commerce."""

from decimal import Decimal
import uuid

from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from django.core.validators import FileExtensionValidator


User = get_user_model()


class TimeStampedModel(models.Model):
    """Base abstraite avec dates de création et de mise à jour."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Categorie(TimeStampedModel):
    nom = models.CharField(max_length=100, unique=True, verbose_name=_("Nom de la catégorie"))
    slug = models.SlugField(max_length=120, unique=True, verbose_name=_("Slug"))
    description = models.TextField(blank=True, verbose_name=_("Description"))
    image = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True,
        verbose_name=_("Image illustrant la catégorie"),
    )

    class Meta:
        verbose_name = _("Catégorie")
        verbose_name_plural = _("Catégories")
        ordering = ["nom"]

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
        super().save(*args, **kwargs)


class Tag(TimeStampedModel):
    nom = models.CharField(max_length=60, unique=True, verbose_name=_("Nom du tag"))
    slug = models.SlugField(max_length=80, unique=True, verbose_name=_("Slug"))

    class Meta:
        verbose_name = _("Tag")
        verbose_name_plural = _("Tags")
        ordering = ["nom"]

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
        super().save(*args, **kwargs)


class Produit(TimeStampedModel):
    class Statut(models.TextChoices):
        BROUILLON = "brouillon", _("Brouillon")
        PUBLIE = "publie", _("Publié")
        VENDU = "vendu", _("Vendu")
        ARCHIVE = "archive", _("Archivé")

    class Etat(models.TextChoices):
        NEUF = "neuf", _("Neuf")
        OCCASION = "occasion", _("Occasion")
        TRES_BON = "tres_bon", _("Très bon état")
        BON = "bon", _("Bon état")
        ACCEPTABLE = "acceptable", _("Acceptable")

    titre = models.CharField(max_length=200, verbose_name=_("Titre"))
    slug = models.SlugField(max_length=220, unique=True, verbose_name=_("Slug"))
    description = models.TextField(verbose_name=_("Description"))
    prix = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
        verbose_name=_("Prix"),
    )
    stock = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(0)],
        verbose_name=_("Stock disponible"),
    )
    etat = models.CharField(
        max_length=20,
        choices=Etat.choices,
        default=Etat.OCCASION,
        verbose_name=_("État"),
    )
    statut = models.CharField(
        max_length=20,
        choices=Statut.choices,
        default=Statut.BROUILLON,
        verbose_name=_("Statut"),
    )
    en_ligne = models.BooleanField(default=True, verbose_name=_("Visible en boutique"))
    vendeur = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="produits",
        verbose_name=_("Vendeur"),
    )
    categorie = models.ForeignKey(
        "Categorie",
        on_delete=models.SET_NULL,
        null=True,
        related_name="produits",
        verbose_name=_("Catégorie"),
    )
    tags = models.ManyToManyField(
        "Tag",
        blank=True,
        related_name="produits",
        verbose_name=_("Tags"),
    )
    image = models.ImageField(
        upload_to="produits/couvertures/",
        blank=True,
        null=True,
        verbose_name=_("Image principale"),
        validators=[FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png"])],
    )
    published_at = models.DateTimeField(blank=True, null=True, verbose_name=_("Date de publication"))

    class Meta:
        verbose_name = _("Produit")
        verbose_name_plural = _("Produits")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["en_ligne", "statut", "stock", "created_at"], name="prod_list_idx"),
            models.Index(fields=["slug"], name="prod_slug_idx"),
        ]

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.titre)
            slug = base_slug
            index = 1
            while Produit.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                index += 1
                slug = f"{base_slug}-{index}"
            self.slug = slug

        if self.statut == self.Statut.PUBLIE and not self.published_at:
            self.published_at = timezone.now()
        if self.statut != self.Statut.PUBLIE and self.published_at:
            self.published_at = None

        super().save(*args, **kwargs)

    @property
    def est_publie(self) -> bool:
        return self.statut == self.Statut.PUBLIE and self.en_ligne

    @property
    def disponible(self) -> bool:
        return self.est_publie and self.stock > 0


class ProduitImage(TimeStampedModel):
    produit = models.ForeignKey(
        "Produit",
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name=_("Produit"),
    )
    image = models.ImageField(upload_to="produits/galerie/", verbose_name=_("Image"))
    legende = models.CharField(max_length=255, blank=True, verbose_name=_("Légende"))
    position = models.PositiveIntegerField(default=0, verbose_name=_("Ordre d'affichage"))

    class Meta:
        verbose_name = _("Image de produit")
        verbose_name_plural = _("Images de produit")
        ordering = ["position", "id"]

    def __str__(self):
        return f"{self.produit.titre} - {self.legende or _('Image')}"


class ProfilUtilisateur(TimeStampedModel):
    class Roles(models.TextChoices):
        CLIENT = "client", _("Client")
        VENDEUR = "vendeur", _("Vendeur")

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profilutilisateur")
    role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.CLIENT)
    telephone = models.CharField(max_length=20, blank=True, verbose_name=_("Téléphone"))
    ville = models.CharField(max_length=120, blank=True, verbose_name=_("Ville"))
    adresse = models.CharField(max_length=255, blank=True, verbose_name=_("Adresse"))
    is_vendor_verified = models.BooleanField(default=False, verbose_name=_("Vendeur approuvé"))
    vendor_since = models.DateTimeField(blank=True, null=True, verbose_name=_("Vendeur depuis"))

    class Meta:
        verbose_name = _("Profil utilisateur")
        verbose_name_plural = _("Profils utilisateurs")

    def __str__(self):
        return f"{self.user.get_username()} ({self.role})"

    @property
    def est_vendeur(self) -> bool:
        return self.role == self.Roles.VENDEUR and self.is_vendor_verified

    def activer_vendeur(self):
        self.role = self.Roles.VENDEUR
        self.is_vendor_verified = True
        if not self.vendor_since:
            self.vendor_since = timezone.now()
        self.save(
            update_fields=[
                "role",
                "is_vendor_verified",
                "vendor_since",
                "updated_at",
            ]
        )


class VendorApplication(TimeStampedModel):
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"

    STATUS_CHOICES = (
        (STATUS_PENDING, _("En attente")),
        (STATUS_APPROVED, _("Approuvée")),
        (STATUS_REJECTED, _("Refusée")),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="vendor_applications")
    email = models.EmailField(verbose_name=_("E-mail de contact"))
    message = models.TextField(blank=True, verbose_name=_("Message"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="vendor_applications_reviewed",
        verbose_name=_("Traité par"),
    )
    reviewed_at = models.DateTimeField(blank=True, null=True, verbose_name=_("Traitée le"))
    notes = models.TextField(blank=True, verbose_name=_("Notes internes"))

    class Meta:
        verbose_name = _("Demande pour devenir vendeur")
        verbose_name_plural = _("Demandes pour devenir vendeur")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Demande vendeur #{self.pk} - {self.user.get_username()}"


class Cart(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="carts")
    active = models.BooleanField(default=True, verbose_name=_("Panier actif"))
    notes = models.TextField(blank=True, verbose_name=_("Notes"))

    class Meta:
        verbose_name = _("Panier")
        verbose_name_plural = _("Paniers")
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=Q(active=True),
                name="unique_active_cart_per_user",
            )
        ]

    def __str__(self):
        return f"Panier de {self.user.get_username()}"

    def total_items(self) -> int:
        return sum(item.quantity for item in self.items.all())

    def subtotal(self) -> Decimal:
        return sum(item.total for item in self.items.select_related("produit"))

    def total(self) -> Decimal:
        return self.subtotal()


class CartItem(TimeStampedModel):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name=_("Panier"),
    )
    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE,
        related_name="cart_items",
        verbose_name=_("Produit"),
    )
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
        default=Decimal("0"),
    )

    class Meta:
        verbose_name = _("Article de panier")
        verbose_name_plural = _("Articles de panier")
        unique_together = ("cart", "produit")

    def __str__(self):
        return f"{self.quantity} x {self.produit.titre}"

    def save(self, *args, **kwargs):
        if self.unit_price in (None, Decimal("0")):
            self.unit_price = self.produit.prix
        super().save(*args, **kwargs)

    @property
    def total(self):
        return self.quantity * self.unit_price


class OrderAddress(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="order_addresses")
    nom = models.CharField(max_length=150, verbose_name=_("Nom complet"))
    email = models.EmailField(verbose_name=_("Adresse e-mail"))
    telephone = models.CharField(max_length=20, verbose_name=_("Téléphone"))
    ville = models.CharField(max_length=120, verbose_name=_("Ville"))
    commune = models.CharField(max_length=120, verbose_name=_("Commune"))
    quartier = models.CharField(max_length=120, verbose_name=_("Quartier"))
    rue = models.CharField(max_length=120, verbose_name=_("Rue"))
    complement = models.CharField(max_length=255, blank=True, verbose_name=_("Complément d'adresse"))

    class Meta:
        verbose_name = _("Adresse de commande")
        verbose_name_plural = _("Adresses de commande")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.nom} - {self.ville}"


def generate_order_reference() -> str:
    return uuid.uuid4().hex[:12].upper()


class Order(TimeStampedModel):
    STATUS_PENDING = "pending"
    STATUS_CONFIRMED = "confirmed"
    STATUS_SHIPPED = "shipped"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = (
        (STATUS_PENDING, _("En attente")),
        (STATUS_CONFIRMED, _("Confirmée")),
        (STATUS_SHIPPED, _("Expédiée")),
        (STATUS_DELIVERED, _("Livrée")),
        (STATUS_CANCELLED, _("Annulée")),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    cart = models.ForeignKey(
        Cart,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    reference = models.CharField(max_length=20, unique=True, editable=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    payment_status = models.CharField(
        max_length=20,
        choices=(
            ("unpaid", _("Non payé")),
            ("pending", _("Paiement en cours")),
            ("paid", _("Payé")),
            ("failed", _("Échec")),
            ("refunded", _("Remboursé")),
        ),
        default="unpaid",
    )
    payment_provider = models.CharField(
        max_length=30,
        blank=True,
        help_text=_("Fournisseur de paiement (ex: orange_money, wave, cinetpay)"),
    )
    payment_reference = models.CharField(max_length=100, blank=True)
    shipping_address = models.ForeignKey(
        OrderAddress,
        on_delete=models.PROTECT,
        related_name="shipping_orders",
    )
    billing_address = models.ForeignKey(
        OrderAddress,
        on_delete=models.PROTECT,
        related_name="billing_orders",
    )
    subtotal_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    shipping_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    notes = models.TextField(blank=True, verbose_name=_("Instructions"))
    confirmed_at = models.DateTimeField(blank=True, null=True)
    shipped_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        verbose_name = _("Commande")
        verbose_name_plural = _("Commandes")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Commande {self.reference}"

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = generate_order_reference()
        super().save(*args, **kwargs)

    def recalculate_totals(self, save=True):
        subtotal = sum(item.total for item in self.items.all())
        self.subtotal_amount = subtotal
        self.total_amount = subtotal + self.shipping_amount
        if save:
            self.save(update_fields=["subtotal_amount", "total_amount", "updated_at"])
        return self.total_amount

    def mark_paid(self, provider_ref: str):
        self.payment_status = "paid"
        self.status = self.STATUS_CONFIRMED
        self.payment_reference = provider_ref
        self.confirmed_at = timezone.now()
        self.save(update_fields=[
            "payment_status", "status", "payment_reference", "confirmed_at", "updated_at"
        ])


class Payment(TimeStampedModel):
    PROVIDERS = (
        ("orange_money", "Orange Money"),
        ("wave", "Wave"),
        ("cinetpay", "CinetPay"),
        ("mock", "Paiement de démonstration"),
    )

    STATUSES = (
        ("created", _("Créé")),
        ("pending", _("En attente")),
        ("succeeded", _("Réussi")),
        ("failed", _("Échoué")),
        ("cancelled", _("Annulé")),
    )

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    provider = models.CharField(max_length=30, choices=PROVIDERS, default="mock")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default="XOF")
    status = models.CharField(max_length=20, choices=STATUSES, default="created")
    provider_reference = models.CharField(max_length=100, blank=True)
    return_url = models.URLField(blank=True)
    webhook_secret = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = _("Paiement")
        verbose_name_plural = _("Paiements")

    def __str__(self):
        return f"Paiement {self.order.reference} - {self.provider} - {self.status}"


class OrderItem(TimeStampedModel):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name=_("Commande"),
    )
    produit = models.ForeignKey(
        Produit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
        verbose_name=_("Produit"),
    )
    vendeur = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sold_items",
        verbose_name=_("Vendeur"),
    )
    product_title = models.CharField(max_length=255, verbose_name=_("Titre du produit"))
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
        default=Decimal("0"),
    )
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = _("Article de commande")
        verbose_name_plural = _("Articles de commande")

    def __str__(self):
        return f"{self.quantity} x {self.product_title}"

    @property
    def total(self):
        return self.quantity * self.unit_price

    def save(self, *args, **kwargs):
        if not self.product_title and self.produit:
            self.product_title = self.produit.titre
        if self.unit_price in (None, Decimal("0")) and self.produit:
            self.unit_price = self.produit.prix
        super().save(*args, **kwargs)


class Conversation(TimeStampedModel):
    participant1 = models.ForeignKey(
        User,
        related_name="conversations_initiees",
        on_delete=models.CASCADE,
        verbose_name=_("Participant 1"),
    )
    participant2 = models.ForeignKey(
        User,
        related_name="conversations_receptionnees",
        on_delete=models.CASCADE,
        verbose_name=_("Participant 2"),
    )

    class Meta:
        unique_together = ("participant1", "participant2")
        ordering = ["-updated_at", "-created_at"]
        verbose_name = _("Conversation")
        verbose_name_plural = _("Conversations")

    def __str__(self):
        return f"Conversation entre {self.participant1} et {self.participant2}"


class Message(TimeStampedModel):
    conversation = models.ForeignKey(
        Conversation,
        related_name="messages",
        on_delete=models.CASCADE,
        verbose_name=_("Conversation"),
    )
    expediteur = models.ForeignKey(
        User,
        related_name="messages_envoyes",
        on_delete=models.CASCADE,
        verbose_name=_("Expéditeur"),
    )
    contenu = models.TextField(verbose_name=_("Contenu du message"))
    lu = models.BooleanField(default=False, verbose_name=_("Lu"))

    class Meta:
        ordering = ["created_at"]
        verbose_name = _("Message")
        verbose_name_plural = _("Messages")

    def __str__(self):
        return f"Message de {self.expediteur}"


@receiver(post_save, sender=User)
def creer_profil_utilisateur(sender, instance, created, **kwargs):
    if created:
        ProfilUtilisateur.objects.get_or_create(user=instance)
        Cart.objects.get_or_create(user=instance, active=True)