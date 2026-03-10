from django.urls import path
from .views import RecommendationList, GenerateRecommendations, TopBooks

urlpatterns = [
    path('recommendations/<int:customer_id>/', RecommendationList.as_view()),
    path('recommendations/<int:customer_id>/generate/', GenerateRecommendations.as_view()),
    path('top-books/', TopBooks.as_view()),
]
