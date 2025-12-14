from django.urls import path
from .views import (
    sweet_list_view, sweet_detail_view, sweet_create_view,
    sweet_update_view, sweet_delete_view, purchase_sweet_view,
    restock_sweet_view
)

urlpatterns = [
    path('', sweet_list_view, name='sweet_list'),
    path('create/', sweet_create_view, name='sweet_create'),
    path('<int:pk>/', sweet_detail_view, name='sweet_detail'),
    path('<int:pk>/update/', sweet_update_view, name='sweet_update'),
    path('<int:pk>/delete/', sweet_delete_view, name='sweet_delete'),
    path('<int:pk>/purchase/', purchase_sweet_view, name='sweet_purchase'),
    path('<int:pk>/restock/', restock_sweet_view, name='sweet_restock'),
]