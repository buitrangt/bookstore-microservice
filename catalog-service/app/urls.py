from django.urls import path
from .views import CategoryListCreate, CategoryDetail, CatalogItemListCreate, CategoryBooks

urlpatterns = [
    path('categories/', CategoryListCreate.as_view()),
    path('categories/<int:pk>/', CategoryDetail.as_view()),
    path('categories/<int:pk>/books/', CategoryBooks.as_view()),
    path('catalog-items/', CatalogItemListCreate.as_view()),
]
