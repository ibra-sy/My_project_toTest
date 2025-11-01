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
                "image_url": "https://picsum.photos/seed/wax-shirt/800/600",
            },
            {
                "titre": "iPhone 11 d'occasion",
                "description": "64 Go, batterie 85%, quelques micro-rayures.",
                "prix": 120000,
                "stock": 3,
                "etat": Produit.Etat.BON,
                "categorie": cat_objs[1],
                "tags": ["promo"],
                "image_url": "https://picsum.photos/seed/iphone-11/800/600",
            },
            {
                "titre": "Table basse moderne",
                "description": "Table basse en bois massif, style minimaliste.",
                "prix": 35000,
                "stock": 2,
                "etat": Produit.Etat.TRES_BON,
                "categorie": cat_objs[2],
                "tags": ["rare"],
                "image_url": "https://picsum.photos/seed/coffee-table/800/600",
            },
        ]

        created_count = 0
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
            # Associer tags
            assoc = []
            for tname in spec.get("tags", []):
                t = next((t for t in tag_objs if t.nom == tname), None)
                if t:
                    assoc.append(t)
            if assoc:
                produit.tags.set(assoc)

            # Télécharger et associer une image distante si pas déjà présente
            if not produit.image and spec.get("image_url"):
                try:
                    resp = requests.get(spec["image_url"], timeout=15)
                    resp.raise_for_status()
                    filename = f"{slugify(produit.titre)}.jpg"
                    produit.image.save(filename, ContentFile(resp.content), save=True)
                except Exception as exc:
                    self.stdout.write(self.style.WARNING(f"Image non chargée pour '{produit.titre}': {exc}"))

        self.stdout.write(self.style.SUCCESS(
            f"Seed terminé: {created_count} produit(s) créés, vendeur 'vendor1' (mdp: vendor1234), acheteur 'buyer1' (mdp: buyer1234)."
        ))
