from django.urls import path
from .views import ReviewListCreate, ReviewDetail, BookAverageRating

urlpatterns = [
    path('reviews/', ReviewListCreate.as_view()),
    path('reviews/<int:pk>/', ReviewDetail.as_view()),
    path('books/<int:book_id>/rating/', BookAverageRating.as_view()),
]
