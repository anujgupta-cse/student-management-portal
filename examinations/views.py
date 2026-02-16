from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Sum, Count
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
from students.models import Student
from .models import (Exam, ExamSchedule, QuestionBank, OnlineTest, OnlineTestQuestion,
                     StudentTestAttempt, StudentTestAnswer, ExamMarks, Result, AdmitCard)
from .forms import ExamForm, ExamScheduleForm, QuestionBankForm, ExamMarksForm

# ==================== DASHBOARD ====================

@login_required
def exam_dashboard(request):
    """Examination dashboard"""
    total_exams = Exam.objects.count()
    upcoming_exams = Exam.objects.filter(start_date__gte=timezone.now().date()).count()
    completed_exams = Exam.objects.filter(end_date__lt=timezone.now().date()).count()
    
    recent_exams = Exam.objects.all().order_by('-created_at')[:5]
    
    context = {
        'total_exams': total_exams,
        'upcoming_exams': upcoming_exams,
        'completed_exams': completed_exams,
        'recent_exams': recent_exams,
    }
    return render(request, 'examinations/dashboard.html', context)


# ==================== EXAM MANAGEMENT ====================

@login_required
def exam_list(request):
    """List all exams"""
    exams = Exam.objects.all().order_by('-start_date')
    
    search = request.GET.get('search', '')
    if search:
        exams = exams.filter(Q(name__icontains=search))
    
    context = {
        'exams': exams,
        'total_exams': exams.count(),
    }
    return render(request, 'examinations/exam_list.html', context)


@login_required
def exam_add(request):
    """Add new exam"""
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            exam = form.save(commit=False)
            exam.created_by = request.user
            exam.save()
            messages.success(request, f'Exam "{exam.name}" created successfully!')
            return redirect('examinations:exam_detail', pk=exam.pk)
    else:
        form = ExamForm()
    
    return render(request, 'examinations/exam_form.html', {'form': form, 'title': 'Add New Exam'})


@login_required
def exam_detail(request, pk):
    """Exam details"""
    exam = get_object_or_404(Exam, pk=pk)
    schedules = exam.schedules.select_related('subject', 'invigilator').all()
    
    context = {
        'exam': exam,
        'schedules': schedules,
        'total_schedules': schedules.count(),
    }
    return render(request, 'examinations/exam_detail.html', context)


@login_required
def exam_update(request, pk):
    """Update exam"""
    exam = get_object_or_404(Exam, pk=pk)
    
    if request.method == 'POST':
        form = ExamForm(request.POST, instance=exam)
        if form.is_valid():
            form.save()
            messages.success(request, 'Exam updated successfully!')
            return redirect('examinations:exam_detail', pk=exam.pk)
    else:
        form = ExamForm(instance=exam)
    
    return render(request, 'examinations/exam_form.html', {'form': form, 'title': 'Update Exam'})


@login_required
def exam_delete(request, pk):
    """Delete exam"""
    exam = get_object_or_404(Exam, pk=pk)
    
    if request.method == 'POST':
        exam.delete()
        messages.success(request, 'Exam deleted successfully!')
        return redirect('examinations:exam_list')
    
    return render(request, 'examinations/exam_confirm_delete.html', {'exam': exam})


# ==================== EXAM SCHEDULE ====================

@login_required
def schedule_add(request, exam_id):
    """Add exam schedule"""
    exam = get_object_or_404(Exam, pk=exam_id)
    
    if request.method == 'POST':
        form = ExamScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save()
            messages.success(request, 'Exam schedule added successfully!')
            return redirect('examinations:exam_detail', pk=exam.pk)
    else:
        form = ExamScheduleForm(initial={'exam': exam})
    
    return render(request, 'examinations/schedule_form.html', {
        'form': form, 
        'exam': exam,
        'title': 'Add Exam Schedule'
    })


@login_required
def schedule_update(request, pk):
    """Update exam schedule"""
    schedule = get_object_or_404(ExamSchedule, pk=pk)
    
    if request.method == 'POST':
        form = ExamScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            form.save()
            messages.success(request, 'Schedule updated successfully!')
            return redirect('examinations:exam_detail', pk=schedule.exam.pk)
    else:
        form = ExamScheduleForm(instance=schedule)
    
    return render(request, 'examinations/schedule_form.html', {
        'form': form,
        'title': 'Update Schedule'
    })


