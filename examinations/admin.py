from django.contrib import admin
from .models import (Exam, ExamSchedule, QuestionBank, OnlineTest, OnlineTestQuestion,
                     StudentTestAttempt, StudentTestAnswer, ExamMarks, Result, AdmitCard)

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ['name', 'exam_type', 'academic_year', 'start_date', 'end_date', 'is_active', 'result_published']
    list_filter = ['exam_type', 'academic_year', 'is_active', 'result_published']
    search_fields = ['name']
    date_hierarchy = 'start_date'


@admin.register(ExamSchedule)
class ExamScheduleAdmin(admin.ModelAdmin):
    list_display = ['exam', 'subject', 'class_name', 'section', 'exam_date', 'start_time', 'total_marks']
    list_filter = ['class_name', 'exam_date']
    search_fields = ['exam__name', 'subject__name']


@admin.register(QuestionBank)
class QuestionBankAdmin(admin.ModelAdmin):
    list_display = ['question_text', 'subject', 'class_name', 'question_type', 'difficulty', 'marks', 'is_active']
    list_filter = ['subject', 'class_name', 'question_type', 'difficulty', 'is_active']
    search_fields = ['question_text']


@admin.register(OnlineTest)
class OnlineTestAdmin(admin.ModelAdmin):
    list_display = ['exam_schedule', 'is_active', 'show_result_immediately']
    list_filter = ['is_active']


@admin.register(ExamMarks)
class ExamMarksAdmin(admin.ModelAdmin):
    list_display = ['student', 'exam_schedule', 'marks_obtained', 'percentage', 'grade', 'is_absent']
    list_filter = ['exam_schedule__exam', 'is_absent']
    search_fields = ['student__user__first_name', 'student__user__last_name']


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ['student', 'exam', 'total_marks_obtained', 'percentage', 'grade', 'rank', 'result_status']
    list_filter = ['exam', 'result_status', 'grade']
    search_fields = ['student__user__first_name', 'student__user__last_name']


@admin.register(AdmitCard)
class AdmitCardAdmin(admin.ModelAdmin):
    list_display = ['admit_card_number', 'exam', 'student', 'issued_date']
    list_filter = ['exam']
    search_fields = ['admit_card_number', 'student__user__first_name']