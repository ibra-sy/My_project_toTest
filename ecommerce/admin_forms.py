"""Formulaires pour l'interface admin personnalisée."""
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from .models import (
    Categorie,
    Tag,
    Produit,
    ProduitImage,
    Order,
    OrderAddress,
    OrderItem,
    Cart,
    CartItem,
    VendorApplication,
    ProfilUtilisateur,
    Conversation,
    Message,
    Payment,
)

User = get_user_model()


# User Forms
class AdminUserForm(UserChangeForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff', 'is_superuser']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'email': forms.EmailInput(attrs={'class': 'input input-bordered w-full'}),
            'first_name': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'last_name': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
        }


class AdminUserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'email': forms.EmailInput(attrs={'class': 'input input-bordered w-full'}),
        }


# Categorie Forms
class AdminCategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ['nom', 'slug', 'description', 'image']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'slug': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'description': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full', 'rows': 4}),
            'image': forms.FileInput(attrs={'class': 'file-input file-input-bordered w-full'}),
        }


# Tag Forms
class AdminTagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ['nom', 'slug']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'slug': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
        }


# Produit Forms
class AdminProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = [
            'titre', 'slug', 'description', 'prix', 'stock', 'etat', 'statut',
            'en_ligne', 'vendeur', 'categorie', 'tags', 'image'
        ]
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'slug': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'description': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full', 'rows': 6}),
            'prix': forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'step': '0.01'}),
            'stock': forms.NumberInput(attrs={'class': 'input input-bordered w-full'}),
            'etat': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'statut': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'en_ligne': forms.CheckboxInput(attrs={'class': 'checkbox'}),
            'vendeur': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'categorie': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'tags': forms.SelectMultiple(attrs={'class': 'select select-bordered w-full', 'size': 5}),
            'image': forms.FileInput(attrs={'class': 'file-input file-input-bordered w-full'}),
        }


# Order Forms
class AdminOrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'user', 'status', 'payment_status', 'payment_provider',
            'payment_reference', 'shipping_address', 'billing_address',
            'subtotal_amount', 'shipping_amount', 'total_amount', 'notes'
        ]
        widgets = {
            'user': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'status': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'payment_status': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'payment_provider': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'payment_reference': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'shipping_address': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'billing_address': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'subtotal_amount': forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'step': '0.01'}),
            'shipping_amount': forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'step': '0.01'}),
            'total_amount': forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full', 'rows': 3}),
        }


# OrderAddress Forms
class AdminOrderAddressForm(forms.ModelForm):
    class Meta:
        model = OrderAddress
        fields = ['nom', 'email', 'telephone', 'ville', 'commune', 'quartier', 'rue', 'complement']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'email': forms.EmailInput(attrs={'class': 'input input-bordered w-full'}),
            'telephone': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'ville': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'commune': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'quartier': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'rue': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'complement': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full', 'rows': 2}),
        }


# VendorApplication Forms
class AdminVendorApplicationForm(forms.ModelForm):
    class Meta:
        model = VendorApplication
        fields = ['user', 'email', 'message', 'status', 'notes']
        widgets = {
            'user': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'email': forms.EmailInput(attrs={'class': 'input input-bordered w-full'}),
            'message': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full', 'rows': 4}),
            'status': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'notes': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full', 'rows': 3}),
        }


# ProfilUtilisateur Forms
class AdminProfilUtilisateurForm(forms.ModelForm):
    class Meta:
        model = ProfilUtilisateur
        fields = ['user', 'role', 'telephone', 'ville', 'adresse', 'is_vendor_verified', 'vendor_since']
        widgets = {
            'user': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'role': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'telephone': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'ville': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'adresse': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'is_vendor_verified': forms.CheckboxInput(attrs={'class': 'checkbox'}),
            'vendor_since': forms.DateTimeInput(attrs={'class': 'input input-bordered w-full', 'type': 'datetime-local'}),
        }


# Cart Forms
class AdminCartForm(forms.ModelForm):
    class Meta:
        model = Cart
        fields = ['user', 'active', 'notes']
        widgets = {
            'user': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'active': forms.CheckboxInput(attrs={'class': 'checkbox'}),
            'notes': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full', 'rows': 3}),
        }


# CartItem Forms
class AdminCartItemForm(forms.ModelForm):
    class Meta:
        model = CartItem
        fields = ['cart', 'produit', 'quantity', 'unit_price']
        widgets = {
            'cart': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'produit': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'quantity': forms.NumberInput(attrs={'class': 'input input-bordered w-full'}),
            'unit_price': forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'step': '0.01'}),
        }


# ProduitImage Forms
class AdminProduitImageForm(forms.ModelForm):
    class Meta:
        model = ProduitImage
        fields = ['produit', 'image', 'legende', 'position']
        widgets = {
            'produit': forms.Select(attrs={'class': 'select select-bordered w-full'}),
            'image': forms.FileInput(attrs={'class': 'file-input file-input-bordered w-full'}),
            'legende': forms.TextInput(attrs={'class': 'input input-bordered w-full'}),
            'position': forms.NumberInput(attrs={'class': 'input input-bordered w-full'}),
        }

