from django.contrib import admin
from .models import Student, StudentAttendance

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['admission_number', 'get_student_name', 'roll_number', 'class_name', 'section', 'is_active']
    list_filter = ['class_name', 'section', 'is_active', 'gender', 'academic_year']
    search_fields = ['admission_number', 'roll_number', 'user__first_name', 'user__last_name']
    list_per_page = 25
    
    def get_student_name(self, obj):
        return obj.user.get_full_name()
    get_student_name.short_description = 'Student Name'


@admin.register(StudentAttendance)
class StudentAttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'status', 'marked_by']
    list_filter = ['status', 'date']
    search_fields = ['student__user__first_name', 'student__user__last_name']
    date_hierarchy = 'date'