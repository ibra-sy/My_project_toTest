# 🛒 LeDjassa – Plateforme e-commerce

**LeDjassa** est une application web Django complète dédiée à la vente de produits d'occasion entre particuliers en Côte d'Ivoire. La plateforme permet aux vendeurs vérifiés de publier des produits et aux acheteurs de parcourir, ajouter au panier et passer commande.

---

## 🚀 Installation Rapide

### Prérequis
- **Python 3.8+**
- **pip**
- **Git** (optionnel)

### Étapes d'installation

#### 1. Cloner ou extraire le projet
```bash
# Si vous avez le dossier ZIP, extrayez-le
cd LeDjassa_final_django_project-main
```

#### 2. Créer et activer l'environnement virtuel
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

#### 4. Créer le fichier `.env`
Créez un fichier `.env` à la racine du projet (même niveau que `manage.py`) :

```env
DJANGO_DEBUG=true
DJANGO_SECRET_KEY=votre-secret-key-super-securisee-ici-changez-moi
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# Email (optionnel - pour le développement, les emails s'affichent dans la console)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=true
EMAIL_HOST_USER=votre_email@gmail.com
EMAIL_HOST_PASSWORD=mot_de_passe_application_gmail

# Paiement (optionnel, mock par défaut)
DEFAULT_PAYMENT_PROVIDER=mock
```

> 💡 **Générer une clé secrète** : `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`

#### 5. Appliquer les migrations
```bash
python manage.py migrate
```

#### 6. Créer un superutilisateur (admin)
```bash
python manage.py createsuperuser
```

#### 7. Charger les données de démo ⚠️ **OBLIGATOIRE**
```bash
python manage.py seed_demo --reset
```

Cette commande crée :
- 3 catégories (Vêtements, Téléphones, Meubles)
- 5 tags (premium, bon-etat, neuf, rare, promo)
- 1 vendeur vérifié : `vendor1` / `vendor1234`
- 1 acheteur : `buyer1` / `buyer1234`
- 3 produits publiés avec images

#### 8. Lancer le serveur
```bash
python manage.py runserver
```

Ouvrez votre navigateur sur : **http://127.0.0.1:8000/**

---

## 📋 Fonctionnalités Principales

### 👥 Pour les Visiteurs/Acheteurs
- **Parcourir les produits** : Liste avec filtres (catégorie, tag, recherche)
- **Voir les détails** : Fiche produit complète
- **Panier** : Ajouter, modifier, supprimer des articles
- **Commande** : Checkout avec gestion d'adresses
- **Paiement simulé** : Interface de paiement mock
- **Historique** : Voir toutes ses commandes
- **Messagerie** : Contacter les vendeurs

### 🏪 Pour les Vendeurs
- **Devenir vendeur** : Formulaire de demande (nécessite validation admin)
- **Publier des produits** : Ajout avec images, catégories, tags, stock
- **Gérer ses produits** : Modifier, supprimer, voir ses annonces
- **Statut automatique** : Produits masqués quand stock = 0

### 👨‍💼 Pour l'Administrateur
- **Admin Django** : Interface admin personnalisée à `/admin/`
- **Dashboard personnalisé** : Interface pro avec DaisyUI à `/ecommerce/admin-dashboard/`
- **CRUD complet** : Gestion de tous les modèles (users, produits, commandes, etc.)
- **Valider les vendeurs** : Approuver les demandes de vendeur
- **Gérer les commandes** : Suivi et modification des statuts

---

## 🔗 URLs Principales

| URL | Description | Accessible |
|-----|-------------|------------|
| `/` | Page d'accueil | Tous |
| `/ecommerce/list/` | Liste des produits | Tous |
| `/ecommerce/produit/<id>/` | Fiche produit | Tous |
| `/ecommerce/panier/` | Panier | Connectés |
| `/ecommerce/checkout/` | Checkout | Connectés |
| `/ecommerce/mes-commandes/` | Historique commandes | Connectés |
| `/ecommerce/devenir-vendeur/` | Demande vendeur | Connectés |
| `/ecommerce/mes-produits/` | Mes produits | Vendeurs |
| `/ecommerce/ajouter-produit/` | Ajouter produit | Vendeurs |
| `/ecommerce/admin-dashboard/` | Dashboard admin | Superuser |
| `/admin/` | Admin Django | Superuser |
| `/api/produits/` | API REST | Tous |
| `/swagger/` | Documentation API | Tous |

---

## 👤 Comptes de Test

Après avoir exécuté `python manage.py seed_demo --reset` :

### Vendeur vérifié
- **Username** : `vendor1`
- **Password** : `vendor1234`
- **Accès** : Peut publier des produits

### Acheteur
- **Username** : `buyer1`
- **Password** : `buyer1234`
- **Accès** : Peut acheter des produits

### Superutilisateur (à créer)
```bash
python manage.py createsuperuser
```
- **Accès** : Admin complet + Dashboard personnalisé

---