@login_required
def schedule_delete(request, pk):
    """Delete schedule"""
    schedule = get_object_or_404(ExamSchedule, pk=pk)
    exam_id = schedule.exam.pk
    
    if request.method == 'POST':
        schedule.delete()
        messages.success(request, 'Schedule deleted successfully!')
        return redirect('examinations:exam_detail', pk=exam_id)
    
    return render(request, 'examinations/schedule_confirm_delete.html', {'schedule': schedule})


# ==================== QUESTION BANK ====================

@login_required
def question_bank(request):
    """Question bank list"""
    questions = QuestionBank.objects.select_related('subject').filter(is_active=True)
    
    # Filters
    subject_filter = request.GET.get('subject', '')
    class_filter = request.GET.get('class', '')
    type_filter = request.GET.get('type', '')
    
    if subject_filter:
        questions = questions.filter(subject_id=subject_filter)
    if class_filter:
        questions = questions.filter(class_name=class_filter)
    if type_filter:
        questions = questions.filter(question_type=type_filter)
    
    context = {
        'questions': questions,
        'total_questions': questions.count(),
    }
    return render(request, 'examinations/question_bank.html', context)


@login_required
def question_add(request):
    """Add question to bank"""
    if request.method == 'POST':
        form = QuestionBankForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.created_by = request.user
            question.save()
            messages.success(request, 'Question added successfully!')
            return redirect('examinations:question_bank')
    else:
        form = QuestionBankForm()
    
    return render(request, 'examinations/question_form.html', {'form': form, 'title': 'Add Question'})


@login_required
def question_update(request, pk):
    """Update question"""
    question = get_object_or_404(QuestionBank, pk=pk)
    
    if request.method == 'POST':
        form = QuestionBankForm(request.POST, instance=question)
        if form.is_valid():
            form.save()
            messages.success(request, 'Question updated successfully!')
            return redirect('examinations:question_bank')
    else:
        form = QuestionBankForm(instance=question)
    
    return render(request, 'examinations/question_form.html', {'form': form, 'title': 'Update Question'})


@login_required
def question_delete(request, pk):
    """Delete question"""
    question = get_object_or_404(QuestionBank, pk=pk)
    
    if request.method == 'POST':
        question.delete()
        messages.success(request, 'Question deleted successfully!')
        return redirect('examinations:question_bank')
    
    return render(request, 'examinations/question_confirm_delete.html', {'question': question})


# ==================== ONLINE TEST ====================

@login_required
def create_online_test(request, schedule_id):
    """Create online test from schedule"""
    schedule = get_object_or_404(ExamSchedule, pk=schedule_id)
    
    if request.method == 'POST':
        # Get questions from question bank
        question_ids = request.POST.getlist('questions')
        
        # Create online test
        online_test = OnlineTest.objects.create(
            exam_schedule=schedule,
            randomize_questions=request.POST.get('randomize') == 'on',
            show_result_immediately=request.POST.get('show_result') == 'on',
        )
        
        # Add questions to test
        for i, q_id in enumerate(question_ids, 1):
            question = QuestionBank.objects.get(pk=q_id)
            OnlineTestQuestion.objects.create(
                online_test=online_test,
                question=question,
                question_order=i
            )
        
        messages.success(request, 'Online test created successfully!')
        return redirect('examinations:exam_detail', pk=schedule.exam.pk)
    
    # Get available questions
    questions = QuestionBank.objects.filter(
        subject=schedule.subject,
        class_name=schedule.class_name,
        question_type='mcq',
        is_active=True
    )
    
    context = {
        'schedule': schedule,
        'questions': questions,
    }
    return render(request, 'examinations/create_online_test.html', context)


@login_required
def student_test_list(request):
    """List of tests for student"""
    if request.user.user_type != 'student':
        messages.error(request, 'Only students can access this page!')
        return redirect('accounts:dashboard')
    
    student = request.user.student_profile
    
    # Get schedules for student's class
    schedules = ExamSchedule.objects.filter(
        class_name=student.class_name,
        section=student.section,
        online_test__isnull=False
    ).select_related('exam', 'subject', 'online_test')
    
    context = {
        'schedules': schedules,
    }
    return render(request, 'examinations/student_test_list.html', context)


