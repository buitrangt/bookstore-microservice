from django.shortcuts import render
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
import requests

# Internal service URLs (Docker network, port 8000)
CUSTOMER_SERVICE_URL = "http://customer-service:8000"
STAFF_SERVICE_URL = "http://staff-service:8000"
MANAGER_SERVICE_URL = "http://manager-service:8000"
CATALOG_SERVICE_URL = "http://catalog-service:8000"
BOOK_SERVICE_URL = "http://book-service:8000"
CART_SERVICE_URL = "http://cart-service:8000"
ORDER_SERVICE_URL = "http://order-service:8000"
SHIP_SERVICE_URL = "http://ship-service:8000"
PAY_SERVICE_URL = "http://pay-service:8000"
COMMENT_RATE_SERVICE_URL = "http://comment-rate-service:8000"
RECOMMENDER_SERVICE_URL = "http://recommender-ai-service:8000"


# ===== Web Views =====
def home(request):
    return render(request, 'home.html')

def book_list(request):
    books = []
    try:
        r = requests.get(f"{BOOK_SERVICE_URL}/api/books/")
        if r.status_code == 200:
            books = r.json()
    except requests.exceptions.RequestException:
        pass
    return render(request, 'books.html', {'books': books})

def customer_list(request):
    customers = []
    try:
        r = requests.get(f"{CUSTOMER_SERVICE_URL}/api/customers/")
        if r.status_code == 200:
            customers = r.json()
    except requests.exceptions.RequestException:
        pass
    return render(request, 'customers.html', {'customers': customers})

def view_cart(request, customer_id):
    cart = {}
    try:
        r = requests.get(f"{CART_SERVICE_URL}/api/carts/{customer_id}/")
        if r.status_code == 200:
            cart = r.json()
    except requests.exceptions.RequestException:
        pass
    return render(request, 'cart.html', {'cart': cart, 'customer_id': customer_id})

def order_list(request):
    orders = []
    customer_id = request.GET.get('customer_id')
    try:
        url = f"{ORDER_SERVICE_URL}/api/orders/"
        if customer_id:
            url += f"?customer_id={customer_id}"
        r = requests.get(url)
        if r.status_code == 200:
            orders = r.json()
    except requests.exceptions.RequestException:
        pass
    return render(request, 'orders.html', {'orders': orders})


# ===== API Proxy Views =====
class HealthCheck(APIView):
    def get(self, request):
        services = {
            'customer-service': CUSTOMER_SERVICE_URL,
            'staff-service': STAFF_SERVICE_URL,
            'book-service': BOOK_SERVICE_URL,
            'cart-service': CART_SERVICE_URL,
            'order-service': ORDER_SERVICE_URL,
            'pay-service': PAY_SERVICE_URL,
            'ship-service': SHIP_SERVICE_URL,
            'comment-rate-service': COMMENT_RATE_SERVICE_URL,
            'recommender-ai-service': RECOMMENDER_SERVICE_URL,
        }
        status_report = {}
        for name, url in services.items():
            try:
                r = requests.get(f"{url}/api/", timeout=3)
                status_report[name] = 'UP'
            except Exception:
                status_report[name] = 'DOWN'
        return Response(status_report)
