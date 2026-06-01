from django.shortcuts import render, redirect
# from django.contrib.auth.models import User
# from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
import re
from .models import *
# Create your views here.


def index(request):      
    if 'email' in request.session:
        uid=register.objects.get(email=request.session['email'])  
        data = Departments.objects.all()
        products = Product.objects.all()
    

        context={
            "uid":uid,
            'data':data,
            'products':products,
        }
        return render(request,'index.html',context)
    else:
        return redirect('login')


def register_page(request):
    if request.method == "POST":

        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        context = {
            "username": username,
            "email": email,
        }

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return render(request, 'register.html', context)

        elif register.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, 'register.html', context)

        elif register.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return render(request, 'register.html', context)

        elif len(password) < 8:
            messages.error(request, "Password must be at least 8 characters")
            return render(request, 'register.html', context)

        elif not re.search(r"[A-Z]", password):
            messages.error(request, "Password must contain one uppercase letter")
            return render(request, 'register.html', context)

        elif not re.search(r"[a-z]", password):
            messages.error(request, "Password must contain one lowercase letter")
            return render(request, 'register.html', context)

        elif not re.search(r"[0-9]", password):
            messages.error(request, "Password must contain one number")
            return render(request, 'register.html', context)

        elif not re.search(r"[!@#$%^&*()_+=]", password):
            messages.error(request, "Password must contain one special character")
            return render(request, 'register.html', context)

        register.objects.create(
            username=username,
            email=email,
            password=password,
            confirm_password=confirm_password
        )

        messages.success(request, "Account created successfully")
        return redirect('login')

    return render(request, 'register.html')

# LOGIN
def login_page(request):

    if request.method == "POST":

        username = request.POST['username']
        password = request.POST['password']

        context = {
            "username": username
        }

        # CHECK EMPTY

        if username == "" or password == "":
            messages.error(request, "All fields are required")
            return render(request, 'login.html', context)

        # AUTHENTICATE USER

        user = register.objects.filter(
            username=username,
            password=password
        ).first()

        # LOGIN SUCCESS
        if user:
            request.session['email'] = user.email
            request.session['username'] = user.username

            messages.success(request, "Login Successful")
            return redirect('index')
        else:
            messages.error(request, "Invalid Username or Password")
            return render(request, 'login.html', context)

    return render(request, 'login.html')


# LOGOUT
def logout_page(request):
    request.session.flush()
    return redirect('login')

def blog(request):
    data = Departments.objects.all()
    return render(request, 'blog.html',{'data':data})


def blog_details(request):
    data = Departments.objects.all()
    return render(request, 'blog-details.html',{'data':data})


def checkout(request):
    data = Departments.objects.all()
    return render(request, 'checkout.html',{'data':data})


def contact(request):
    data = Departments.objects.all()
    return render(request, 'contact.html',{'data':data})


def main(request):
    return render(request, 'main.html')


def shop_details(request):
    data = Departments.objects.all()
    return render(request, 'shop-details.html',{'data':data})


def detail(request,id):
    products = Product.objects.all()
    pid = Product.objects.get(id=id)
    context={
        "products":products,
        "pid":pid,
    }

    return render(request,'shop-details.html',context)

# def shop_grid(request):
#     data = Departments.objects.all()
#     pid=Product.objects.all()
#     category_id = request.GET.get('category')
#     cf = color_filter.objects.all()
#     pr_size=Size.objects.all()

#     if category_id :
#         pid = Product.objects.filter(department_id = category_id)
#     else:
#         pid = Product.objects.all()

#     contaxt={
#         "data":data,
#         "pid":pid,
#         "category_id":category_id,
#         "cf":cf,
#         "pr_size":pr_size,
#     }
#     return render(request, 'shop-grid.html',contaxt)
def shop_grid(request):
    if 'email' in request.session:
        uid=register.objects.get(email=request.session['email'])      
        data = Departments.objects.all()
        products = Product.objects.all()
        cf = color_filter.objects.all()
        size = Size.objects.all()

        min_price = request.GET.get('min_price')
        max_price = request.GET.get('max_price')

        category_id = request.GET.get('category')

        if category_id:
            products = products.filter(department_id=category_id)


            # PRICE FILTER
        if min_price and max_price:

            products = products.filter(
                price__gte=min_price[1:],
                price__lte=max_price[1:]
            )

        context = {
            "data": data,
            "products": products,
            "cf": cf,
            "size": size,
            "category_id": category_id,
            "min_price":min_price,
            "max_price":max_price,
        }

        return render(request, "shop-grid.html", context)
    else:
        return render(request,'login.html')



def color_filter_view(request):
    data = Departments.objects.all()
    products = Product.objects.all()
    cf = color_filter.objects.all()
    size = Size.objects.all()

    color_id = request.GET.getlist('color')

    col_fil = []

    if color_id:
        col_fil.append(color_id)

        products = products.filter(
            cf_id__in=color_id
        )

    context = {
        "data": data,
        "products": products,
        "cf": cf,
        "size": size,
        "color_id": color_id,
        "col_fil": col_fil,
    }

    return render(request, "shop-grid.html", context)

def size_filter_view(request):
    data = Departments.objects.all()
    products = Product.objects.all()
    cf = color_filter.objects.all()
    size = Size.objects.all()

    size_id = request.GET.getlist('size')

    size_fil = []

    if size_id:
        size_fil.append(size_id)

        products = products.filter(
            size_filter_id__in=size_id
        )

    context = {
        "data": data,
        "products": products,
        "cf": cf,
        "size": size,
        "size_id": size_id,
        "size_fil": size_fil,
    }

    return render(request, "shop-grid.html", context)

    
def shoping_cart(request):
    data = Departments.objects.all()
    return render(request, 'shoping-cart.html',{'data':data})

