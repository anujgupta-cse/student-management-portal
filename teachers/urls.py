from django.urls import path
from . import views

app_name = 'teachers'

urlpatterns = [
    # Teacher URLs
    path('', views.teacher_list, name='teacher_list'),
    path('add/', views.teacher_add, name='teacher_add'),
    path('<int:pk>/', views.teacher_detail, name='teacher_detail'),
    path('<int:pk>/update/', views.teacher_update, name='teacher_update'),
    path('<int:pk>/delete/', views.teacher_delete, name='teacher_delete'),
    
    # Subject URLs
    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/add/', views.subject_add, name='subject_add'),
    path('subjects/<int:pk>/update/', views.subject_update, name='subject_update'),
    path('subjects/<int:pk>/delete/', views.subject_delete, name='subject_delete'),
    
    # Subject Allocation
    path('subjects/assign/', views.assign_subject, name='assign_subject'),
    path('subjects/allocations/', views.subject_allocation_list, name='subject_allocation_list'),
    path('subjects/allocations/<int:pk>/delete/', views.delete_subject_allocation, name='delete_allocation'),
    
    # Leave Management
    path('leaves/', views.leave_list, name='leave_list'),
    path('leaves/request/', views.leave_request, name='leave_request'),
    path('leaves/<int:pk>/approve/', views.leave_approve, name='leave_approve'),
]