from rest_framework import generics
from rest_framework.permissions import SAFE_METHODS, AllowAny

from news_app.models import Category
from news_app.permissions import IsChiefEditor
from news_app.serializers import CategorySerializer


class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = None

    def get_permissions(self):
        return [AllowAny()] if self.request.method in SAFE_METHODS else [IsChiefEditor()]
