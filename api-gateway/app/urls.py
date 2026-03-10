from django.urls import path
from .views import home, book_list, customer_list, view_cart, order_list, HealthCheck

urlpatterns = [
    path('', home, name='home'),
    path('books/', book_list, name='books'),
    path('customers/', customer_list, name='customers'),
    path('cart/<int:customer_id>/', view_cart, name='cart'),
    path('orders/', order_list, name='orders'),
    path('api/health/', HealthCheck.as_view(), name='health'),
]
