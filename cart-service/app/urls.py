from django.urls import path
from .views import CartCreate, ViewCart, AddCartItem, UpdateCartItem, ClearCart

urlpatterns = [
    path('carts/', CartCreate.as_view()),
    path('carts/<int:customer_id>/', ViewCart.as_view()),
    path('carts/<int:customer_id>/items/', AddCartItem.as_view()),
    path('carts/<int:customer_id>/items/<int:item_id>/', UpdateCartItem.as_view()),
    path('carts/<int:customer_id>/clear/', ClearCart.as_view()),
]
