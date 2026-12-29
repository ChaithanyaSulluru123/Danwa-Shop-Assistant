
from rest_framework import viewsets, filters
from rest_framework.permissions import AllowAny

from .models import Shop
from .serializers import ShopSerializer


class ShopViewSet(viewsets.ModelViewSet):

    queryset = Shop.objects.all()
    serializer_class = ShopSerializer
    permission_classes = [AllowAny]

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = ['name']
    ordering_fields = ['distance', 'rating', 'name']
    ordering = ['distance']
