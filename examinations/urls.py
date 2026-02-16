from django.urls import path
from . import views

app_name = 'examinations'

urlpatterns = [
    # Dashboard
    path('', views.exam_dashboard, name='dashboard'),
    
    # Exam Management
    path('exams/', views.exam_list, name='exam_list'),
    path('exams/add/', views.exam_add, name='exam_add'),
    path('exams/<int:pk>/', views.exam_detail, name='exam_detail'),
    path('exams/<int:pk>/update/', views.exam_update, name='exam_update'),
    path('exams/<int:pk>/delete/', views.exam_delete, name='exam_delete'),
    
    # Exam Schedule
    path('exams/<int:exam_id>/schedule/add/', views.schedule_add, name='schedule_add'),
    path('schedules/<int:pk>/update/', views.schedule_update, name='schedule_update'),
    path('schedules/<int:pk>/delete/', views.schedule_delete, name='schedule_delete'),
    
    # Question Bank
    path('questions/', views.question_bank, name='question_bank'),
    path('questions/add/', views.question_add, name='question_add'),
    path('questions/<int:pk>/update/', views.question_update, name='question_update'),
    path('questions/<int:pk>/delete/', views.question_delete, name='question_delete'),
    
    # Online Tests
    path('schedules/<int:schedule_id>/create-test/', views.create_online_test, name='create_online_test'),
    path('tests/', views.student_test_list, name='student_test_list'),
    path('tests/<int:test_id>/take/', views.take_test, name='take_test'),
    path('tests/attempts/<int:attempt_id>/result/', views.test_result, name='test_result'),
    
    # Marks Entry
    path('schedules/<int:schedule_id>/marks/', views.marks_entry, name='marks_entry'),
    
    # Results
    path('exams/<int:exam_id>/generate-results/', views.generate_results, name='generate_results'),
    path('exams/<int:exam_id>/results/', views.result_list, name='result_list'),
    path('results/<int:result_id>/', views.student_result, name='student_result'),
    path('results/<int:result_id>/report-card/', views.report_card_pdf, name='report_card_pdf'),
    
    # Admit Cards
    path('exams/<int:exam_id>/generate-admit-cards/', views.generate_admit_cards, name='generate_admit_cards'),
    path('admit-cards/<int:card_id>/', views.admit_card_view, name='admit_card_view'),
    path('admit-cards/<int:card_id>/pdf/', views.admit_card_pdf, name='admit_card_pdf'),
]