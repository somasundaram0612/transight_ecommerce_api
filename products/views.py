import requests

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from django.core.cache import cache

from .models import Product, Category
from .serializers import ProductSerializer


from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics

class FetchProductsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return self.post(request)

    def post(self, request):
        url = "https://fakestoreapi.com/products"
        response = requests.get(url)

        if response.status_code != 200:
            return Response({"error": "Failed to fetch data"}, status=500)

        data = response.json()
        created_count = 0

        for item in data:
            category_obj, _ = Category.objects.get_or_create(
                name=item["category"]
            )

            product, created = Product.objects.get_or_create(
                title=item["title"],
                defaults={
                    "price": item["price"],
                    "description": item["description"],
                    "category": category_obj,
                    "image": item["image"],
                    "rate": item["rating"]["rate"],
                    "count": item["rating"]["count"],
                }
            )

            if created:
                created_count += 1

        cache.delete("all_products")

        return Response({
            "message": f"{created_count} products added successfully"
        })


class ProductListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        cache_key = "all_products"

        data = cache.get(cache_key)

        if not data:
            products = Product.objects.all()
            serializer = ProductSerializer(products, many=True)
            data = serializer.data

            cache.set(cache_key, data, timeout=300)

        return Response(data)


class ProductFilterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        category = request.data.get("category")
        min_price = request.data.get("min_price")
        max_price = request.data.get("max_price")

        queryset = Product.objects.all()

        if category:
            queryset = queryset.filter(category__name=category)

        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        serializer = ProductSerializer(queryset, many=True)

        return Response(serializer.data)
    


class ProductList(generics.ListAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {
        'category__name': ['exact'],
        'price': ['gte', 'lte'],
        'title': ['icontains'],
    }
