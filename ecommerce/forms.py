from django import forms
from django.contrib.auth import get_user_model

from .models import (
    CartItem,
    Categorie,
    OrderAddress,
    Produit,
    ProfilUtilisateur,
    Tag,
    VendorApplication,
)


User = get_user_model()


class ProduitForm(forms.ModelForm):
    categorie = forms.ModelChoiceField(
        queryset=Categorie.objects.all().order_by("nom"),
        required=False,
        label="Catégorie",
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    nouvelle_categorie = forms.CharField(
        required=False,
        label="Nouvelle catégorie",
        help_text="Laissez vide si vous choisissez une catégorie existante.",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Créer une catégorie"}),
    )
    tags = forms.CharField(
        required=False,
        label="Tags",
        help_text="Séparez les tags par des virgules",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = Produit
        fields = [
            "titre",
            "description",
            "prix",
            "etat",
            "stock",
            "en_ligne",
            "categorie",
            "nouvelle_categorie",
            "tags",
            "image",
        ]
        widgets = {
            "titre": forms.TextInput(attrs={"class": "form-control", "placeholder": "Titre de l’article", "required": True}),
            "description": forms.Textarea(
                attrs={"class": "form-control", "rows": 4, "placeholder": "Description détaillée", "required": True}
            ),
            "prix": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Prix en Franc CFA", "min": 0, "step": "0.01", "required": True}),
            "etat": forms.Select(attrs={"class": "form-control", "required": True}),
            "stock": forms.NumberInput(attrs={"class": "form-control", "min": 1, "required": True}),
            "en_ligne": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control-file"}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        if self.user:
            profil = getattr(self.user, "profilutilisateur", None)
            if not profil or not profil.est_vendeur:
                # Ne pas désactiver les champs, mais vérifier dans clean()
                pass

        if self.instance.pk and self.instance.categorie:
            self.fields["categorie"].initial = self.instance.categorie
            self.fields["nouvelle_categorie"].initial = ""
        if self.instance.pk:
            self.fields["tags"].initial = ", ".join(self.instance.tags.values_list("nom", flat=True))

    def clean(self):
        cleaned_data = super().clean()
        if self.user:
            # Recharger le profil depuis la base de données pour s'assurer qu'il est à jour
            try:
                profil = ProfilUtilisateur.objects.get(user=self.user)
            except ProfilUtilisateur.DoesNotExist:
                profil = None
            if not profil or not profil.est_vendeur:
                raise forms.ValidationError("Seuls les vendeurs vérifiés peuvent gérer des produits.")
        return cleaned_data

    def clean_tags(self):
        data = self.cleaned_data.get("tags", "")
        tags = []
        for raw_tag in [tag.strip() for tag in data.split(",") if tag.strip()]:
            tag_obj = Tag.objects.filter(nom__iexact=raw_tag).first()
            if not tag_obj:
                tag_obj = Tag.objects.create(nom=raw_tag)
            tags.append(tag_obj)
        return tags

    def clean_categorie(self):
        # handled in save()
        return self.cleaned_data.get("categorie")

    def save(self, commit=True):
        tags = self.cleaned_data.pop("tags", [])
        categorie = self.cleaned_data.get("categorie")
        nouvelle_cat = self.cleaned_data.get("nouvelle_categorie", "").strip()

        produit = super().save(commit=False)
        
        # Définir le vendeur si l'utilisateur est fourni
        if self.user and not produit.vendeur_id:
            produit.vendeur = self.user

        if nouvelle_cat:
            categorie = Categorie.objects.filter(nom__iexact=nouvelle_cat).first() or Categorie.objects.create(
                nom=nouvelle_cat
            )
        if not categorie:
            raise forms.ValidationError("Veuillez choisir une catégorie ou en créer une nouvelle.")

        produit.categorie = categorie
        produit.statut = "publie" if produit.en_ligne else "brouillon"

        if commit:
            produit.save()
            produit.tags.set(tags)
        else:
            self._pending_tags = tags
        return produit

    def save_m2m(self):
        super().save_m2m()
        if hasattr(self, "_pending_tags"):
            self.instance.tags.set(self._pending_tags)
            del self._pending_tags


class CartAddProductForm(forms.ModelForm):
    class Meta:
        model = CartItem
        fields = ["quantity"]
        widgets = {
            "quantity": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
        }

    def __init__(self, *args, **kwargs):
        self.produit = kwargs.pop("produit", None)
        super().__init__(*args, **kwargs)
        if self.produit:
            self.fields["quantity"].max_value = self.produit.stock
            self.fields["quantity"].widget.attrs["max"] = self.produit.stock
        self.fields["quantity"].widget.attrs.setdefault("min", 1)

    def clean_quantity(self):
        quantity = self.cleaned_data.get("quantity", 1)
        if self.produit and quantity > self.produit.stock:
            raise forms.ValidationError("La quantité demandée dépasse le stock disponible.")
        return quantity


class CheckoutForm(forms.Form):
    nom = forms.CharField(max_length=150, widget=forms.TextInput(attrs={"class": "form-control"}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={"class": "form-control"}))
    telephone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={"class": "form-control"}))
    ville = forms.CharField(max_length=120, widget=forms.TextInput(attrs={"class": "form-control"}))
    commune = forms.CharField(max_length=120, widget=forms.TextInput(attrs={"class": "form-control"}))
    quartier = forms.CharField(max_length=120, widget=forms.TextInput(attrs={"class": "form-control"}))
    rue = forms.CharField(max_length=120, widget=forms.TextInput(attrs={"class": "form-control"}))
    complement = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}),
    )
    use_same_address_for_billing = forms.BooleanField(
        required=False,
        initial=True,
        label="Utiliser la même adresse pour la facturation",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )

    def create_address(self, user: User) -> OrderAddress:
        return OrderAddress.objects.create(
            user=user,
            nom=self.cleaned_data["nom"],
            email=self.cleaned_data["email"],
            telephone=self.cleaned_data["telephone"],
            ville=self.cleaned_data["ville"],
            commune=self.cleaned_data["commune"],
            quartier=self.cleaned_data["quartier"],
            rue=self.cleaned_data["rue"],
            complement=self.cleaned_data.get("complement", ""),
        )


class VendorApplicationForm(forms.ModelForm):
    class Meta:
        model = VendorApplication
        fields = ["email", "message"]
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        if self.user and self.user.email:
            self.fields["email"].initial = self.user.email

    def clean(self):
        cleaned_data = super().clean()
        if self.user:
            if VendorApplication.objects.filter(user=self.user, status__in=[
                VendorApplication.STATUS_PENDING,
                VendorApplication.STATUS_APPROVED,
            ]).exists():
                raise forms.ValidationError("Une demande est déjà en cours ou validée.")
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user:
            instance.user = self.user
        if commit:
            instance.save()
        return instance