from django.urls import path
from . import views

urlpatterns = [
    # Homepage
    path('', views.home, name='home'),

    # Customer authentication
    path('signup/', views.signup, name='signup'),
    path('login/', views.customer_login, name='login'),
    path('logout/', views.customer_logout, name='logout'),

    # Product pages
    path(
        'products/<slug:slug>/',
        views.product_detail,
        name='product_detail'
    ),

    # Product review submission
    path(
        'products/<int:product_id>/review/',
        views.submit_review,
        name='submit_review'
    ),

    # Category pages
    path(
        'category/<slug:slug>/',
        views.category_products,
        name='category_products'
    ),

    # Shop page
    path(
        'shop/',
        views.shop,
        name='shop'
    ),

    # Bestsellers page
    path(
        'bestsellers/',
        views.bestseller,
        name='bestseller'
    ),

    # New arrivals page
    path(
        'new-arrivals/',
        views.new_arrivals,
        name='new_arrivals'
    ),

    # Special offers page
    path(
        'offers/',
        views.offers,
        name='offers'
    ),


    # Product search
    path(
    'search/',
       views.product_search,
       name='product_search'
    ),

    # Shopping cart
    path(
        'cart/',
        views.cart_detail,
        name='cart_detail'
    ),

    path(
        'cart/add/<int:product_id>/',
        views.cart_add,
        name='cart_add'
    ),

    path(
        'cart/remove/<int:product_id>/',
        views.cart_remove,
        name='cart_remove'
    ),

    path(
        'cart/update/<int:product_id>/',
        views.cart_update,
        name='cart_update'
    ),

    # Checkout
    path(
        'checkout/',
        views.checkout,
        name='checkout'
    ),

    # Order confirmation
    path(
        'order-success/<int:order_id>/',
        views.order_success,
        name='order_success'
    ),

    # Contact page
    path(
        'contact/',
        views.contact,
        name='contact'
    ),
]