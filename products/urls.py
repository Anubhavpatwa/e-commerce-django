from django.urls import path
from . import views


urlpatterns = [
    path('',views.home),
    path('products/', views.product_list, name="products"),
    path('products/<int:pk>/', views.product_detail),
    path(
        'product/<int:pk>/',
        views.product_page,
        name='product-page'
    ),

    path('chatbot/', views.chatbot, name="chatbot"),
]