@login_required
def take_test(request, test_id):
    """Take online test"""
    online_test = get_object_or_404(OnlineTest, pk=test_id)
    student = request.user.student_profile
    
    # Check if already attempted
    attempt, created = StudentTestAttempt.objects.get_or_create(
        online_test=online_test,
        student=student,
        defaults={
            'total_marks': online_test.exam_schedule.total_marks,
            'status': 'not_started'
        }
    )
    
    if attempt.status == 'submitted':
        messages.info(request, 'You have already submitted this test!')
        return redirect('examinations:test_result', attempt_id=attempt.pk)
    
    # Start test
    if created or attempt.status == 'not_started':
        attempt.start_time = timezone.now()
        attempt.status = 'in_progress'
        attempt.save()
    
    # Get questions
    test_questions = online_test.test_questions.select_related('question').all()
    
    if request.method == 'POST':
        # Save answers
        for tq in test_questions:
            answer_key = f'question_{tq.question.pk}'
            selected = request.POST.get(answer_key)
            
            if selected:
                is_correct = selected == tq.question.correct_option
                
                StudentTestAnswer.objects.update_or_create(
                    attempt=attempt,
                    question=tq.question,
                    defaults={
                        'selected_option': selected,
                        'is_correct': is_correct,
                        'marks_obtained': tq.question.marks if is_correct else 0
                    }
                )
        
        # Submit test
        attempt.end_time = timezone.now()
        attempt.status = 'submitted'
        attempt.calculate_score()
        
        messages.success(request, 'Test submitted successfully!')
        return redirect('examinations:test_result', attempt_id=attempt.pk)
    
    context = {
        'online_test': online_test,
        'attempt': attempt,
        'test_questions': test_questions,
        'duration': online_test.exam_schedule.duration_minutes,
    }
    return render(request, 'examinations/take_test.html', context)


@login_required
def test_result(request, attempt_id):
    """View test result"""
    attempt = get_object_or_404(StudentTestAttempt, pk=attempt_id)
    answers = attempt.answers.select_related('question').all()
    
    context = {
        'attempt': attempt,
        'answers': answers,
    }
    return render(request, 'examinations/test_result.html', context)


# ==================== MARKS ENTRY ====================

@login_required
def marks_entry(request, schedule_id):
    """Enter marks for students"""
    schedule = get_object_or_404(ExamSchedule, pk=schedule_id)
    
    students = Student.objects.filter(
        class_name=schedule.class_name,
        section=schedule.section,
        is_active=True
    ).select_related('user')
    
    if request.method == 'POST':
        for student in students:
            marks_key = f'marks_{student.pk}'
            absent_key = f'absent_{student.pk}'
            remarks_key = f'remarks_{student.pk}'
            
            marks = request.POST.get(marks_key)
            is_absent = absent_key in request.POST
            remarks = request.POST.get(remarks_key, '')
            
            if marks or is_absent:
                ExamMarks.objects.update_or_create(
                    exam_schedule=schedule,
                    student=student,
                    defaults={
                        'marks_obtained': float(marks) if marks else 0,
                        'is_absent': is_absent,
                        'remarks': remarks,
                        'entered_by': request.user
                    }
                )
        
        messages.success(request, 'Marks entered successfully!')
        return redirect('examinations:exam_detail', pk=schedule.exam.pk)
    
    # Get existing marks
    existing_marks = {
        mark.student_id: mark 
        for mark in ExamMarks.objects.filter(exam_schedule=schedule)
    }
    
    context = {
        'schedule': schedule,
        'students': students,
        'existing_marks': existing_marks,
    }
    return render(request, 'examinations/marks_entry.html', context)


# ==================== RESULTS ====================

