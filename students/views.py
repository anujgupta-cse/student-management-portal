from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from accounts.models import User
from .models import Student, StudentAttendance
from .forms import StudentAdmissionForm, StudentUpdateForm, AttendanceForm
from datetime import date

# Student List View
@login_required
def student_list(request):
    students = Student.objects.select_related('user').filter(is_active=True)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        students = students.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(admission_number__icontains=search_query) |
            Q(roll_number__icontains=search_query) |
            Q(class_name__icontains=search_query)
        )
    
    # Filter by class
    class_filter = request.GET.get('class', '')
    if class_filter:
        students = students.filter(class_name=class_filter)
    
    context = {
        'students': students,
        'search_query': search_query,
        'class_filter': class_filter,
        'total_students': students.count(),
    }
    return render(request, 'students/student_list.html', context)


# Student Detail View
@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    recent_attendance = student.attendances.all()[:10]
    
    context = {
        'student': student,
        'recent_attendance': recent_attendance,
    }
    return render(request, 'students/student_detail.html', context)


# Add New Student
@login_required
def student_add(request):
    if request.method == 'POST':
        form = StudentAdmissionForm(request.POST, request.FILES)
        if form.is_valid():
            # Create User first
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                phone=form.cleaned_data['phone'],
                date_of_birth=form.cleaned_data['date_of_birth'],
                user_type='student'
            )
            
            # Create Student profile
            student = form.save(commit=False)
            student.user = user
            student.save()
            
            messages.success(request, f'Student {user.get_full_name()} admitted successfully!')
            return redirect('students:student_detail', pk=student.pk)
    else:
        form = StudentAdmissionForm()
    
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add New Student'})


# Update Student
@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        form = StudentUpdateForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student information updated successfully!')
            return redirect('students:student_detail', pk=student.pk)
    else:
        form = StudentUpdateForm(instance=student)
    
    context = {
        'form': form,
        'student': student,
        'title': 'Update Student Information'
    }
    return render(request, 'students/student_form.html', context)


# Delete Student
@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.is_active = False
        student.save()
        messages.success(request, f'Student {student.user.get_full_name()} deactivated successfully!')
        return redirect('students:student_list')
    
    return render(request, 'students/student_confirm_delete.html', {'student': student})


# Mark Attendance
@login_required
def mark_attendance(request):
    if request.method == 'POST':
        attendance_date = request.POST.get('date', date.today())
        class_name = request.POST.get('class_name')
        section = request.POST.get('section')
        
        students = Student.objects.filter(
            class_name=class_name, 
            section=section, 
            is_active=True
        )
        
        for student in students:
            status = request.POST.get(f'status_{student.id}')
            remarks = request.POST.get(f'remarks_{student.id}', '')
            
            if status:
                StudentAttendance.objects.update_or_create(
                    student=student,
                    date=attendance_date,
                    defaults={
                        'status': status,
                        'remarks': remarks,
                        'marked_by': request.user
                    }
                )
        
        messages.success(request, 'Attendance marked successfully!')
        return redirect('students:mark_attendance')
    
    # Get unique classes
    classes = Student.objects.values_list('class_name', 'section').distinct()
    
    context = {
        'classes': classes,
        'today': date.today(),
    }
    return render(request, 'students/mark_attendance.html', context)


# Get Students for Attendance (AJAX)
@login_required
def get_students_for_attendance(request):
    class_name = request.GET.get('class_name')
    section = request.GET.get('section')
    attendance_date = request.GET.get('date', date.today())
    
    students = Student.objects.filter(
        class_name=class_name,
        section=section,
        is_active=True
    ).select_related('user')
    
    context = {
        'students': students,
        'date': attendance_date,
    }
    return render(request, 'students/attendance_table.html', context)
