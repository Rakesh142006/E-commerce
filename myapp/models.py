from django.db import models
import uuid
from datetime import timedelta
from django.utils import timezone
# Create your models here.

class color_filter(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class Departments(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class Size(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name
    

class Product(models.Model):

    department = models.ForeignKey(Departments, on_delete=models.CASCADE,blank=True,null=True)
    cf = models.ForeignKey(color_filter, on_delete=models.CASCADE,blank=True,null=True)
    size_filter = models.ForeignKey(Size, on_delete=models.CASCADE,blank=True,null=True)
    name = models.CharField(max_length=100)
    price = models.IntegerField()
    image = models.ImageField(upload_to='products/')
    description = models.TextField()
    quantity = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    




class register(models.Model):
    username = models.CharField(max_length=100)
    email = models.EmailField()
    password = models.CharField(max_length=255) 
    confirm_password = models.CharField(max_length=255) 


    profile_image = models.ImageField(upload_to='profile/', default='profile/default.png')
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    
    
    def __str__(self):
        return self.username
        


class Cart(models.Model):
    department = models.ForeignKey(Departments, on_delete=models.CASCADE,blank=True,null=True)
    pid = models.ForeignKey(Product,on_delete=models.CASCADE,blank=True,null=True)
    user = models.ForeignKey(register ,on_delete=models.CASCADE,blank=True,null=True)

    quantity = models.PositiveIntegerField(default=1)
    total_price = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
     
    def __str__(self):
        return self.user.username


class wish_list(models.Model):
    user = models.ForeignKey(register, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"



class Order(models.Model):
    user = models.ForeignKey(register, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    address = models.TextField()
    city = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.first_name
    


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    
    def __str__(self):
        return f"{self.order.id} - {self.product.name}"
    

class PasswordResetToken(models.Model):
    user = models.ForeignKey(register, on_delete=models.CASCADE)
    token = models.UUIDField(default=uuid.uuid4, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
       return self.created_at < timezone.now() - timedelta(minutes=15)