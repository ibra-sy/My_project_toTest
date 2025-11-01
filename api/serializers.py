from rest_framework import serializers

from ecommerce.models import Categorie, Produit, ProduitImage, Tag


class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = ["id", "nom", "slug"]


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "nom", "slug"]


class ProduitImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProduitImage
        fields = ["id", "image", "legende", "position"]


class ProduitSerializer(serializers.ModelSerializer):
    categorie = CategorieSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    images = ProduitImageSerializer(many=True, read_only=True)
    vendeur = serializers.SerializerMethodField()

    class Meta:
        model = Produit
        fields = [
            "id",
            "titre",
            "slug",
            "description",
            "prix",
            "stock",
            "etat",
            "statut",
            "en_ligne",
            "categorie",
            "tags",
            "image",
            "images",
            "published_at",
            "vendeur",
        ]

    def get_vendeur(self, obj):
        return {
            "id": obj.vendeur_id,
            "username": obj.vendeur.username,
        }