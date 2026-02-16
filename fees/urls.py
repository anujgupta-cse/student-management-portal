from django.urls import path
from . import views

app_name = 'fees'

urlpatterns = [
    # Dashboard
    path('', views.fee_dashboard, name='dashboard'),
    
    # Fee Categories
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.category_add, name='category_add'),
    path('categories/<int:pk>/update/', views.category_update, name='category_update'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    
    # Fee Structure
    path('structures/', views.structure_list, name='structure_list'),
    path('structures/add/', views.structure_add, name='structure_add'),
    path('structures/<int:pk>/update/', views.structure_update, name='structure_update'),
    path('structures/<int:pk>/delete/', views.structure_delete, name='structure_delete'),
    
    # Student Fees
    path('student-fees/', views.student_fee_list, name='student_fee_list'),
    path('student-fees/<int:pk>/', views.student_fee_detail, name='student_fee_detail'),
    path('student-fees/assign/', views.student_fee_assign, name='student_fee_assign'),
    path('student-fees/bulk-assign/', views.bulk_fee_assignment, name='bulk_fee_assignment'),
    
    # Payments
    path('payments/', views.payment_list, name='payment_list'),
    path('payments/collect/<int:student_fee_id>/', views.payment_collect, name='payment_collect'),
    path('payments/<int:pk>/receipt/', views.payment_receipt, name='payment_receipt'),
    path('payments/<int:pk>/receipt/pdf/', views.payment_receipt_pdf, name='payment_receipt_pdf'),
    
    # Discounts
    path('discounts/', views.discount_list, name='discount_list'),
    path('discounts/add/', views.discount_add, name='discount_add'),
    
    # Reports
    path('reports/', views.fee_reports, name='reports'),
    path('defaulters/', views.defaulter_list, name='defaulter_list'),
]