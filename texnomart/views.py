from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from .models import *
from .serializers import *
from rest_framework.permissions import IsAdminUser, AllowAny, IsAuthenticated
from rest_framework.generics import ListAPIView
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator

# Create your views here.

class CategoryViewset(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [AllowAny()]
    
    
class ProductViewset(ModelViewSet):
    serializer_class = ProductSerializer
    
    def get_queryset(self):
        return Product.objects.select_related('category')
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [AllowAny()]
    
    
class ProductImageViewset(ModelViewSet):
    serializer_class = ProductImageSerializer
    queryset = ProductIMage.objects.select_related('product')
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [AllowAny()]
    
    
class OrderViewset(ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(user = self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user = self.request.user)
        for product in Order.products.all():
            product.quantity -= 1
            product.save()
    
class CommentViewset(ModelViewSet):
    serializer_class = CommentSerializer
    
    def get_queryset(self):
        return Comment.objects.select_related('user', 'product').all()
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]
        return [AllowAny()]
    
    def perform_create(self, serializer):
        serializer.save(user = self.request.user)
        

@method_decorator(cache_page(60*5), name='dispatch')
class CategoryProductsAPIView(ListAPIView):
    serializer_class = ProductSerializer
    
    def get_queryset(self):
        return Product.objects.filter(
            category_id = self.kwargs['pk']
        ).select_related('category')
        
        
@method_decorator(cache_page(60*5), name='dispatch')
class ProductCommentsAPIView(ListAPIView):
    serializer_class = CommentSerializer
    
    def get_queryset(self):
        return Comment.objects.filter(
            product_id = self.kwargs['pk']
        ).select_related('user')
