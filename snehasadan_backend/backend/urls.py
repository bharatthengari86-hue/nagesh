from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/create-order/', views.create_order),
    path('api/verify-payment/', views.verify_payment),
    path('receipt/<str:receipt_no>/', views.receipt_view, name='receipt_view'),
]
