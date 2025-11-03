from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils.text import slugify
from django.core.files.base import ContentFile

from ecommerce.models import (
    Categorie,
    Tag,
    Produit,
    ProfilUtilisateur,
)

import requests


class Command(BaseCommand):
    help = "Seed de données démo: catégories, tags, vendeur, acheteur, produits publiés."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Supprime les produits/tags/catégories avant d'insérer les données",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()

        if options.get("reset"):
            self.stdout.write(self.style.WARNING("Suppression des données existantes…"))
            Produit.objects.all().delete()
            Tag.objects.all().delete()
            Categorie.objects.all().delete()
            # Note: Les utilisateurs et profils ne sont pas supprimés pour préserver les comptes

        # Catégories
        categories = [
            ("Vêtements", "Articles vestimentaires d'occasion"),
            ("Téléphones", "Mobiles et accessoires"),
            ("Meubles", "Meubles et décoration"),
        ]
        cat_objs = []
        for nom, desc in categories:
            cat, _ = Categorie.objects.get_or_create(
                nom=nom,
                defaults={"slug": slugify(nom), "description": desc},
            )
            cat_objs.append(cat)

        # Tags
        tag_names = ["premium", "bon-etat", "neuf", "rare", "promo"]
        tag_objs = []
        for nom in tag_names:
            tag, _ = Tag.objects.get_or_create(nom=nom, defaults={"slug": slugify(nom)})
            tag_objs.append(tag)

        # Comptes utilisateurs
        # Vendeur vérifié
        vendeur, created = User.objects.get_or_create(
            username="vendor1",
            defaults={"email": "vendor1@example.com"},
        )
        if created:
            vendeur.set_password("vendor1234")
            vendeur.save()
        profil_v, _ = ProfilUtilisateur.objects.get_or_create(user=vendeur)
        profil_v.role = ProfilUtilisateur.Roles.VENDEUR
        profil_v.is_vendor_verified = True
        profil_v.save()

        # Acheteur
        acheteur, created = User.objects.get_or_create(
            username="buyer1",
            defaults={"email": "buyer1@example.com"},
        )
        if created:
            acheteur.set_password("buyer1234")
            acheteur.save()
        ProfilUtilisateur.objects.get_or_create(user=acheteur)

        # Produits (publiés, visibles, avec stock)
        produits_spec = [
            {
                "titre": "Chemise wax ivoirienne",
                "description": "Chemise traditionnelle en wax, taille M, très bon état.",
                "prix": 8000,
                "stock": 5,
                "etat": Produit.Etat.TRES_BON,
                "categorie": cat_objs[0],
                "tags": ["premium", "bon-etat"],
                "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTEXCVaAQd3R2Bzjh0dpxRjdadVJ_Lw9ww5RA&s",
            },
            {
                "titre": "iPhone 11 d'occasion",
                "description": "64 Go, batterie 85%, quelques micro-rayures.",
                "prix": 120000,
                "stock": 3,
                "etat": Produit.Etat.BON,
                "categorie": cat_objs[1],
                "tags": ["promo"],
                "image_url": "https://www.negoce.ci/8603-large_default/iphone-11-128gb.jpg",
            },
            {
                "titre": "Table basse moderne",
                "description": "Table basse en bois massif, style minimaliste.",
                "prix": 35000,
                "stock": 2,
                "etat": Produit.Etat.TRES_BON,
                "categorie": cat_objs[2],
                "tags": ["rare"],
                "image_url": "https://img.aosomcdn.com/thumbnail/100/n0/product/2024/09/24/X8Zfa71922339d2b5.jpg",
            },
        ]

        created_count = 0
        updated_count = 0
        for spec in produits_spec:
            produit, created = Produit.objects.get_or_create(
                titre=spec["titre"],
                vendeur=vendeur,
                defaults={
                    "description": spec["description"],
                    "prix": spec["prix"],
                    "stock": spec["stock"],
                    "etat": spec["etat"],
                    "categorie": spec["categorie"],
                    "en_ligne": True,
                    "statut": Produit.Statut.PUBLIE,
                },
            )
            if created:
                created_count += 1
            else:
                # Mettre à jour les produits existants
                produit.description = spec["description"]
                produit.prix = spec["prix"]
                produit.stock = spec["stock"]
                produit.etat = spec["etat"]
                produit.categorie = spec["categorie"]
                produit.en_ligne = True
                produit.statut = Produit.Statut.PUBLIE
                produit.save()
                updated_count += 1
            
            # Associer tags
            assoc = []
            for tname in spec.get("tags", []):
                t = next((t for t in tag_objs if t.nom == tname), None)
                if t:
                    assoc.append(t)
            if assoc:
                produit.tags.set(assoc)

            # Télécharger et associer une image distante (forcer le téléchargement si image_url fournie)
            if spec.get("image_url"):
                try:
                    # Headers pour contourner les blocages de certains sites
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                        'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
                        'Accept-Language': 'fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7',
                        'Referer': 'https://www.google.com/',
                    }
                    resp = requests.get(spec["image_url"], timeout=15, headers=headers)
                    resp.raise_for_status()
                    # Vérifier que c'est bien une image
                    content_type = resp.headers.get('content-type', '')
                    if not content_type.startswith('image/'):
                        raise ValueError(f"URL ne retourne pas une image (content-type: {content_type})")
                    filename = f"{slugify(produit.titre)}.jpg"
                    # Supprimer l'ancienne image si elle existe
                    if produit.image:
                        produit.image.delete(save=False)
                    # Sauvegarder la nouvelle image
                    produit.image.save(filename, ContentFile(resp.content), save=True)
                    self.stdout.write(self.style.SUCCESS(f"Image telechargee pour '{produit.titre}'"))
                except Exception as exc:
                    self.stdout.write(self.style.WARNING(f"Image non chargee pour '{produit.titre}': {exc}"))

        self.stdout.write(self.style.SUCCESS(
            f"Seed terminé: {created_count} produit(s) créés, {updated_count} produit(s) mis à jour. "
            f"Vendeur 'vendor1' (mdp: vendor1234), acheteur 'buyer1' (mdp: buyer1234)."
        ))
