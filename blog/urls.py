"""Маршруты блога."""

from django.urls import path

from . import views

urlpatterns = [
    path('blogs/', views.BlogPostListView.as_view(), name='blog_list'),
    path('blogs/create/', views.BlogPostCreateView.as_view(), name='blog_create'),
    path('blogs/<int:pk>/edit/', views.BlogPostUpdateView.as_view(), name='blog_edit'),
    path('blogs/<int:pk>/delete/', views.BlogPostDeleteView.as_view(), name='blog_delete'),
    path('blogs/<int:pk>/', views.BlogPostDetailView.as_view(), name='blog_detail'),
]
