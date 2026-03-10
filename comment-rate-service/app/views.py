from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Review
from .serializers import ReviewSerializer
from django.db.models import Avg


class ReviewListCreate(APIView):
    def get(self, request):
        book_id = request.query_params.get('book_id')
        customer_id = request.query_params.get('customer_id')
        reviews = Review.objects.all()
        if book_id:
            reviews = reviews.filter(book_id=book_id)
        if customer_id:
            reviews = reviews.filter(customer_id=customer_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReviewDetail(APIView):
    def get(self, request, pk):
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({"error": "Review not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = ReviewSerializer(review)
        return Response(serializer.data)

    def put(self, request, pk):
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({"error": "Review not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = ReviewSerializer(review, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({"error": "Review not found"}, status=status.HTTP_404_NOT_FOUND)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookAverageRating(APIView):
    def get(self, request, book_id):
        avg = Review.objects.filter(book_id=book_id).aggregate(avg_rating=Avg('rating'))
        count = Review.objects.filter(book_id=book_id).count()
        return Response({
            "book_id": book_id,
            "average_rating": avg['avg_rating'] or 0,
            "total_reviews": count,
        })
