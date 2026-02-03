from django.urls import path
from rest_framework.routers import DefaultRouter 
from .views import *

router = DefaultRouter()
router.register('categories', CategoryViewset, basename='category')
router.register('products', ProductViewset, basename='product')
router.register('images', ProductImageViewset, basename='image')
router.register('orders', OrderViewset, basename='order')
router.register('comments', CommentViewset, basename='comment')

urlpatterns = router.urls + [
    path('categories/<int:pk>/products/', CategoryProductsAPIView.as_view(), name='category-products'),
    path('products/<int:pk>/comments/', ProductCommentsAPIView.as_view(), name='product-comments'),
]