from django.http import JsonResponse
from django.shortcuts import render, redirect
# from django.contrib.auth.models import User
# from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
import re
from .models import *
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail



# Create your views here.

from django.contrib.sites.shortcuts import get_current_site
from django.conf import settings

def google_success(request):
    request.session['email'] = request.user.email
    request.session['username'] = request.user.username
    return redirect('index')

def index(request): 
    print(request.session.items())     
    if 'email' in request.session:
        uid=register.objects.filter(email=request.session['email']).first()  
        data = Departments.objects.all()
        products = Product.objects.filter(department__isnull=False).order_by('?')[:6]
        category_id = request.GET.get('category')
        if category_id:
            products = products.filter(department_id=category_id)
        
        cart_item = Cart.objects.filter(user=uid)

        total_item = cart_item.count()

        total_price = sum(item.total_price for item in cart_item)


        wish_li = []

        wish_items = wish_list.objects.filter(user=uid)

        for item in wish_items:
            wish_li.append(item.product.id)

        
        total_wishlist = len(wish_li)
        context={   
            "uid":uid,
            'data':data,
            'products':products,
            'category_id':category_id,
            'cart_item':cart_item,
            'total_item':total_item,
            'total_price':total_price,
            'wish_li':wish_li,
            'wish_items':wish_items,
            'total_wishlist':total_wishlist,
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
        em = register.objects.filter(email=email)

        if confirm_password != password:
            messages.error(request, "Password and confirm_password do not match")
            return redirect('register')   # ← fixed

        if un:
            messages.error(request, "Username already exists")
            return redirect('register')   # ← fixed

        if em:
            messages.error(request, 'Email already exists')
            return redirect('register')   # ← fixed

        register.objects.create(
            username=username,
            email=email,
            password=make_password(password)
        )
        messages.success(request, "Registered Successfully")
        return redirect('login')
    else:
        return render(request, 'register.html')


def login_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, "All fields are required")
            return redirect('login')

        user = register.objects.filter(username=username).first()

        if user:
            # Support both plain-text (old users) and hashed (reset users)
            if check_password(password, user.password):
                request.session['email'] = user.email
                request.session['username'] = user.username
                messages.success(request, "Login Successful")
                return redirect('index')

        messages.error(request, "Invalid Username or Password")
        return render(request, 'login.html')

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
    if 'email' not in request.session:
        return redirect('login')

    uid = register.objects.filter(
        email=request.session.get('email')
    ).first()

    data = Departments.objects.all()
    cart_item = Cart.objects.filter(user=uid)

    total = 0

    for item in cart_item:
        item.subtotal = item.pid.price * item.quantity
        total += item.subtotal

    if request.method == "POST":

        order = Order.objects.create(
            user=uid,
            first_name=request.POST.get("first_name"),
            last_name=request.POST.get("last_name"),
            address=request.POST.get("address"),
            city=request.POST.get("city"),
            phone=request.POST.get("phone"),
            email=request.POST.get("email"),
            total_amount=total
        )

        for item in cart_item:
            OrderItem.objects.create(
                order=order,
                product=item.pid,
                quantity=item.quantity,
                price=item.pid.price
            )

        cart_item.delete()

        messages.success(request, "Order placed successfully!")
        return redirect("my_order")

    context = {
        "data": data,
        "cart_item": cart_item,
        "total": total,
    }

    return render(request, "checkout.html", context)

def contact(request):
    data = Departments.objects.all()
    return render(request, 'contact.html',{'data':data})


def main(request):
    return render(request, 'main.html')


def shop_details(request):
    products = Product.objects.first()

    context = {
        'pid':products,
    }

    return render(request, 'shop-details.html', context)


