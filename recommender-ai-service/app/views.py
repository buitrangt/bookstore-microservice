from django.db import models
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Recommendation
from .serializers import RecommendationSerializer
import requests
import random

BOOK_SERVICE_URL = "http://book-service:8000"
COMMENT_RATE_SERVICE_URL = "http://comment-rate-service:8000"


class RecommendationList(APIView):
    def get(self, request, customer_id):
        recs = Recommendation.objects.filter(customer_id=customer_id)
        serializer = RecommendationSerializer(recs, many=True)
        return Response(serializer.data)


class GenerateRecommendations(APIView):
    def post(self, request, customer_id):
        # Simple recommendation: get top-rated books
        books = []
        try:
            r = requests.get(f"{BOOK_SERVICE_URL}/api/books/")
            if r.status_code == 200:
                books = r.json()
        except requests.exceptions.RequestException:
            return Response({"error": "Book service unavailable"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        if not books:
            return Response({"message": "No books available"})

        # Clear old recommendations
        Recommendation.objects.filter(customer_id=customer_id).delete()

        recommendations = []
        for book in books[:10]:  # Top 10 books
            # Get rating from comment-rate-service
            avg_rating = 0
            try:
                r = requests.get(f"{COMMENT_RATE_SERVICE_URL}/api/books/{book['id']}/rating/")
                if r.status_code == 200:
                    avg_rating = r.json().get('average_rating', 0)
            except requests.exceptions.RequestException:
                pass

            score = float(avg_rating) if avg_rating else random.uniform(1, 5)
            reason = "Based on ratings" if avg_rating else "Popular pick"

            rec = Recommendation.objects.create(
                customer_id=customer_id,
                book_id=book['id'],
                score=round(score, 2),
                reason=reason,
            )
            recommendations.append(rec)

        serializer = RecommendationSerializer(recommendations, many=True)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class TopBooks(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 10))
        recs = Recommendation.objects.values('book_id').annotate(
            avg_score=models.Avg('score')
        ).order_by('-avg_score')[:limit]
        return Response(list(recs))