@login_required
def generate_results(request, exam_id):
    """Generate final results for exam"""
    exam = get_object_or_404(Exam, pk=exam_id)
    
    if request.method == 'POST':
        # Get all students who appeared in this exam
        student_marks = ExamMarks.objects.filter(
            exam_schedule__exam=exam
        ).values('student').annotate(
            total_obtained=Sum('marks_obtained'),
            total_max=Sum('exam_schedule__total_marks')
        )
        
        for sm in student_marks:
            student = Student.objects.get(pk=sm['student'])
            total_obtained = sm['total_obtained']
            total_max = sm['total_max']
            
            if total_max > 0:
                percentage = (total_obtained / total_max) * 100
            else:
                percentage = 0
            
            # Calculate grade
            if percentage >= 90:
                grade = 'A+'
            elif percentage >= 80:
                grade = 'A'
            elif percentage >= 70:
                grade = 'B+'
            elif percentage >= 60:
                grade = 'B'
            elif percentage >= 50:
                grade = 'C'
            elif percentage >= 40:
                grade = 'D'
            else:
                grade = 'F'
            
            # Determine pass/fail
            result_status = 'pass' if percentage >= 40 else 'fail'
            
            Result.objects.update_or_create(
                exam=exam,
                student=student,
                defaults={
                    'total_marks_obtained': total_obtained,
                    'total_max_marks': total_max,
                    'percentage': percentage,
                    'grade': grade,
                    'result_status': result_status
                }
            )
        
        # Calculate ranks
        results = Result.objects.filter(exam=exam).order_by('-percentage')
        for rank, result in enumerate(results, 1):
            result.rank = rank
            result.save()
        
        # Mark exam as results published
        exam.result_published = True
        exam.save()
        
        messages.success(request, 'Results generated successfully!')
        return redirect('examinations:result_list', exam_id=exam.pk)
    
    return render(request, 'examinations/generate_results.html', {'exam': exam})


@login_required
def result_list(request, exam_id):
    """List results for exam"""
    exam = get_object_or_404(Exam, pk=exam_id)
    results = exam.results.select_related('student__user').all()
    
    # Filters
    class_filter = request.GET.get('class', '')
    if class_filter:
        results = results.filter(student__class_name=class_filter)
    
    context = {
        'exam': exam,
        'results': results,
    }
    return render(request, 'examinations/result_list.html', context)


@login_required
def student_result(request, result_id):
    """Individual student result"""
    result = get_object_or_404(Result, pk=result_id)
    
    # Get subject-wise marks
    subject_marks = ExamMarks.objects.filter(
        exam_schedule__exam=result.exam,
        student=result.student
    ).select_related('exam_schedule__subject')
    
    context = {
        'result': result,
        'subject_marks': subject_marks,
    }
    return render(request, 'examinations/student_result.html', context)


