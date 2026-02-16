from django.contrib import admin
from .models import Teacher, Subject, TeacherSubject, TeacherLeave

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['employee_id', 'get_teacher_name', 'designation', 'department', 'employment_type', 'is_active']
    list_filter = ['employment_type', 'designation', 'is_active']
    search_fields = ['employee_id', 'user__first_name', 'user__last_name', 'department']
    
    def get_teacher_name(self, obj):
        return obj.user.get_full_name()
    get_teacher_name.short_description = 'Teacher Name'


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'credits', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code']


@admin.register(TeacherSubject)
class TeacherSubjectAdmin(admin.ModelAdmin):
    list_display = ['teacher', 'subject', 'class_name', 'section', 'academic_year']
    list_filter = ['class_name', 'section', 'academic_year']
    search_fields = ['teacher__user__first_name', 'subject__name']


@admin.register(TeacherLeave)
class TeacherLeaveAdmin(admin.ModelAdmin):
    list_display = ['teacher', 'leave_type', 'start_date', 'end_date', 'total_days', 'status']
    list_filter = ['leave_type', 'status']
    search_fields = ['teacher__user__first_name', 'teacher__user__last_name']
    date_hierarchy = 'start_date'