def detail(request, id):
    if 'email' in request.session:
        uid = register.objects.filter(
            email=request.session.get('email')
        ).first()

        data = Departments.objects.all()
        pid = get_object_or_404(Product, id=id)

        cart_item = Cart.objects.filter(
            user=uid,
            pid=pid
        ).first()
        wish_li = []

        wish_items = wish_list.objects.filter(user=uid)

        for item in wish_items:
            wish_li.append(item.product.id)
        context = {
            "data": data,
            "pid": pid,
            "cart_item": cart_item,
            "uid": uid,
            'wish_li':wish_li,
            'wish_items':wish_items
        }

        return render(request, 'shop-details.html', context)
    else:
        return redirect('login')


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
        
        
        wish_li = []

        wish_items = wish_list.objects.filter(user=uid)

        for item in wish_items:
            wish_li.append(item.product.id)
        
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
            "page_number":page_number,
            "total_count":paginator.count,
            'wish_items':wish_items,
            "wish_li":wish_li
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
    if 'email' in request.session:
        uid = register.objects.filter(
            email=request.session.get('email')
        ).first()
        pid = request.GET.get('pid')

        product = None
        if pid:
            product = get_object_or_404(Product, id=pid)

        cart_item = Cart.objects.filter(user=uid)
    
        total_price = 0
        for item in cart_item:
            total_price += item.total_price

        total_item = cart_item.count()        
        context = {
            'pid': product,
            'uid':uid,
            'cart_item':cart_item,
            'total_item':total_item,
            'total_price':total_price
        }

        return render(request, 'shoping-cart.html', context)
    return redirect('login')


def Add_to_cart(request, id):
    if 'email' in request.session:
        uid = register.objects.filter(
            email=request.session.get('email')
        ).first()

        pid = get_object_or_404(Product, id=id)

        cart_item = Cart.objects.filter(
            user=uid,
            pid=pid
        ).first()

        if cart_item:
            cart_item.quantity += 1
            cart_item.total_price = cart_item.quantity * pid.price
            cart_item.save()
        else:
            Cart.objects.create(
                user=uid,
                department=pid.department,
                pid=pid,
                quantity=1,
                total_price=pid.price
            )

        return redirect('shoping_cart')

    return redirect('login')

def plus_item(request, id):
    cart_item = get_object_or_404(Cart, id=id)

    cart_item.quantity += 1
    cart_item.total_price = cart_item.quantity * cart_item.pid.price
    cart_item.save()

    return redirect('shoping_cart')

def minus_item(request, id):
    cart_item = get_object_or_404(Cart, id=id)
    product_id = cart_item.pid.id

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.total_price = cart_item.quantity * cart_item.pid.price
        cart_item.save()
    else:
        cart_item.delete()

    return redirect('shoping_cart')


def delete_item(request, id):
    cart_item=Cart.objects.filter(id=id)
    cart_item.delete()
    return redirect('shoping_cart')

    


def wishlist(request, id):
    if 'email' in request.session:
        uid = register.objects.filter(
            email=request.session.get('email')
        ).first()

        product = get_object_or_404(Product, id=id)

        wishlist_item = wish_list.objects.filter(
            user=uid,
            product=product
        ).first()

        if wishlist_item:
            wishlist_item.delete()
        else:
            wish_list.objects.create(
                user=uid,
                product=product
            )

        return redirect("shop_grid")

    return redirect('login')


def wishlist_page(request):
    if 'email' in request.session:
        uid = register.objects.filter(
            email=request.session.get('email')
        ).first()

        wishlist_item = wish_list.objects.filter(
            user=uid
        ).select_related("product")

        context = {
            "wishlist_item": wishlist_item,
            "data": Departments.objects.all(),
            "uid": uid,
        }

        return render(request, "wishlist.html", context)

    return redirect('login')




def my_order(request):
    if 'email' in request.session:

        uid = register.objects.filter(
            email=request.session.get('email')
        ).first()

        data = Departments.objects.all()

        orders = Order.objects.filter(
            user=uid
        ).order_by('-id')

        return render(request, "my-orders.html", {
            "orders": orders,
            "data": data,
        })

    return redirect('login')
    

def order_detail(request, id):
    if 'email' in request.session:

        uid = register.objects.filter(
            email=request.session.get('email')
        ).first()

        data = Departments.objects.all()

        order = get_object_or_404(
            Order,
            id=id,
            user=uid
        )

        items = OrderItem.objects.filter(order=order)

        return render(request, "order-detail.html", {
            "order": order,
            "items": items,
            "data": data,
        })

    return redirect('login')


