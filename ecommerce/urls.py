# ecommerce/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('list/', views.product_list, name='product_list'),
    path('produit/<int:product_id>/', views.single_product, name='single_product'),

    path('mes-produits/', views.mes_produits, name='mes_produits'),
    path('ajouter-produit/', views.ajouter_produit, name='ajouter_produit'),
    path('modifier-produit/<int:produit_id>/', views.modifier_produit, name='modifier_produit'),
    path('supprimer-produit/<int:produit_id>/', views.supprimer_produit, name='supprimer_produit'),

    path('devenir-vendeur/', views.devenir_vendeur, name='devenir_vendeur'),

    path('panier/', views.cart_detail, name='cart_detail'),
    path('panier/ajouter/<int:product_id>/', views.cart_add, name='cart_add'),
    path('panier/supprimer/<int:item_id>/', views.cart_remove, name='cart_remove'),

    path('checkout/', views.checkout, name='checkout'),
    path('confirmation/<str:reference>/', views.order_confirmation, name='order_confirmation'),
    path('mes-commandes/', views.mes_commandes, name='mes_commandes'),

    # Paiements
    path('paiement/<str:provider>/initier/<str:reference>/', views.payment_start, name='payment_start'),
    path('paiement/retour/<str:reference>/', views.payment_return, name='payment_return'),
    path('paiement/webhook/<str:provider>/', views.payment_webhook, name='payment_webhook'),

    path('messages/', views.messagerie_accueil, name='messagerie_accueil'),
    path('messages/conversation/<int:conversation_id>/', views.afficher_conversation, name='afficher_conversation'),
    path('messages/demarrer/<int:user_id>/', views.demarrer_conversation, name='demarrer_conversation'),
]
