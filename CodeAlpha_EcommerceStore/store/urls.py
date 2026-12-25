
from django.urls import path
from . import views

urlpatterns = [path('update-cart/<int:product_id>/', views.update_cart, name='update_cart'),path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('', views.home, name='home'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-details/<int:order_id>/', views.order_details, name='order_details'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
]
