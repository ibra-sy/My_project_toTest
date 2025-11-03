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
    
    # Admin Dashboard
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Admin CRUD - Users
    path('admin/users/', views.admin_user_list, name='admin_user_list'),
    path('admin/users/<int:user_id>/', views.admin_user_detail, name='admin_user_detail'),
    path('admin/users/create/', views.admin_user_create, name='admin_user_create'),
    path('admin/users/<int:user_id>/update/', views.admin_user_update, name='admin_user_update'),
    path('admin/users/<int:user_id>/delete/', views.admin_user_delete, name='admin_user_delete'),
    
    # Admin CRUD - Categories
    path('admin/categories/', views.admin_categorie_list, name='admin_categorie_list'),
    path('admin/categories/<int:categorie_id>/', views.admin_categorie_detail, name='admin_categorie_detail'),
    path('admin/categories/create/', views.admin_categorie_create, name='admin_categorie_create'),
    path('admin/categories/<int:categorie_id>/update/', views.admin_categorie_update, name='admin_categorie_update'),
    path('admin/categories/<int:categorie_id>/delete/', views.admin_categorie_delete, name='admin_categorie_delete'),
    
    # Admin CRUD - Tags
    path('admin/tags/', views.admin_tag_list, name='admin_tag_list'),
    path('admin/tags/<int:tag_id>/', views.admin_tag_detail, name='admin_tag_detail'),
    path('admin/tags/create/', views.admin_tag_create, name='admin_tag_create'),
    path('admin/tags/<int:tag_id>/update/', views.admin_tag_update, name='admin_tag_update'),
    path('admin/tags/<int:tag_id>/delete/', views.admin_tag_delete, name='admin_tag_delete'),
    
    # Admin CRUD - Products
    path('admin/products/', views.admin_produit_list, name='admin_produit_list'),
    path('admin/products/<int:produit_id>/', views.admin_produit_detail, name='admin_produit_detail'),
    path('admin/products/create/', views.admin_produit_create, name='admin_produit_create'),
    path('admin/products/<int:produit_id>/update/', views.admin_produit_update, name='admin_produit_update'),
    path('admin/products/<int:produit_id>/delete/', views.admin_produit_delete, name='admin_produit_delete'),
    
    # Admin CRUD - Orders
    path('admin/orders/', views.admin_order_list, name='admin_order_list'),
    path('admin/orders/<int:order_id>/', views.admin_order_detail, name='admin_order_detail'),
    path('admin/orders/<int:order_id>/update/', views.admin_order_update, name='admin_order_update'),
    path('admin/orders/<int:order_id>/delete/', views.admin_order_delete, name='admin_order_delete'),
    
    # Admin CRUD - Vendor Applications
    path('admin/vendor-applications/', views.admin_vendor_application_list, name='admin_vendor_application_list'),
    path('admin/vendor-applications/<int:app_id>/', views.admin_vendor_application_detail, name='admin_vendor_application_detail'),
    path('admin/vendor-applications/<int:app_id>/update/', views.admin_vendor_application_update, name='admin_vendor_application_update'),
    path('admin/vendor-applications/<int:app_id>/delete/', views.admin_vendor_application_delete, name='admin_vendor_application_delete'),
    
    # Admin CRUD - Profils
    path('admin/profils/', views.admin_profil_list, name='admin_profil_list'),
    path('admin/profils/<int:profil_id>/', views.admin_profil_detail, name='admin_profil_detail'),
    path('admin/profils/<int:profil_id>/update/', views.admin_profil_update, name='admin_profil_update'),
    
    # Admin CRUD - Carts
    path('admin/carts/', views.admin_cart_list, name='admin_cart_list'),
    path('admin/carts/<int:cart_id>/', views.admin_cart_detail, name='admin_cart_detail'),
    path('admin/carts/<int:cart_id>/delete/', views.admin_cart_delete, name='admin_cart_delete'),
]