## 🎯 Guide d'Utilisation Rapide

### Scénario 1 : Acheter un produit
1. Se connecter avec `buyer1` / `buyer1234`
2. Aller sur `/ecommerce/list/`
3. Cliquer sur un produit → Voir les détails
4. Ajouter au panier → Aller au panier
5. Procéder au checkout → Remplir l'adresse
6. Payer (mock) → Confirmation de commande

### Scénario 2 : Devenir vendeur et publier
1. S'inscrire ou se connecter
2. Aller sur `/ecommerce/devenir-vendeur/` → Remplir le formulaire
3. Se connecter en admin → Approuver la demande
4. Se reconnecter → Aller sur `/ecommerce/ajouter-produit/`
5. Publier un produit → Il apparaît dans la liste

### Scénario 3 : Gérer en tant qu'admin
1. Se connecter en superuser
2. Aller sur `/ecommerce/admin-dashboard/` → Voir les statistiques
3. Gérer les utilisateurs, produits, commandes via le dashboard
4. Ou utiliser `/admin/` pour l'interface Django classique

---

## 🔧 Configuration

### Variables d'environnement (`.env`)

```env
# Django
DJANGO_DEBUG=true
DJANGO_SECRET_KEY=changez-moi-en-production
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000

# Email (optionnel)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=true
EMAIL_HOST_USER=votre_email@gmail.com
EMAIL_HOST_PASSWORD=mot_de_passe_application

# Paiement
DEFAULT_PAYMENT_PROVIDER=mock
```

### Configuration Gmail
1. Activer l'authentification à deux facteurs
2. Générer un [mot de passe d'application](https://support.google.com/accounts/answer/185833)
3. Utiliser ce mot de passe dans `.env`

---

## 🐛 Dépannage

### Erreur : `ModuleNotFoundError: No module named 'dotenv'`
```bash
pip install -r requirements.txt
```

### Erreur : `sqlite3.OperationalError: no such table`
```bash
# Supprimer db.sqlite3 et les migrations (sauf __init__.py)
# Puis :
python manage.py makemigrations
python manage.py migrate
```

### Erreur : Les produits ne s'affichent pas
```bash
# Vérifier que les données de démo sont chargées
python manage.py seed_demo --reset
```

### Erreur : Les images ne se chargent pas
```bash
# Vérifier que le dossier media/ existe
mkdir media
python manage.py collectstatic
```

---

## 📚 Structure du Projet

```
LeDjassa_final_django_project-main/
├── ecommerce/          # Application e-commerce principale
│   ├── models.py       # Modèles (Produit, Order, Cart, etc.)
│   ├── views.py        # Vues (product_list, checkout, admin, etc.)
│   ├── forms.py        # Formulaires (Produit, Checkout, etc.)
│   ├── urls.py         # Routes e-commerce
│   └── management/commands/seed_demo.py  # Données de démo
├── pages/              # Application pages (accueil, contact, etc.)
├── api/                # API REST
├── templates/          # Templates HTML
├── static/             # Assets statiques (CSS, JS, images)
├── media/              # Fichiers uploadés (produits, etc.)
├── django_SYLLA/      # Configuration Django
├── manage.py           # Script de gestion Django
├── requirements.txt    # Dépendances Python
├── .env                # Variables d'environnement (à créer)
└── README.md           # Ce fichier
```

---

## ✅ Checklist de Démarrage

Avant de démarrer, vérifiez :

- [ ] Python 3.8+ installé
- [ ] Environnement virtuel créé et activé
- [ ] Dépendances installées (`pip install -r requirements.txt`)
- [ ] Fichier `.env` créé et configuré
- [ ] Migrations appliquées (`python manage.py migrate`)
- [ ] Superutilisateur créé (`python manage.py createsuperuser`)
- [ ] Données de démo chargées (`python manage.py seed_demo --reset`)
- [ ] Serveur lancé (`python manage.py runserver`)

---

## 🔌 API REST

L'API REST est disponible avec documentation interactive :

- **Swagger UI** : http://127.0.0.1:8000/swagger/
- **ReDoc** : http://127.0.0.1:8000/redoc/
- **Endpoints** : http://127.0.0.1:8000/api/produits/

---

## 📝 Notes Importantes

1. **Données de démo** : Exécutez `python manage.py seed_demo --reset` pour avoir des produits et pouvoir tester le site.

2. **Stock** : Quand le stock d'un produit atteint 0, il est automatiquement masqué du site public mais reste visible en admin.

3. **Vendeurs** : Les utilisateurs doivent faire une demande et être approuvés par l'admin avant de pouvoir publier des produits.

4. **Paiement** : Le système utilise un paiement simulé (mock) par défaut. L'intégration de vrais gateways (CinetPay, Orange Money, Wave) est possible via les variables d'environnement.

5. **Fichiers de tests** : Les fichiers `tests_*.py` sont dans `.gitignore` et ne seront pas poussés sur GitHub.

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
