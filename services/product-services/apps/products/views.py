from django.shortcuts import render
from rest_framework import generics, filters
from .models import Category
from .models import Product
from .serializers import ProductSerializer
from .serializers import CategorySerializer

# from .serializers import ProductDetailSerializer
from .serializers import ProductCreatedUpdateSerializer
from rest_framework.decorators import api_view
from rest_framework.response import Response


class CategoryListView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "description"]


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = "slug"


class ProductListView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category", "is_active"]
    search_fields = ["name", "description"]
    ordering_fields = ["price", "created_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()

        # filter price
        min_price = self.request.query_params.get("min_price")
        max_price = self.request.query_params.get("max_price")
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        in_stock = self.request.query_params.get("in_stock")
        if in_stock and in_stock.lower() == "true":
            queryset = queryset.filter(stock_quantity__gt=0)

        return queryset

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ProductCreatedUpdateSerializer
        return ProductSerializer


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return ProductCreatedUpdateSerializer
        return ProductSerializer


@api_view(["POST"])
def reserve_product(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
        quantity = int(request.data.get("quantity", 1))

        if product.reserve_quantity(quantity):
            return Response(
                {
                    "message": f"Reserved {quantity} units of {product.name}.",
                    "remaining_stock": product.stock_quantity,
                },
                status=200,
                success=True,
            )
        else:
            return Response(
                {
                    "error": "Insufficient stock.",
                    "available_stock": product.stock_quantity,
                },
                status=400,
                success=False,
            )
    except Product.DoesNotExist:
        return Response({"error": "Product not found."}, status=404, success=False)


@api_view(["POST"])
def release_product(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
        quantity = int(request.data.get("quantity", 1))

        product.release_quantity(quantity)
        return Response(
            {
                "message": f"Released {quantity} units of {product.name}.",
                "current_stock": product.stock_quantity,
            },
            status=200,
            success=True,
        )
    except Product.DoesNotExist:
        return Response({"error": "Product not found."}, status=404, success=False)


@api_view(["GET"])
def check_availability(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
        quantity = int(request.query_params.get("quantity", 1))

        return Response(
            {
                "product": product.name,
                "is_in_stock": product.is_in_stock,
                "available_stock": product.stock_quantity >= quantity,
                "stock_quantity": product.stock_quantity,
                "requested_quantity": quantity,
            },
            status=200,
            success=True,
        )
    except Product.DoesNotExist:
        return Response({"error": "Product not found."}, status=404, success=False)
