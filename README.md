# 🛒 LeDjassa – Plateforme e-commerce

**LeDjassa** est une application web Django complète dédiée à la vente de produits d'occasion entre particuliers en Côte d'Ivoire. La plateforme met l'accent sur la mise en relation de vendeurs vérifiés et d'acheteurs authentifiés, avec un parcours de commande complet, une messagerie interne, une gestion de stock avancée et une API REST sécurisée.

---

## 📋 Table des matières

- [Fonctionnalités détaillées](#-fonctionnalités-détaillées)
- [Stack technique](#-stack-technique)
- [Installation complète](#-installation-complète)
- [Configuration](#-configuration)
- [Premier démarrage](#-premier-démarrage)
- [Structure du projet](#-structure-du-projet)
- [URLs principales](#-urls-principales)
- [Comptes de test](#-comptes-de-test)
- [Guide d'utilisation](#-guide-dutilisation)
- [API REST](#-api-rest)
- [Administration](#-administration)
- [Dépannage](#-dépannage)

---

## 🚀 Fonctionnalités détaillées

### 👥 Gestion des utilisateurs

#### Visiteurs & Acheteurs
- **Inscription** : Création de compte avec email et mot de passe
- **Connexion/Déconnexion** : Authentification sécurisée
- **Profil utilisateur** : Gestion du profil (nom, téléphone, ville, adresse)
- **Demande de vendeur** : Formulaire pour devenir vendeur (nécessite validation admin)

#### Vendeurs vérifiés
- **Vérification par l'admin** : Les demandes de vendeur sont approuvées via l'interface admin
- **Tableau de bord vendeur** : Page « Mes produits » pour gérer ses annonces
- **Publication de produits** : Formulaire complet (titre, description, prix, état, stock, catégorie, tags, image)
- **Gestion des produits** : Ajout, modification, suppression de produits
- **Statut des produits** : Brouillon, Publié, Vendu, Archivé
- **Visibilité** : Contrôle de la publication en ligne (en_ligne)

### 🛍️ Catalogue & recherche

#### Liste des produits
- **Affichage paginé** : 12 produits par page
- **Filtres** :
  - Par catégorie (slug)
  - Par tag (slug)
  - Recherche textuelle (titre, description, tags)
- **Tri** : Par défaut, tri par date de création (plus récents en premier)
- **Stock zéro** : Les produits sans stock ne sont pas affichés aux visiteurs (mais restent visibles en admin)
- **Statut vendu** : Les produits vendus (stock=0) sont automatiquement masqués

#### Fiche produit détaillée
- **Informations complètes** : Titre, description, prix, état, stock, vendeur, catégorie
- **Tags** : Affichage des tags associés
- **Images** : Image principale + images supplémentaires
- **Bouton « Ajouter au panier »** : Formulaire avec sélection de quantité (max = stock disponible)
- **Bouton « Modifier l'annonce »** : Visible uniquement pour le vendeur propriétaire
- **Lien « Message au vendeur »** : Démarre une conversation avec le vendeur

### 🛒 Panier & commandes

#### Panier
- **Persistance** : Panier stocké en base de données (modèle `Cart` et `CartItem`)
- **Gestion** : Ajout, modification de quantité, suppression d'articles
- **Calcul automatique** : Sous-totaux et total général
- **Un panier actif par utilisateur** : Contrainte unique_active_cart_per_user

#### Checkout
- **Formulaire d'adresse** : Informations complètes (nom, email, téléphone, ville, commune, quartier, rue, complément)
- **Adresse de livraison et facturation** : Option pour utiliser la même adresse
- **Résumé de commande** : Détails des articles, quantités, prix unitaires, totaux
- **Validation** : Vérification du stock disponible avant création de commande

#### Traitement des commandes
- **Création atomique** : Transaction sécurisée avec `select_for_update()` pour éviter les races
- **Gestion du stock** : Décrément atomique avec `F('stock') - quantity`
- **Statut automatique** : Passage à "Vendu" si stock atteint 0
- **Masquage automatique** : Les produits à stock 0 ne sont plus visibles en boutique
- **Emails de confirmation** : Envoi à l'acheteur et au vendeur (si SMTP configuré)
- **Référence unique** : Chaque commande a une référence unique générée

#### Historique
- **Page « Mes commandes »** : Liste de toutes les commandes de l'utilisateur
- **Page de confirmation** : Détails complets d'une commande (référence, dates, statut, adresses, articles)

### 💳 Paiement

#### Paiement simulé (mock)
- **Page de paiement** : Interface ressemblant à un vrai gateway
- **Simulation** : Pas d'intégration réelle, juste une interface de démonstration
- **Confirmation** : Après paiement, redirection vers la page de confirmation
- **Statut de paiement** : Enregistré dans le modèle `Payment`

> **Note** : Le projet supporte l'intégration de vrais gateways (CinetPay, Orange Money, Wave) via les variables d'environnement, mais par défaut utilise un mock.

### 💬 Messagerie interne

#### Conversations
- **Démarrage** : Depuis la fiche produit, bouton « Message au vendeur »
- **Liste des conversations** : Page d'accueil de la messagerie
- **Affichage** : Fil de messages avec horodatage, triés chronologiquement
- **Bilatéral** : Conversations entre deux utilisateurs uniquement

#### Messages
- **Envoi** : Formulaire d'envoi de message
- **Réception** : Messages reçus visibles dans la conversation
- **Horodatage** : Date et heure de chaque message

### 👨‍💼 Administration

#### Interface admin Django personnalisée
- **Thème moderne** : Interface admin stylisée avec thème sombre
- **Gestion complète** :
  - Produits (avec images inline)
  - Commandes (avec items inline)
  - Catégories et Tags
  - Utilisateurs et Profils
  - Applications vendeurs
  - Conversations et Messages
  - Paniers

#### Validations admin
- **Demandes vendeur** : Approbation/rejet des demandes de vendeur
- **Statut des produits** : Modification manuelle si nécessaire
- **Gestion des commandes** : Suivi et modification des statuts

### 🔌 API REST

#### Endpoints
- **Liste des produits** : `GET /api/produits/`
- **Détail produit** : `GET /api/produits/{id}/`
- **Filtrage** : Par catégorie, tag, recherche
- **Tri** : Par date, prix, etc.
- **Pagination** : Support de la pagination standard

#### Authentification
- **Token Authentication** : Utilisation de tokens Django REST Framework
- **Documentation** : Swagger UI (`/swagger/`) et ReDoc (`/redoc/`)

---

## 🧰 Stack technique

### Backend
- **Django 5.2** : Framework web Python
- **Django REST Framework 3.16.0** : API REST
- **Pillow 11.1.0** : Traitement d'images
- **python-dotenv 1.0.1** : Gestion des variables d'environnement
- **django-filter 24.3** : Filtrage avancé pour l'API

### Base de données
- **SQLite** : Par défaut (développement)
- **PostgreSQL** : Compatible (changer `DATABASES` dans `settings.py`)

### Frontend
- **Templates Django** : Moteur de template Django
- **Bootstrap** : Framework CSS (via les assets statiques)
- **JavaScript vanilla** : Pour les interactions dynamiques
- **CSS personnalisé** : Styles additionnels pour les formulaires et l'admin

### Services externes
- **SMTP** : Pour l'envoi d'emails (Gmail, etc.)
- **Picsum Photos** : Pour les images de démo (via `seed_demo`)

---

## ⚙️ Installation complète

### Prérequis

- **Python 3.8+** : Vérifier avec `python --version`
- **pip** : Gestionnaire de paquets Python
- **git** : Pour cloner le dépôt (optionnel)

### Étapes d'installation

#### 1. Cloner le dépôt (ou extraire l'archive)

```bash
# Option 1 : Via Git
git clone https://github.com/ibra-sy/LeDjassa_django.git
cd LeDjassa_django

# Option 2 : Extraire l'archive ZIP
# Décompresser l'archive et ouvrir le terminal dans le dossier
cd LeDjassa_final_django_project-main
```

#### 2. Créer un environnement virtuel

```bash
# Windows
python -m venv env
env\Scripts\activate

# Linux/Mac
python3 -m venv env
source env/bin/activate
```

> 💡 **Note** : L'environnement virtuel doit être activé pour toutes les commandes suivantes. Vous devriez voir `(env)` dans votre terminal.

#### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

#### 4. Créer le fichier `.env`

Créer un fichier `.env` à la racine du projet (même niveau que `manage.py`) :

```env
# Développement
DJANGO_DEBUG=true
DJANGO_SECRET_KEY=votre-secret-key-super-securisee-ici-changez-moi
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# Email (optionnel pour le développement)
# Si non renseigné, les emails seront affichés dans la console
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=true
EMAIL_HOST_USER=votre_email@gmail.com
EMAIL_HOST_PASSWORD=mot_de_passe_application_gmail

# Paiement (optionnel, mock par défaut)
DEFAULT_PAYMENT_PROVIDER=mock
# CINETPAY_API_KEY=votre_cle_api
# CINETPAY_SITE_ID=votre_site_id
```

> ⚠️ **Important** :
> - `DJANGO_SECRET_KEY` : Générer une clé unique (voir [Générer une clé secrète](#générer-une-clé-secrète))
> - Pour Gmail : Utiliser un [mot de passe d'application](https://support.google.com/accounts/answer/185833) et non votre mot de passe normal
> - Les champs email sont optionnels : sans configuration, les emails s'affichent dans la console Django

#### 5. Appliquer les migrations

```bash
python manage.py migrate
```

> ✅ **Résultat attendu** : Création des tables dans la base de données SQLite (`db.sqlite3`)

#### 6. Créer un superutilisateur (admin)

```bash
python manage.py createsuperuser
```

Suivre les instructions pour définir :
- Username (ex: `admin`)
- Email (ex: `admin@ledjassa.local`)
- Password (ex: `admin1234`)

#### 7. Charger les données de démo (⚠️ **OBLIGATOIRE** pour voir des produits et pouvoir commander)

**Option A : Script automatique (recommandé)**

**Windows :**
```bash
setup_demo.bat
```

**Linux/Mac :**
```bash
chmod +x setup_demo.sh
./setup_demo.sh
```

**Option B : Commandes manuelles**

```bash
python manage.py migrate
python manage.py seed_demo --reset
```

> ✅ **Résultat attendu** :
> - 3 catégories (Vêtements, Téléphones, Meubles)
> - 5 tags (premium, bon-etat, neuf, rare, promo)
> - 1 vendeur vérifié : `vendor1` / `vendor1234`
> - 1 acheteur : `buyer1` / `buyer1234`
> - 3 produits publiés avec images téléchargées automatiquement
> 
> 💡 **Note importante** : Sans cette étape, le site sera vide (pas de produits). Les données de démo sont nécessaires pour tester le site et passer des commandes.

#### 8. Lancer le serveur de développement

```bash
python manage.py runserver
```

> ✅ **Résultat attendu** : 
> - Le serveur démarre sur `http://127.0.0.1:8000/`
> - Ouvrir le navigateur et accéder à cette URL

---

## 🔧 Configuration

### Générer une clé secrète

```python
# Dans un shell Python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

Copier la clé générée dans `.env` :

```env
DJANGO_SECRET_KEY=la-cle-generee-ici
```

### Configuration email Gmail

1. Aller dans [Google Account Security](https://myaccount.google.com/security)
2. Activer l'authentification à deux facteurs (si ce n'est pas déjà fait)
3. Générer un [mot de passe d'application](https://support.google.com/accounts/answer/185833)
4. Utiliser ce mot de passe dans `.env` :

```env
EMAIL_HOST_USER=votre_email@gmail.com
EMAIL_HOST_PASSWORD=mot_de_passe_application_genere
```

### Variables d'environnement complètes

```env
# Django
DJANGO_DEBUG=true
DJANGO_SECRET_KEY=changez-moi-en-production
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=true
EMAIL_HOST_USER=votre_email@gmail.com
EMAIL_HOST_PASSWORD=mot_de_passe_application

# Paiement
DEFAULT_PAYMENT_PROVIDER=mock
# CINETPAY_API_KEY=
# CINETPAY_SITE_ID=
# CINETPAY_NOTIFY_TOKEN=
```

---

## 🎯 Premier démarrage

### Checklist de vérification

- [ ] Environnement virtuel activé (`(env)` visible dans le terminal)
- [ ] Dépendances installées (`pip install -r requirements.txt`)
- [ ] Fichier `.env` créé et configuré
- [ ] Migrations appliquées (`python manage.py migrate`)
- [ ] Superutilisateur créé (`python manage.py createsuperuser`)
- [ ] Données de démo chargées (`python manage.py seed_demo --reset`)
- [ ] Serveur lancé (`python manage.py runserver`)

### Tester l'installation

1. **Accueil** : `http://127.0.0.1:8000/` → Page d'accueil
2. **Boutique** : `http://127.0.0.1:8000/ecommerce/list/` → Liste des produits
3. **Admin** : `http://127.0.0.1:8000/admin/` → Interface admin (connexion requise)
4. **API** : `http://127.0.0.1:8000/api/produits/` → Liste des produits en JSON
5. **Swagger** : `http://127.0.0.1:8000/swagger/` → Documentation API

---

## 🗂️ Structure du projet

```
LeDjassa_final_django_project-main/
│
├── api/                          # Application API REST
│   ├── __init__.py
│   ├── admin.py                  # Configuration admin API
│   ├── apps.py
│   ├── models.py                 # Pas de modèles (utilise ecommerce)
│   ├── serializers.py            # Sérialiseurs DRF
│   ├── urls.py                   # Routes API
│   ├── views.py                  # ViewSets API
│   └── migrations/
│       └── __init__.py
│
├── ecommerce/                     # Application e-commerce principale
│   ├── __init__.py
│   ├── admin.py                  # Configuration admin e-commerce
│   ├── apps.py
│   ├── forms.py                  # Formulaires (Produit, Checkout, etc.)
│   ├── models.py                 # Modèles (Produit, Order, Cart, etc.)
│   ├── signals.py                # Signaux Django (création profil, etc.)
│   ├── urls.py                   # Routes e-commerce
│   ├── views.py                  # Vues (product_list, checkout, etc.)
│   ├── migrations/               # Migrations de la base de données
│   │   ├── __init__.py
│   │   └── *.py                  # Fichiers de migration
│   ├── management/
│   │   └── commands/
│   │       ├── __init__.py
│   │       └── seed_demo.py      # Commande pour charger des données de démo
│   ├── templatetags/
│   │   ├── __init__.py
│   │   └── form_filters.py       # Filtres de template personnalisés
│   └── tests.py
│
├── pages/                         # Application pages marketing
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py                 # Modèles pages (si nécessaire)
│   ├── urls.py                   # Routes pages (accueil, contact, etc.)
│   ├── views.py                  # Vues pages (index, about, contact, auth)
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── *.py
│   └── tests.py
│
├── django_SYLLA/                  # Configuration principale Django
│   ├── __init__.py
│   ├── asgi.py                   # ASGI config
│   ├── settings.py               # Paramètres Django
│   ├── urls.py                   # URLs racine
│   └── wsgi.py                   # WSGI config
│
├── templates/                     # Templates HTML
│   ├── base.html                 # Template de base
│   ├── index.html                # Page d'accueil
│   ├── main.html
│   ├── admin/
│   │   ├── base_site.html        # Override admin base
│   │   └── login.html            # Override admin login
│   ├── ecommerce/
│   │   ├── product_list.html    # Liste des produits
│   │   ├── single-product.html   # Fiche produit
│   │   ├── cart.html             # Panier
│   │   ├── checkout.html         # Checkout
│   │   ├── confirmation.html     # Confirmation de commande
│   │   ├── mes_achats.html       # Historique des commandes
│   │   ├── mes_produits.html     # Gestion produits vendeur
│   │   ├── ajouter_produit.html  # Formulaire produit
│   │   ├── payment_mock.html     # Page paiement simulé
│   │   ├── messagerie_accueil.html
│   │   └── afficher_conversation.html
│   └── pages/
│       ├── about.html
│       ├── contact.html
│       ├── devenir_vendeur.html
│       └── *.html
│
├── static/                        # Assets statiques
│   ├── css/
│   │   ├── admin_custom.css      # Styles admin personnalisés
│   │   ├── forms_custom.css      # Styles formulaires
│   │   └── *.css                 # Autres CSS (Bootstrap, etc.)
│   ├── js/
│   │   └── *.js                  # Scripts JavaScript
│   ├── img/                      # Images
│   └── fonts/                    # Polices
│
├── media/                         # Fichiers uploadés (créé automatiquement)
│   └── produits/                 # Images des produits
│
├── manage.py                     # Script de gestion Django
├── requirements.txt              # Dépendances Python
├── db.sqlite3                    # Base de données SQLite (créée automatiquement)
├── .env                          # Variables d'environnement (à créer)
└── README.md                     # Ce fichier
```

---

## 🔗 URLs principales

### Pages publiques

| URL | Description | Accessible |
|-----|-------------|------------|
| `/` | Page d'accueil | Tous |
| `/about/` | À propos | Tous |
| `/contact/` | Contact | Tous |
| `/login/` | Connexion | Tous |
| `/register/` | Inscription | Tous |
| `/logout/` | Déconnexion | Connectés |

### E-commerce

| URL | Description | Accessible |
|-----|-------------|------------|
| `/ecommerce/list/` | Liste des produits | Tous |
| `/ecommerce/produit/<id>/` | Fiche produit | Tous |
| `/ecommerce/panier/` | Panier | Connectés |
| `/ecommerce/panier/ajouter/<id>/` | Ajouter au panier | Connectés |
| `/ecommerce/panier/supprimer/<id>/` | Supprimer du panier | Connectés |
| `/ecommerce/checkout/` | Checkout | Connectés |
| `/ecommerce/confirmation/<ref>/` | Confirmation commande | Connectés (propriétaire) |
| `/ecommerce/mes-commandes/` | Historique commandes | Connectés |

### Vendeurs

| URL | Description | Accessible |
|-----|-------------|------------|
| `/ecommerce/devenir-vendeur/` | Demande vendeur | Connectés |
| `/ecommerce/mes-produits/` | Mes produits | Vendeurs |
| `/ecommerce/ajouter-produit/` | Ajouter produit | Vendeurs |
| `/ecommerce/modifier-produit/<id>/` | Modifier produit | Vendeurs (propriétaire) |
| `/ecommerce/supprimer-produit/<id>/` | Supprimer produit | Vendeurs (propriétaire) |

### Messagerie

| URL | Description | Accessible |
|-----|-------------|------------|
| `/ecommerce/messages/` | Accueil messagerie | Connectés |
| `/ecommerce/messages/conversation/<id>/` | Conversation | Connectés (participant) |
| `/ecommerce/messages/demarrer/<user_id>/` | Démarrer conversation | Connectés |

### Paiement

| URL | Description | Accessible |
|-----|-------------|------------|
| `/ecommerce/paiement/<provider>/initier/<ref>/` | Initier paiement | Connectés (propriétaire) |
| `/ecommerce/paiement/retour/<ref>/` | Retour paiement | Connectés (propriétaire) |

### API

| URL | Description | Accessible |
|-----|-------------|------------|
| `/api/produits/` | Liste produits (JSON) | Tous |
| `/api/produits/<id>/` | Détail produit (JSON) | Tous |
| `/swagger/` | Documentation Swagger | Tous |
| `/redoc/` | Documentation ReDoc | Tous |
| `/api/token/` | Obtenir token auth | POST |

### Administration

| URL | Description | Accessible |
|-----|-------------|------------|
| `/admin/` | Interface admin | Admins |
| `/admin/ecommerce/produit/` | Gestion produits | Admins |
| `/admin/ecommerce/order/` | Gestion commandes | Admins |
| `/admin/ecommerce/profilutilisateur/` | Gestion profils | Admins |

---

## 👤 Comptes de test

### Après `seed_demo --reset`

#### Vendeur vérifié
- **Username** : `vendor1`
- **Password** : `vendor1234`
- **Email** : `vendor1@example.com`
- **Statut** : Vendeur vérifié, peut publier des produits

#### Acheteur
- **Username** : `buyer1`
- **Password** : `buyer1234`
- **Email** : `buyer1@example.com`
- **Statut** : Utilisateur standard, peut acheter

#### Superutilisateur (à créer manuellement)
```bash
python manage.py createsuperuser
```
- **Username** : `admin` (ou autre)
- **Password** : `admin1234` (ou autre)
- **Statut** : Accès admin complet

---

## 📖 Guide d'utilisation

### Scénario 1 : Devenir vendeur et publier un produit

> ⚠️ **Important** : Assurez-vous d'avoir chargé les données de démo avec `python manage.py seed_demo --reset` ou `setup_demo.bat` / `setup_demo.sh` avant de commencer.

1. **S'inscrire** : Aller sur `/register/` et créer un compte
2. **Se connecter** : Aller sur `/login/`
3. **Demander le statut vendeur** : Aller sur `/ecommerce/devenir-vendeur/` et remplir le formulaire
4. **Se connecter en admin** : `/admin/` → Accepter la demande (dans « Applications vendeurs »)
5. **Se déconnecter et reconnecter** : Pour actualiser le statut vendeur
6. **Publier un produit** : Aller sur `/ecommerce/ajouter-produit/` et remplir le formulaire
7. **Voir le produit** : Aller sur `/ecommerce/list/` → Le produit apparaît dans la liste

### Scénario 2 : Acheter un produit

> ⚠️ **Important** : Assurez-vous d'avoir chargé les données de démo avec `python manage.py seed_demo --reset` ou `setup_demo.bat` / `setup_demo.sh` avant de commencer.

1. **Se connecter** : Utiliser `buyer1` / `buyer1234`
2. **Parcourir** : Aller sur `/ecommerce/list/` → Filtrer, rechercher
3. **Voir les détails** : Cliquer sur un produit → `/ecommerce/produit/<id>/`
4. **Ajouter au panier** : Sélectionner une quantité → Cliquer « Ajouter au panier »
5. **Voir le panier** : Aller sur `/ecommerce/panier/`
6. **Passer commande** : Cliquer « Procéder au checkout » → Remplir l'adresse → Valider
7. **Payer** : Sur la page de paiement mock → Cliquer « Payer maintenant »
8. **Confirmation** : Voir la page de confirmation avec la référence de commande

### Scénario 3 : Gérer son stock

1. **Voir ses produits** : Vendeur → `/ecommerce/mes-produits/`
2. **Modifier le stock** : Cliquer « Modifier » → Changer « Stock disponible » → Sauvegarder
3. **Vérifier** : Aller sur `/ecommerce/list/` → Si stock=0, le produit n'apparaît plus (mais reste visible en admin)

### Scénario 4 : Messagerie

1. **Voir un produit** : Aller sur `/ecommerce/produit/<id>/`
2. **Contacter le vendeur** : Cliquer « Message au vendeur »
3. **Envoyer un message** : Remplir le formulaire → Envoyer
4. **Voir les conversations** : Aller sur `/ecommerce/messages/`
5. **Répondre** : Ouvrir une conversation → Envoyer une réponse

---

## 🔌 API REST

### Endpoints disponibles

#### Liste des produits
```http
GET /api/produits/
```

**Paramètres de requête :**
- `categorie__slug` : Filtrer par catégorie (ex: `?categorie__slug=vetements`)
- `tags__slug` : Filtrer par tag (ex: `?tags__slug=premium`)
- `search` : Recherche textuelle (ex: `?search=iphone`)
- `ordering` : Tri (ex: `?ordering=-prix` pour trier par prix décroissant)

**Exemple :**
```bash
curl http://127.0.0.1:8000/api/produits/?search=iphone
```

#### Détail d'un produit
```http
GET /api/produits/{id}/
```

**Exemple :**
```bash
curl http://127.0.0.1:8000/api/produits/1/
```

### Authentification API

#### Obtenir un token
```http
POST /api/token/
Content-Type: application/json

{
  "username": "buyer1",
  "password": "buyer1234"
}
```

**Réponse :**
```json
{
  "token": "08f1350f28684d1012cac5dc2911d9942f397981"
}
```

#### Utiliser le token
```http
GET /api/produits/
Authorization: Token 08f1350f28684d1012cac5dc2911d9942f397981
```

### Documentation interactive

- **Swagger UI** : `http://127.0.0.1:8000/swagger/`
- **ReDoc** : `http://127.0.0.1:8000/redoc/`

---

## 👨‍💼 Administration

### Accéder à l'admin

1. Aller sur `http://127.0.0.1:8000/admin/`
2. Se connecter avec les identifiants du superutilisateur
3. Interface personnalisée avec thème sombre

### Gérer les demandes de vendeur

1. Aller dans **E-commerce** → **Applications vendeurs**
2. Cliquer sur une demande
3. Changer le **Statut** à « Approuvée »
4. Sauvegarder
5. L'utilisateur devient vendeur vérifié

### Gérer les produits

1. Aller dans **E-commerce** → **Produits**
2. Voir la liste, filtrer, rechercher
3. Cliquer sur un produit pour modifier :
   - Statut (Brouillon, Publié, Vendu, Archivé)
   - Visibilité (en_ligne)
   - Stock

### Gérer les commandes

1. Aller dans **E-commerce** → **Commandes**
2. Voir toutes les commandes avec leurs détails
3. Modifier le statut si nécessaire

---

## 🐛 Dépannage

### Erreur : `ModuleNotFoundError: No module named 'dotenv'`

**Solution :**
```bash
pip install -r requirements.txt
```

### Erreur : `sqlite3.OperationalError: no such table: ecommerce_produit`

**Solution :**
```bash
# Supprimer la base de données existante
rm db.sqlite3  # Linux/Mac
del db.sqlite3  # Windows

# Supprimer les migrations (sauf __init__.py)
# Dans ecommerce/migrations/, pages/migrations/, api/migrations/

# Recréer les migrations
python manage.py makemigrations
python manage.py migrate
```

### Erreur : Les images ne se chargent pas

**Vérifier :**
1. Le dossier `media/` existe à la racine
2. Dans `settings.py` : `MEDIA_ROOT` et `MEDIA_URL` sont corrects
3. Dans `urls.py` : La route media est configurée

**Solution :**
```bash
# Créer le dossier media
mkdir media
python manage.py collectstatic
```

### Erreur : Les emails ne partent pas

**Vérifier :**
1. Le fichier `.env` existe et contient les credentials email
2. Pour Gmail : Utiliser un mot de passe d'application, pas le mot de passe normal
3. Vérifier les logs Django (console) pour voir les erreurs SMTP

**Solution temporaire :**
Si pas de configuration email, Django utilise le backend console par défaut → les emails s'affichent dans la console.

### Erreur : `TemplateSyntaxError` dans les templates

**Solution :**
1. Vérifier que tous les templates sont bien encodés en UTF-8
2. Vérifier les balises Django dans les templates
3. Vérifier que les variables passées dans le contexte existent

### Erreur : Les produits ne s'affichent pas

**Vérifier :**
1. Le statut est « Publié » (`statut=Produit.Statut.PUBLIE`)
2. La visibilité est activée (`en_ligne=True`)
3. Le stock est > 0 (`stock__gt=0`)

**Solution :**
```bash
# Vérifier dans le shell Django
python manage.py shell

>>> from ecommerce.models import Produit
>>> Produit.objects.filter(en_ligne=True, statut='publie', stock__gt=0).count()
```

### Erreur : Le panier est vide après redirection

**Vérifier :**
1. L'utilisateur est bien connecté
2. Le modèle `Cart` est correctement lié à l'utilisateur
3. Les migrations sont appliquées

**Solution :**
```bash
python manage.py migrate
```

### Erreur : Les selects ne s'affichent pas correctement

**Solution :**
1. Vérifier que `forms_custom.css` est chargé
2. Vider le cache du navigateur (Ctrl+F5)
3. Vérifier qu'aucun plugin JavaScript (niceSelect, etc.) ne perturbe les selects natifs

---

## ✅ Checklist de vérification finale

Avant de considérer le projet comme fonctionnel, vérifier :

- [ ] La page d'accueil s'affiche (`/`)
- [ ] La liste des produits s'affiche (`/ecommerce/list/`)
- [ ] On peut se connecter avec `buyer1` / `buyer1234`
- [ ] On peut ajouter un produit au panier
- [ ] Le panier affiche les articles
- [ ] On peut passer commande (checkout)
- [ ] Le paiement mock fonctionne
- [ ] La confirmation de commande s'affiche
- [ ] On peut se connecter avec `vendor1` / `vendor1234`
- [ ] Un vendeur peut ajouter un produit (`/ecommerce/ajouter-produit/`)
- [ ] Les produits ajoutés apparaissent dans la liste
- [ ] L'admin est accessible (`/admin/`)
- [ ] L'API fonctionne (`/api/produits/`)
- [ ] Swagger fonctionne (`/swagger/`)

---

## 📚 Ressources supplémentaires

### Documentation Django

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Django Admin Customization](https://docs.djangoproject.com/en/stable/ref/contrib/admin/)

### Support

Pour toute question ou problème :
- **Email** : scheickna.sylla@iit.ci
- **GitHub** : https://github.com/ibra-sy

---

## 👤 Auteur

**Sylla Scheickna Ibrahim** – Développeur full-stack / Étudiant IIT

- 📧 scheickna.sylla@iit.ci
- 🔗 https://github.com/ibra-sy

---

## 📄 Licence

Ce projet est fourni à des fins éducatives et de démonstration.

---

> « C'est Abidjan qui gagne ! 🇨🇮 »