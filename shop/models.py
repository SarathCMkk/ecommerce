from django.db import models

# Create your models here.
class Category(models.Model):
    name=models.CharField(max_length=100)
    description=models.TextField()
    image=models.ImageField(upload_to='categories')
    banner_image=models.ImageField(upload_to='categories/banners', null=True, blank=True)
    def __str__(self):
        return self.name

class Product(models.Model):
    name=models.CharField(max_length=100)
    description=models.TextField()
    image=models.ImageField(upload_to='products')
    price=models.IntegerField()
    stock=models.IntegerField()
    available=models.BooleanField(default=True)

    category=models.ForeignKey(Category,on_delete=models.CASCADE,related_name='products')

    created=models.DateTimeField(auto_now_add=True)
    updated=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name