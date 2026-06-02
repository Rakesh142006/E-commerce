from django.shortcuts import render, redirect
# from django.contrib.auth.models import User
# from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
import re
from .models import *
from django.core.paginator import Paginator
# Create your views here.

def google_success(request):
    request.session['email'] = request.user.email
    request.session['username'] = request.user.username
    return redirect('index')

def index(request): 
    print(request.session.items())     
    if 'email' in request.session:
        uid=register.objects.filter(email=request.session['email']).first()  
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

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password') 

        un = register.objects.filter(username=username)
        em= register.objects.filter(email=email)

        if confirm_password != password :
            messages.error(request,"Password and confirm_password do not match ")
            return redirect('register_page')
        
        if un :
            messages.error(request,"Username already exist")
            return redirect('register_page')
        
        if em:
            messages.error(request,'Email already exist')
            return redirect('register_page')
        
        register.objects.create(username=username,email=email,password=password)
        messages.success(request,"Register Successfully")
        return redirect('login_page')
    
    return render(request,'register.html')


# LOGIN
def login_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = register.objects.filter(username=username,password=password).first()

        if username == "" and password == "":
            messages.error(request,"All feilds are required ")
            return redirect('login_page')
        
        if user:
            request.session['email'] = user.email
            request.session['username'] = user.username 
            messages.success(request, "Login Successful")
            return redirect('index')
        else:
            messages.error(request, "Invalid Username or Password")
            return render(request, 'login.html')
    return render(request,'login.html')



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
    data = Departments.objects.all()
    products = Product.objects.all()
    pid = Product.objects.get(id=id)
    context={
        "products":products,
        "pid":pid,
        "data":data,
    }

    return render(request,'shop-details.html',context)


def shop_grid(request):
    if 'email' in request.session:
        uid = register.objects.filter(
            email=request.session.get('email')
        ).first()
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
        
        paginator = Paginator(products,6)
        page_number = request.GET.get("page",1)
        try:
            page_number = int(page_number)
        except ValueError:
            page_number = 1 
        products = paginator.get_page(page_number)
        show_page=paginator.get_elided_page_range(page_number,on_each_side=1,on_ends=1)
        
        context = {
            "data": data,
            "products": products,
            "cf": cf,
            "size": size,
            "category_id": category_id,
            "min_price":min_price,
            "max_price":max_price,
            "paginator":paginator,
            "show_page":show_page,
            "page_number":page_number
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