@login_required
def report_card_pdf(request, result_id):
    """Generate PDF report card"""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    
    result = get_object_or_404(Result, pk=result_id)
    subject_marks = ExamMarks.objects.filter(
        exam_schedule__exam=result.exam,
        student=result.student
    ).select_related('exam_schedule__subject')
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="report_card_{result.student.admission_number}.pdf"'
    
    doc = SimpleDocTemplate(response, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=1
    )
    elements.append(Paragraph("REPORT CARD", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Student Info
    student_data = [
        ['Student Name:', result.student.user.get_full_name()],
        ['Admission No:', result.student.admission_number],
        ['Class:', f"{result.student.class_name} - {result.student.section}"],
        ['Roll No:', result.student.roll_number],
        ['Exam:', result.exam.name],
        ['Academic Year:', result.exam.academic_year],
    ]
    
    student_table = Table(student_data, colWidths=[2*inch, 4*inch])
    student_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(student_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Marks Table
    marks_data = [['Subject', 'Max Marks', 'Obtained', 'Grade', 'Status']]
    
    for mark in subject_marks:
        marks_data.append([
            mark.exam_schedule.subject.name,
            str(mark.exam_schedule.total_marks),
            str(mark.marks_obtained) if not mark.is_absent else 'AB',
            mark.grade,
            'Pass' if mark.pass_status else 'Fail'
        ])
    
    # Add total row
    marks_data.append(['TOTAL', str(result.total_max_marks), str(result.total_marks_obtained), result.grade, result.result_status.upper()])
    
    marks_table = Table(marks_data, colWidths=[2.5*inch, 1*inch, 1*inch, 0.8*inch, 1*inch])
    marks_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, -1), (-1, -1), colors.beige),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(marks_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Summary
    summary_data = [
        ['Total Marks:', f"{result.total_marks_obtained} / {result.total_max_marks}"],
        ['Percentage:', f"{result.percentage:.2f}%"],
        ['Grade:', result.grade],
        ['Rank:', f"{result.rank} / {Result.objects.filter(exam=result.exam).count()}"],
        ['Result:', result.result_status.upper()],
    ]
    
    summary_table = Table(summary_data, colWidths=[2*inch, 4*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 14),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.red if result.result_status == 'fail' else colors.green),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.5*inch))
    
    # Signature
    elements.append(Paragraph("Principal's Signature: ___________________", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph(f"Date: {result.generated_at.strftime('%d-%m-%Y')}", styles['Normal']))
    
    doc.build(elements)
    return response


# ==================== ADMIT CARDS ====================

@login_required
def generate_admit_cards(request, exam_id):
    """Generate admit cards for exam"""
    exam = get_object_or_404(Exam, pk=exam_id)
    
    if request.method == 'POST':
        class_name = request.POST.get('class_name')
        section = request.POST.get('section')
        
        students = Student.objects.filter(
            class_name=class_name,
            section=section,
            is_active=True
        )
        
        count = 0
        for student in students:
            AdmitCard.objects.get_or_create(
                exam=exam,
                student=student,
                defaults={
                    'instructions': 'Please bring this admit card on exam day.'
                }
            )
            count += 1
        
        messages.success(request, f'Admit cards generated for {count} students!')
        return redirect('examinations:exam_detail', pk=exam.pk)
    
    return render(request, 'examinations/generate_admit_cards.html', {'exam': exam})


@login_required
def admit_card_view(request, card_id):
    """View admit card"""
    admit_card = get_object_or_404(AdmitCard, pk=card_id)
    schedules = admit_card.exam.schedules.filter(
        class_name=admit_card.student.class_name,
        section=admit_card.student.section
    )
    
    context = {
        'admit_card': admit_card,
        'schedules': schedules,
    }
    return render(request, 'examinations/admit_card.html', context)


@login_required
def admit_card_pdf(request, card_id):
    """Generate admit card PDF"""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    
    admit_card = get_object_or_404(AdmitCard, pk=card_id)
    schedules = admit_card.exam.schedules.filter(
        class_name=admit_card.student.class_name,
        section=admit_card.student.section
    ).order_by('exam_date', 'start_time')
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="admit_card_{admit_card.admit_card_number}.pdf"'
    
    doc = SimpleDocTemplate(response, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    elements.append(Paragraph("ADMIT CARD", styles['Title']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Student Info
    student_data = [
        ['Admit Card No:', admit_card.admit_card_number],
        ['Student Name:', admit_card.student.user.get_full_name()],
        ['Admission No:', admit_card.student.admission_number],
        ['Class:', f"{admit_card.student.class_name} - {admit_card.student.section}"],
        ['Roll No:', admit_card.student.roll_number],
        ['Exam:', admit_card.exam.name],
    ]
    
    student_table = Table(student_data, colWidths=[2*inch, 4*inch])
    student_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
    ]))
    elements.append(student_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Exam Schedule
    elements.append(Paragraph("EXAM SCHEDULE", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    
    schedule_data = [['Date', 'Subject', 'Time', 'Duration', 'Room']]
    for schedule in schedules:
        schedule_data.append([
            schedule.exam_date.strftime('%d-%m-%Y'),
            schedule.subject.name,
            f"{schedule.start_time.strftime('%H:%M')} - {schedule.end_time.strftime('%H:%M')}",
            schedule.duration_display,
            schedule.room_number or 'TBA'
        ])
    
    schedule_table = Table(schedule_data, colWidths=[1.2*inch, 2*inch, 1.5*inch, 1*inch, 0.8*inch])
    schedule_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(schedule_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Instructions
    elements.append(Paragraph("INSTRUCTIONS", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    elements.append(Paragraph("1. Students must bring this admit card to the examination hall.", styles['Normal']))
    elements.append(Paragraph("2. Mobile phones and electronic devices are strictly prohibited.", styles['Normal']))
    elements.append(Paragraph("3. Students should reach the exam hall 15 minutes before the scheduled time.", styles['Normal']))
    elements.append(Paragraph("4. Students must carry valid ID proof.", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Signature
    elements.append(Paragraph("Director's Signature: ___________________", styles['Normal']))
    
    doc.build(elements)
    return response