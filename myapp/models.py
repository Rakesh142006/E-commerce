from django.db import models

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
    password = models.CharField(max_length=8)
    confirm_password = models.CharField(max_length=8)

    def __str__(self):
        return self.username
        