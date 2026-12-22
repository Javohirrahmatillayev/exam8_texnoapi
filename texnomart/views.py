from django.db import transaction
from django.db.models import F
from django.shortcuts import render
from rest_framework import mixins
from rest_framework.exceptions import ValidationError
from rest_framework.viewsets import GenericViewSet, ModelViewSet
from .models import *
from .serializers import *
from rest_framework.permissions import IsAdminUser, AllowAny, IsAuthenticated
from .permissions import IsOwnerOrAdmin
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
    
    
class OrderViewset(mixins.CreateModelMixin, mixins.RetrieveModelMixin,
                   mixins.ListModelMixin, GenericViewSet):
    # Tahrirlash va o'chirish yo'q: aks holda ombor hisobi buziladi.
    # Statusni admin panelda admin o'zgartiradi.
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(user = self.request.user)
    
    def perform_create(self, serializer):
        ids = {product.id for product in serializer.validated_data['products']}

        # Yo buyurtma ham, ombor ham o'zgaradi, yo hech biri.
        with transaction.atomic():
            products = list(Product.objects.select_for_update().filter(id__in=ids).order_by('id'))
            sold_out = [product.name for product in products if product.quantity < 1]
            if sold_out:
                raise ValidationError({'products': [f"Omborda qolmagan: {', '.join(sold_out)}"]})

            # Narx va statusni mijoz emas, server belgilaydi.
            serializer.save(
                user=self.request.user,
                status='new',
                total_price=sum(product.price for product in products),
            )
            Product.objects.filter(id__in=ids).update(quantity=F('quantity') - 1)
    
class CommentViewset(ModelViewSet):
    serializer_class = CommentSerializer
    
    def get_queryset(self):
        return Comment.objects.select_related('user', 'product').all()
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsOwnerOrAdmin()]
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
