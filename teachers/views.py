from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from accounts.models import User
from .models import Teacher, Subject, TeacherSubject, TeacherLeave
from .forms import (TeacherRegistrationForm, TeacherUpdateForm, SubjectForm, 
                    TeacherSubjectForm, TeacherLeaveForm)

# ==================== TEACHER VIEWS ====================

# Teacher List
@login_required
def teacher_list(request):
    teachers = Teacher.objects.select_related('user').filter(is_active=True)
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        teachers = teachers.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(employee_id__icontains=search_query) |
            Q(department__icontains=search_query)
        )
    
    # Filter by department
    department_filter = request.GET.get('department', '')
    if department_filter:
        teachers = teachers.filter(department=department_filter)
    
    context = {
        'teachers': teachers,
        'search_query': search_query,
        'total_teachers': teachers.count(),
    }
    return render(request, 'teachers/teacher_list.html', context)


# Teacher Detail
@login_required
def teacher_detail(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    assigned_subjects = teacher.subjects.select_related('subject').all()
    recent_leaves = teacher.leaves.all()[:5]
    
    context = {
        'teacher': teacher,
        'assigned_subjects': assigned_subjects,
        'recent_leaves': recent_leaves,
    }
    return render(request, 'teachers/teacher_detail.html', context)


# Add Teacher
@login_required
def teacher_add(request):
    if request.method == 'POST':
        form = TeacherRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            # Create User
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                phone=form.cleaned_data['phone'],
                date_of_birth=form.cleaned_data['date_of_birth'],
                user_type='teacher'
            )
            
            # Create Teacher
            teacher = form.save(commit=False)
            teacher.user = user
            teacher.save()
            
            messages.success(request, f'Teacher {user.get_full_name()} added successfully!')
            return redirect('teachers:teacher_detail', pk=teacher.pk)
    else:
        form = TeacherRegistrationForm()
    
    return render(request, 'teachers/teacher_form.html', {'form': form, 'title': 'Add New Teacher'})


# Update Teacher
@login_required
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    
    if request.method == 'POST':
        form = TeacherUpdateForm(request.POST, request.FILES, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher information updated successfully!')
            return redirect('teachers:teacher_detail', pk=teacher.pk)
    else:
        form = TeacherUpdateForm(instance=teacher)
    
    context = {
        'form': form,
        'teacher': teacher,
        'title': 'Update Teacher Information'
    }
    return render(request, 'teachers/teacher_form.html', context)


# Delete Teacher
@login_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        teacher.is_active = False
        teacher.save()
        messages.success(request, f'Teacher {teacher.user.get_full_name()} deactivated successfully!')
        return redirect('teachers:teacher_list')
    
    return render(request, 'teachers/teacher_confirm_delete.html', {'teacher': teacher})


# ==================== SUBJECT VIEWS ====================

# Subject List
@login_required
def subject_list(request):
    subjects = Subject.objects.filter(is_active=True)
    
    search_query = request.GET.get('search', '')
    if search_query:
        subjects = subjects.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query)
        )
    
    context = {
        'subjects': subjects,
        'total_subjects': subjects.count(),
    }
    return render(request, 'teachers/subject_list.html', context)


# Add Subject
@login_required
def subject_add(request):
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject = form.save()
            messages.success(request, f'Subject {subject.name} added successfully!')
            return redirect('teachers:subject_list')
    else:
        form = SubjectForm()
    
    return render(request, 'teachers/subject_form.html', {'form': form, 'title': 'Add New Subject'})


# Update Subject
@login_required
def subject_update(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subject updated successfully!')
            return redirect('teachers:subject_list')
    else:
        form = SubjectForm(instance=subject)
    
    return render(request, 'teachers/subject_form.html', {'form': form, 'title': 'Update Subject'})


# Delete Subject
@login_required
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        subject.delete()
        messages.success(request, 'Subject deleted successfully!')
        return redirect('teachers:subject_list')
    
    return render(request, 'teachers/subject_confirm_delete.html', {'subject': subject})


# ==================== SUBJECT ALLOCATION ====================

# Assign Subject to Teacher
@login_required
def assign_subject(request):
    if request.method == 'POST':
        form = TeacherSubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subject assigned successfully!')
            return redirect('teachers:subject_allocation_list')
    else:
        form = TeacherSubjectForm()
    
    return render(request, 'teachers/assign_subject.html', {'form': form})


# Subject Allocation List
@login_required
def subject_allocation_list(request):
    allocations = TeacherSubject.objects.select_related('teacher__user', 'subject').all()
    
    context = {
        'allocations': allocations,
    }
    return render(request, 'teachers/subject_allocation_list.html', context)


# Delete Subject Allocation
@login_required
def delete_subject_allocation(request, pk):
    allocation = get_object_or_404(TeacherSubject, pk=pk)
    if request.method == 'POST':
        allocation.delete()
        messages.success(request, 'Subject allocation removed successfully!')
        return redirect('teachers:subject_allocation_list')
    
    return render(request, 'teachers/allocation_confirm_delete.html', {'allocation': allocation})


# ==================== LEAVE MANAGEMENT ====================

# Leave Request (Teacher)
@login_required
def leave_request(request):
    if request.method == 'POST':
        form = TeacherLeaveForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            # Get teacher profile of logged in user
            try:
                leave.teacher = request.user.teacher_profile
                leave.save()
                messages.success(request, 'Leave request submitted successfully!')
                return redirect('teachers:leave_list')
            except:
                messages.error(request, 'You are not registered as a teacher!')
    else:
        form = TeacherLeaveForm()
    
    return render(request, 'teachers/leave_request.html', {'form': form})


# Leave List
@login_required
def leave_list(request):
    if request.user.user_type == 'teacher':
        leaves = TeacherLeave.objects.filter(teacher__user=request.user)
    else:
        leaves = TeacherLeave.objects.all()
    
    leaves = leaves.select_related('teacher__user', 'approved_by').order_by('-created_at')
    
    context = {
        'leaves': leaves,
    }
    return render(request, 'teachers/leave_list.html', context)


# Approve/Reject Leave
@login_required
def leave_approve(request, pk):
    leave = get_object_or_404(TeacherLeave, pk=pk)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        remarks = request.POST.get('remarks', '')
        
        if action == 'approve':
            leave.status = 'approved'
            messages.success(request, 'Leave approved successfully!')
        elif action == 'reject':
            leave.status = 'rejected'
            messages.success(request, 'Leave rejected!')
        
        leave.approved_by = request.user
        leave.remarks = remarks
        leave.save()
        
        return redirect('teachers:leave_list')
    
    return render(request, 'teachers/leave_approve.html', {'leave': leave})