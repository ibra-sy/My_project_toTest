from rest_framework import permissions, viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from ecommerce.models import Produit
from api.serializers import ProduitSerializer


class ProduitViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        Produit.objects.filter(en_ligne=True, statut=Produit.Statut.PUBLIE, stock__gt=0)
        .select_related("categorie", "vendeur")
        .prefetch_related("tags", "images")
    )
    serializer_class = ProduitSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["categorie__slug", "tags__slug", "etat"]
    search_fields = ["titre", "description", "tags__nom"]
    ordering_fields = ["prix", "created_at"]
    ordering = ["-created_at"]
