from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Category, CatalogItem
from .serializers import CategorySerializer, CatalogItemSerializer
import requests

BOOK_SERVICE_URL = "http://book-service:8000"


class CategoryListCreate(APIView):
    def get(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoryDetail(APIView):
    def get(self, request, pk):
        try:
            category = Category.objects.get(pk=pk)
        except Category.DoesNotExist:
            return Response({"error": "Category not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = CategorySerializer(category)
        return Response(serializer.data)

    def delete(self, request, pk):
        try:
            category = Category.objects.get(pk=pk)
        except Category.DoesNotExist:
            return Response({"error": "Category not found"}, status=status.HTTP_404_NOT_FOUND)
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CatalogItemListCreate(APIView):
    def get(self, request):
        category_id = request.query_params.get('category_id')
        items = CatalogItem.objects.all()
        if category_id:
            items = items.filter(category_id=category_id)
        serializer = CatalogItemSerializer(items, many=True)
        return Response(serializer.data)

    def post(self, request):
        book_id = request.data.get('book_id')
        # Verify book exists in book-service
        try:
            r = requests.get(f"{BOOK_SERVICE_URL}/api/books/{book_id}/")
            if r.status_code != 200:
                return Response({"error": "Book not found"}, status=status.HTTP_404_NOT_FOUND)
        except requests.exceptions.RequestException:
            pass  # Allow if book-service is unavailable
        serializer = CatalogItemSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoryBooks(APIView):
    def get(self, request, pk):
        try:
            category = Category.objects.get(pk=pk)
        except Category.DoesNotExist:
            return Response({"error": "Category not found"}, status=status.HTTP_404_NOT_FOUND)
        items = CatalogItem.objects.filter(category=category)
        books = []
        for item in items:
            try:
                r = requests.get(f"{BOOK_SERVICE_URL}/api/books/{item.book_id}/")
                if r.status_code == 200:
                    books.append(r.json())
            except requests.exceptions.RequestException:
                books.append({"id": item.book_id, "error": "Book service unavailable"})
        return Response(books)