def toggle_wishlist_ajax(request):
    if 'email' not in request.session:
        return JsonResponse({"status": "error", "message": "Not logged in"}, status=401)

    if request.method == "POST":
        try:
            uid = register.objects.filter(email=request.session['email']).first()
            if not uid:
                return JsonResponse({"status": "error", "message": "User not found"}, status=404)

            product_id = request.POST.get("product_id")
            if not product_id:
                return JsonResponse({"status": "error", "message": "Product ID missing"}, status=400)

            product = get_object_or_404(Product, id=product_id)

            wishlist_item = wish_list.objects.filter(user=uid, product=product).first()

            if wishlist_item:
                wishlist_item.delete()
                return JsonResponse({"status": "success", "action": "removed", "in_wishlist": False})
            else:
                wish_list.objects.create(user=uid, product=product)
                return JsonResponse({"status": "success", "action": "added", "in_wishlist": True})

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    return JsonResponse({"status": "error", "message": "Invalid request"}, status=400)


def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")
        try:
            user = register.objects.get(email=email)
            PasswordResetToken.objects.filter(user=user).delete()
            token_obj = PasswordResetToken.objects.create(user=user)
            domain = get_current_site(request).domain
            reset_link = f"http://{domain}/reset-password/{token_obj.token}/"

            import ssl, smtplib
            from email.mime.text import MIMEText
            msg = MIMEText(f"Click this link to reset your password:\n\n{reset_link}\n\nExpires in 15 minutes.")
            msg['Subject'] = 'Reset Your Password'
            msg['From'] = settings.EMAIL_HOST_USER
            msg['To'] = email
            ctx = ssl._create_unverified_context()
            with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=ctx) as server:
                server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
                server.sendmail(settings.EMAIL_HOST_USER, [email], msg.as_string())

            return render(request, "forgot_password.html", {"message": "Reset link sent! Check your email."})
        except register.DoesNotExist:
            return render(request, "forgot_password.html", {"error": "No account found with that email."})
    return render(request, "forgot_password.html")

def reset_password(request, token):
    try:
        token_obj = PasswordResetToken.objects.get(token=token)
    except PasswordResetToken.DoesNotExist:
        return render(request, "reset_password.html", {"error": "Invalid link."})

    if token_obj.is_expired():
        token_obj.delete()
        return render(request, "reset_password.html", {"error": "Link expired."})

    if request.method == "POST":
        new_password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if new_password != confirm_password:
            return render(request, "reset_password.html", {"error": "Passwords do not match.", "token": token})

        human = register.objects.get(id=token_obj.user.id)
        human.password = make_password(new_password)
        human.save()
        token_obj.delete()
        messages.success(request, "Password reset successful. Please login.")
        return redirect("login")

    return render(request, "reset_password.html", {"token": token})


def profile(request):

    if 'email' in request.session:

        user = register.objects.filter(
            email=request.session['email']
        ).first()

        cart_count = Cart.objects.filter(
            user=user
        ).count()

        wishlist_count = wish_list.objects.filter(
            user=user
        ).count()

        orders = Order.objects.filter(
            user=user
        ).order_by('-id')

        return render(request, 'profile.html', {
            'user': user,
            'cart_count': cart_count,
            'wishlist_count': wishlist_count,
            'orders': orders
        })

    return redirect('login')

def update_profile(request):
    if 'email' in request.session:

        user = register.objects.filter(
            email=request.session['email']
        ).first()

        if request.method == "POST":

            user.username = request.POST.get('username')
            user.email = request.POST.get('email')
            user.phone = request.POST.get('phone')
            user.address = request.POST.get('address')

            if request.FILES.get('profile_image'):
                user.profile_image = request.FILES.get('profile_image')

            user.save()

            messages.success(request, "Profile Updated Successfully")
            return redirect('profile')

        return render(request, 'update_profile.html', {
            'user': user
        })

    return redirect('login')




def change_password(request):
    if 'email' not in request.session:
        return redirect('login')

    user = register.objects.filter(email=request.session['email']).first()

    if request.method == "POST":
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if not check_password(old_password, user.password):
            messages.error(request, "Old password is incorrect")
            return redirect('change_password')

        if new_password != confirm_password:
            messages.error(request, "New passwords do not match")
            return redirect('change_password')

        user.password = make_password(new_password)
        user.save()

        messages.success(request, "Password updated successfully")
        return redirect('profile')

    return render(request, "change_password.html")