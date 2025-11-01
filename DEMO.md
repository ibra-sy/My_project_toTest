# 🌱 Guide des données de démo

Ce fichier explique comment utiliser les données de démo incluses dans le projet LeDjassa.

---

## 📍 Où se trouve la partie démo ?

La partie démo se trouve dans : **`ecommerce/management/commands/seed_demo.py`**

Cette commande Django crée automatiquement :
- ✅ 3 catégories (Vêtements, Téléphones, Meubles)
- ✅ 5 tags (premium, bon-etat, neuf, rare, promo)
- ✅ 1 vendeur vérifié (`vendor1` / `vendor1234`)
- ✅ 1 acheteur (`buyer1` / `buyer1234`)
- ✅ 3 produits publiés avec images

---

## 🚀 Comment charger les données de démo ?

### Option 1 : Script automatique (recommandé)

**Windows :**
```bash
setup_demo.bat
```

**Linux/Mac :**
```bash
chmod +x setup_demo.sh
./setup_demo.sh
```

Ces scripts exécutent automatiquement :
1. Les migrations (`python manage.py migrate`)
2. Le chargement des données de démo (`python manage.py seed_demo --reset`)

### Option 2 : Commandes manuelles

```bash
# 1. Appliquer les migrations
python manage.py migrate

# 2. Charger les données de démo
python manage.py seed_demo --reset
```

---

## 📦 Que contient la commande `seed_demo` ?

### Catégories créées

1. **Vêtements** : Articles vestimentaires d'occasion
2. **Téléphones** : Mobiles et accessoires
3. **Meubles** : Meubles et décoration

### Tags créés

- `premium`
- `bon-etat`
- `neuf`
- `rare`
- `promo`

### Utilisateurs créés

#### Vendeur vérifié
- **Username** : `vendor1`
- **Password** : `vendor1234`
- **Email** : `vendor1@example.com`
- **Statut** : Vendeur vérifié (peut publier des produits)

#### Acheteur
- **Username** : `buyer1`
- **Password** : `buyer1234`
- **Email** : `buyer1@example.com`
- **Statut** : Utilisateur standard (peut acheter)

### Produits créés

1. **Chemise wax ivoirienne**
   - Prix : 8 000 FCFA
   - Stock : 5
   - État : Très bon état
   - Catégorie : Vêtements
   - Tags : premium, bon-etat

2. **iPhone 11 d'occasion**
   - Prix : 120 000 FCFA
   - Stock : 3
   - État : Bon état
   - Catégorie : Téléphones
   - Tags : promo

3. **Table basse moderne**
   - Prix : 35 000 FCFA
   - Stock : 2
   - État : Très bon état
   - Catégorie : Meubles
   - Tags : rare

> 💡 **Note** : Les images sont téléchargées automatiquement depuis `picsum.photos` et sauvegardées dans `media/produits/couvertures/`.

---

## ✅ Vérifier que les données sont chargées

### Vérifier via l'interface web

1. **Lancer le serveur** :
   ```bash
   python manage.py runserver
   ```

2. **Ouvrir** : `http://127.0.0.1:8000/ecommerce/list/`

3. **Résultat attendu** : Vous devriez voir 3 produits affichés

### Vérifier via la base de données

```bash
python manage.py shell
```

```python
>>> from ecommerce.models import Produit, Categorie, Tag
>>> from django.contrib.auth import get_user_model
>>> User = get_user_model()

>>> Produit.objects.count()  # Devrait retourner 3
>>> Categorie.objects.count()  # Devrait retourner 3
>>> Tag.objects.count()  # Devrait retourner 5
>>> User.objects.filter(username='vendor1').exists()  # Devrait retourner True
>>> User.objects.filter(username='buyer1').exists()  # Devrait retourner True
```

---

## 🔄 Réinitialiser les données de démo

Pour supprimer et recréer les données de démo :

```bash
python manage.py seed_demo --reset
```

⚠️ **Attention** : Cette commande supprime tous les produits, catégories et tags existants avant de créer les données de démo.

---

## 📝 Tester le parcours complet

Une fois les données de démo chargées, vous pouvez tester :

### 1. Parcourir les produits
- Aller sur `/ecommerce/list/`
- Filtrer par catégorie ou tag
- Rechercher un produit

### 2. Voir les détails d'un produit
- Cliquer sur un produit
- Voir les images, description, prix, stock

### 3. Acheter un produit (en tant qu'acheteur)
- Se connecter avec `buyer1` / `buyer1234`
- Ajouter un produit au panier
- Passer au checkout
- Remplir l'adresse
- Payer (paiement mock)
- Voir la confirmation de commande

### 4. Gérer les produits (en tant que vendeur)
- Se connecter avec `vendor1` / `vendor1234`
- Aller sur `/ecommerce/mes-produits/`
- Voir les 3 produits créés
- Modifier ou supprimer un produit
- Ajouter un nouveau produit

---

## 🛠️ Personnaliser les données de démo

Pour modifier les données de démo (ajouter plus de produits, changer les prix, etc.) :

1. Ouvrir `ecommerce/management/commands/seed_demo.py`

2. Modifier les listes :
   - `categories` : Pour ajouter/modifier des catégories
   - `tag_names` : Pour ajouter/modifier des tags
   - `produits_spec` : Pour ajouter/modifier des produits

3. Sauvegarder et exécuter :
   ```bash
   python manage.py seed_demo --reset
   ```

---

## ❓ FAQ

### Q : Pourquoi je ne vois pas de produits sur le site ?
**R :** Les données de démo n'ont pas été chargées. Exécutez `python manage.py seed_demo --reset`.

### Q : Les images ne se chargent pas
**R :** Vérifiez votre connexion Internet. Les images sont téléchargées depuis `picsum.photos`. Si le téléchargement échoue, les produits seront créés sans images.

### Q : Je veux supprimer les données de démo
**R :** 
```bash
python manage.py shell
```
```python
>>> from ecommerce.models import Produit, Categorie, Tag
>>> Produit.objects.all().delete()
>>> Categorie.objects.all().delete()
>>> Tag.objects.all().delete()
```

### Q : Je veux créer mes propres données
**R :** Utilisez l'interface admin (`/admin/`) ou créez vos propres produits via le formulaire d'ajout de produit (si vous êtes vendeur).

---

## 📚 Ressources

- **Commande seed_demo** : `ecommerce/management/commands/seed_demo.py`
- **Scripts de setup** : `setup_demo.bat` (Windows) ou `setup_demo.sh` (Linux/Mac)
- **Documentation Django** : [Management Commands](https://docs.djangoproject.com/en/stable/howto/custom-management-commands/)

---

**Bon test ! 🚀**

