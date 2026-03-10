from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Order, OrderItem
from .serializers import OrderSerializer
import requests

CART_SERVICE_URL = "http://cart-service:8000"
BOOK_SERVICE_URL = "http://book-service:8000"
PAY_SERVICE_URL = "http://pay-service:8000"
SHIP_SERVICE_URL = "http://ship-service:8000"

class OrderListCreate(APIView):
    def get(self, request):
        customer_id = request.query_params.get('customer_id')
        orders = Order.objects.all()
        if customer_id:
            orders = orders.filter(customer_id=customer_id)
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    def post(self, request):
        customer_id = request.data.get('customer_id')
        shipping_address = request.data.get('shipping_address', '')
        payment_method = request.data.get('payment_method', 'credit_card')
        shipping_method = request.data.get('shipping_method', 'standard')

        # Get cart items from cart-service
        cart_items = []
        try:
            r = requests.get(f"{CART_SERVICE_URL}/api/carts/{customer_id}/")
            if r.status_code == 200:
                cart_data = r.json()
                cart_items = cart_data.get('items', [])
        except requests.exceptions.RequestException:
            return Response({"error": "Cart service unavailable"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        if not cart_items:
            return Response({"error": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST)

        # Create order
        order = Order.objects.create(
            customer_id=customer_id,
            shipping_address=shipping_address,
            payment_method=payment_method,
            shipping_method=shipping_method,
        )

        # Create order items and calculate total
        total = 0
        for item in cart_items:
            book_price = 0
            try:
                r = requests.get(f"{BOOK_SERVICE_URL}/api/books/{item['book_id']}/")
                if r.status_code == 200:
                    book_price = float(r.json().get('price', 0))
            except requests.exceptions.RequestException:
                pass
            OrderItem.objects.create(
                order=order,
                book_id=item['book_id'],
                quantity=item['quantity'],
                price=book_price,
            )
            total += book_price * item['quantity']

        order.total_amount = total
        order.save()

        # Trigger payment
        try:
            requests.post(f"{PAY_SERVICE_URL}/api/payments/", json={
                "order_id": order.id,
                "amount": str(total),
                "method": payment_method,
            })
        except requests.exceptions.RequestException:
            pass

        # Trigger shipping
        try:
            requests.post(f"{SHIP_SERVICE_URL}/api/shipments/", json={
                "order_id": order.id,
                "address": shipping_address,
                "method": shipping_method,
            })
        except requests.exceptions.RequestException:
            pass

        # Clear cart
        try:
            requests.delete(f"{CART_SERVICE_URL}/api/carts/{customer_id}/clear/")
        except requests.exceptions.RequestException:
            pass

        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class OrderDetail(APIView):
    def get(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = OrderSerializer(order)
        return Response(serializer.data)

    def patch(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get('status')
        if new_status:
            order.status = new_status
            order.save()
        serializer = OrderSerializer(order)
        return Response(serializer.data)
