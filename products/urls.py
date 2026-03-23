from django.urls import path
from .views import (
    FetchProductsView,
    ProductListView,
    ProductFilterView,
)

urlpatterns = [
    path("fetch-products/", FetchProductsView.as_view()),
    path("products/", ProductListView.as_view()),
    path("products/filter/", ProductFilterView.as_view()),
]