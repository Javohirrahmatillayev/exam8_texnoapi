from django.db import models
from django.contrib.auth.models import User 

# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=128)
    slug = models.SlugField(unique=True)
    
    def __str__(self):
        return self.name
    
    
class Product(models.Model):
    category = models.ForeignKey(
        Category, 
        related_name='products',
        on_delete=models.CASCADE
    )
    name = models.CharField(max_length=128)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    
class ProductIMage(models.Model):
    product = models.ForeignKey(
        Product, 
        related_name='images',
        on_delete=models.CASCADE
    )
    image = models.ImageField(upload_to='products/')
    
    def __str__(self):
        return f"Image for {self.product.name}"
    
class Order(models.Model):
    STATUS_CHOICES = (
        ('new', "New"),
        ('paid', "Paid"),
        ('shipped', "Shipped"),
    )