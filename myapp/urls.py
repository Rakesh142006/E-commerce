"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from . import views

urlpatterns = [

    path('', views.index, name='index'),
    path('register/', views.register_page, name='register'),

    path('login/', views.login_page, name='login'),
    path('google-success/', views.google_success, name='google_success'),
    path('logout/', views.logout_page, name='logout'),
    path('blog/', views.blog, name='blog'),
    path('blog-details/', views.blog_details, name='blog_details'),
    path('checkout/', views.checkout, name='checkout'),
    path('contact/', views.contact, name='contact'),
    path('main/', views.main, name='main'),

    path('shop-details/', views.shop_details, name='shop_details'),
    path('detail/<int:id>/', views.detail, name='detail'),
    
    path('Add_to_cart/<int:id>/', views.Add_to_cart, name='Add_to_cart'),

    path('plus_item/<int:id>/', views.plus_item, name='plus_item'),

    path('minus_item/<int:id>/', views.minus_item, name='minus_item'),
    path('delete_item/<int:id>/', views.delete_item, name='delete_item'),
    path('shop-grid/', views.shop_grid, name='shop_grid'),
    path('color-filter/', views.color_filter_view, name='color_filter_view'),
    path('size-filter/', views.size_filter_view, name='size_filter_view'),
    path('shoping-cart/', views.shoping_cart, name='shoping_cart'),
    
    
    
    path('my_order/', views.my_order, name='my_order'),
    
    
    path('order_detail/<int:id>/', views.order_detail, name='order_detail'),
    
    path('wishlist/<int:id>/', views.wishlist, name='wishlist'),   

    path("wishlist/toggle/", views.toggle_wishlist_ajax, name="toggle_wishlist_ajax"),    
    path('wishlist-page/', views.wishlist_page, name='wishlist_page'),


    path("forgot-password/", views.forgot_password, name="forgot_password"),
    path("reset-password/<uuid:token>/", views.reset_password, name="reset_password"),
    path('change-password/', views.change_password, name='change_password'),

    path('profile/', views.profile, name='profile'),
    path('update-profile/', views.update_profile, name='update_profile'),


]