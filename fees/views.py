from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.http import HttpResponse
from datetime import date, timedelta
from students.models import Student
from .models import (FeeCategory, FeeStructure, StudentFee, FeePayment, 
                     FeeInstallment, FeeDiscount, FeeReminder)
from .forms import (FeeCategoryForm, FeeStructureForm, StudentFeeForm, 
                    FeePaymentForm, FeeDiscountForm, BulkFeeAssignmentForm)

# ==================== DASHBOARD ====================

@login_required
def fee_dashboard(request):
    """Fee management dashboard"""
    total_revenue = FeePayment.objects.filter(status='completed').aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    total_pending = StudentFee.objects.aggregate(
        total=Sum('final_amount')
    )['total'] or 0
    
    total_paid = FeePayment.objects.filter(status='completed').aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    pending_amount = total_pending - total_paid
    
    # Recent payments
    recent_payments = FeePayment.objects.select_related(
        'student_fee__student__user'
    ).filter(status='completed').order_by('-payment_date')[:10]
    
    # Overdue payments
    overdue_count = FeeInstallment.objects.filter(
        status='pending',
        due_date__lt=date.today()
    ).count()
    
    context = {
        'total_revenue': total_revenue,
        'pending_amount': pending_amount,
        'total_paid': total_paid,
        'recent_payments': recent_payments,
        'overdue_count': overdue_count,
    }
    return render(request, 'fees/dashboard.html', context)


# ==================== FEE CATEGORY VIEWS ====================

@login_required
def category_list(request):
    """List all fee categories"""
    categories = FeeCategory.objects.all()
    
    search = request.GET.get('search', '')
    if search:
        categories = categories.filter(name__icontains=search)
    
    context = {
        'categories': categories,
        'total_categories': categories.count(),
    }
    return render(request, 'fees/category_list.html', context)


@login_required
def category_add(request):
    """Add new fee category"""
    if request.method == 'POST':
        form = FeeCategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'Fee category "{category.name}" added successfully!')
            return redirect('fees:category_list')
    else:
        form = FeeCategoryForm()
    
    return render(request, 'fees/category_form.html', {'form': form, 'title': 'Add Fee Category'})


@login_required
def category_update(request, pk):
    """Update fee category"""
    category = get_object_or_404(FeeCategory, pk=pk)
    
    if request.method == 'POST':
        form = FeeCategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Fee category updated successfully!')
            return redirect('fees:category_list')
    else:
        form = FeeCategoryForm(instance=category)
    
    return render(request, 'fees/category_form.html', {'form': form, 'title': 'Update Fee Category'})


@login_required
def category_delete(request, pk):
    """Delete fee category"""
    category = get_object_or_404(FeeCategory, pk=pk)
    
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Fee category deleted successfully!')
        return redirect('fees:category_list')
    
    return render(request, 'fees/category_confirm_delete.html', {'category': category})


# ==================== FEE STRUCTURE VIEWS ====================

@login_required
def structure_list(request):
    """List all fee structures"""
    structures = FeeStructure.objects.select_related('category').filter(is_active=True)
    
    # Filters
    class_filter = request.GET.get('class', '')
    year_filter = request.GET.get('year', '')
    
    if class_filter:
        structures = structures.filter(class_name=class_filter)
    if year_filter:
        structures = structures.filter(academic_year=year_filter)
    
    context = {
        'structures': structures,
        'total_structures': structures.count(),
    }
    return render(request, 'fees/structure_list.html', context)


@login_required
def structure_add(request):
    """Add new fee structure"""
    if request.method == 'POST':
        form = FeeStructureForm(request.POST)
        if form.is_valid():
            structure = form.save()
            messages.success(request, 'Fee structure added successfully!')
            return redirect('fees:structure_list')
    else:
        form = FeeStructureForm()
    
    return render(request, 'fees/structure_form.html', {'form': form, 'title': 'Add Fee Structure'})


@login_required
def structure_update(request, pk):
    """Update fee structure"""
    structure = get_object_or_404(FeeStructure, pk=pk)
    
    if request.method == 'POST':
        form = FeeStructureForm(request.POST, instance=structure)
        if form.is_valid():
            form.save()
            messages.success(request, 'Fee structure updated successfully!')
            return redirect('fees:structure_list')
    else:
        form = FeeStructureForm(instance=structure)
    
    return render(request, 'fees/structure_form.html', {'form': form, 'title': 'Update Fee Structure'})


@login_required
def structure_delete(request, pk):
    """Delete fee structure"""
    structure = get_object_or_404(FeeStructure, pk=pk)
    
    if request.method == 'POST':
        structure.delete()
        messages.success(request, 'Fee structure deleted successfully!')
        return redirect('fees:structure_list')
    
    return render(request, 'fees/structure_confirm_delete.html', {'structure': structure})


# ==================== STUDENT FEE VIEWS ====================

@login_required
def student_fee_list(request):
    """List all student fee assignments"""
    student_fees = StudentFee.objects.select_related(
        'student__user', 'fee_structure__category'
    ).filter(is_active=True)
    
    # Search
    search = request.GET.get('search', '')
    if search:
        student_fees = student_fees.filter(
            Q(student__user__first_name__icontains=search) |
            Q(student__user__last_name__icontains=search) |
            Q(student__admission_number__icontains=search)
        )
    
    # Filter
    class_filter = request.GET.get('class', '')
    if class_filter:
        student_fees = student_fees.filter(student__class_name=class_filter)
    
    context = {
        'student_fees': student_fees,
        'total_fees': student_fees.count(),
    }
    return render(request, 'fees/student_fee_list.html', context)


@login_required
def student_fee_detail(request, pk):
    """Student fee details with payment history"""
    student_fee = get_object_or_404(
        StudentFee.objects.select_related('student__user', 'fee_structure__category'),
        pk=pk
    )
    
    payments = student_fee.payments.filter(status='completed').order_by('-payment_date')
    installments = student_fee.installments.all()
    
    context = {
        'student_fee': student_fee,
        'payments': payments,
        'installments': installments,
    }
    return render(request, 'fees/student_fee_detail.html', context)


@login_required
def student_fee_assign(request):
    """Assign fee to individual student"""
    if request.method == 'POST':
        form = StudentFeeForm(request.POST)
        if form.is_valid():
            student_fee = form.save()
            messages.success(request, f'Fee assigned to {student_fee.student.user.get_full_name()} successfully!')
            return redirect('fees:student_fee_list')
    else:
        form = StudentFeeForm()
    
    return render(request, 'fees/student_fee_form.html', {'form': form, 'title': 'Assign Fee to Student'})


@login_required
def bulk_fee_assignment(request):
    """Bulk fee assignment to class/section"""
    if request.method == 'POST':
        form = BulkFeeAssignmentForm(request.POST)
        if form.is_valid():
            class_name = form.cleaned_data['class_name']
            section = form.cleaned_data['section']
            fee_structure = form.cleaned_data['fee_structure']
            academic_year = form.cleaned_data['academic_year']
            
            # Get all students from class
            students = Student.objects.filter(
                class_name=class_name,
                section=section,
                is_active=True
            )
            
            count = 0
            for student in students:
                # Check if already assigned
                if not StudentFee.objects.filter(
                    student=student,
                    fee_structure=fee_structure,
                    academic_year=academic_year
                ).exists():
                    StudentFee.objects.create(
                        student=student,
                        fee_structure=fee_structure,
                        total_amount=fee_structure.amount,
                        final_amount=fee_structure.amount,
                        academic_year=academic_year
                    )
                    count += 1
            
            messages.success(request, f'Fee assigned to {count} students successfully!')
            return redirect('fees:student_fee_list')
    else:
        form = BulkFeeAssignmentForm()
    
    return render(request, 'fees/bulk_fee_assignment.html', {'form': form})


# ==================== PAYMENT VIEWS ====================

@login_required
def payment_list(request):
    """List all payments"""
    payments = FeePayment.objects.select_related(
        'student_fee__student__user'
    ).order_by('-payment_date')
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        payments = payments.filter(status=status_filter)
    
    # Search
    search = request.GET.get('search', '')
    if search:
        payments = payments.filter(
            Q(receipt_number__icontains=search) |
            Q(student_fee__student__user__first_name__icontains=search) |
            Q(student_fee__student__user__last_name__icontains=search)
        )
    
    context = {
        'payments': payments,
        'total_payments': payments.count(),
    }
    return render(request, 'fees/payment_list.html', context)


@login_required
def payment_collect(request, student_fee_id):
    """Collect fee payment"""
    student_fee = get_object_or_404(StudentFee, pk=student_fee_id)
    
    if request.method == 'POST':
        form = FeePaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.student_fee = student_fee
            payment.collected_by = request.user
            payment.status = 'completed'
            payment.save()
            
            messages.success(request, f'Payment collected successfully! Receipt No: {payment.receipt_number}')
            return redirect('fees:payment_receipt', pk=payment.pk)
    else:
        form = FeePaymentForm(initial={
            'student_fee': student_fee,
            'amount': student_fee.pending_amount,
            'payment_date': date.today()
        })
    
    context = {
        'form': form,
        'student_fee': student_fee,
        'title': 'Collect Fee Payment'
    }
    return render(request, 'fees/payment_form.html', context)


@login_required
def payment_receipt(request, pk):
    """View payment receipt"""
    payment = get_object_or_404(
        FeePayment.objects.select_related('student_fee__student__user'),
        pk=pk
    )
    
    context = {
        'payment': payment,
    }
    return render(request, 'fees/payment_receipt.html', context)


@login_required
def payment_receipt_pdf(request, pk):
    """Generate PDF receipt"""
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
    
    payment = get_object_or_404(
        FeePayment.objects.select_related('student_fee__student__user'),
        pk=pk
    )
    
    # Create PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="receipt_{payment.receipt_number}.pdf"'
    
    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4
    
    # Header
    p.setFont("Helvetica-Bold", 20)
    p.drawString(2*inch, height - 1*inch, "FEE RECEIPT")
    
    # Receipt details
    p.setFont("Helvetica", 12)
    y = height - 2*inch
    
    p.drawString(1*inch, y, f"Receipt No: {payment.receipt_number}")
    y -= 0.3*inch
    p.drawString(1*inch, y, f"Date: {payment.payment_date}")
    y -= 0.5*inch
    
    # Student details
    p.setFont("Helvetica-Bold", 14)
    p.drawString(1*inch, y, "Student Details:")
    p.setFont("Helvetica", 12)
    y -= 0.3*inch
    
    student = payment.student_fee.student
    p.drawString(1*inch, y, f"Name: {student.user.get_full_name()}")
    y -= 0.3*inch
    p.drawString(1*inch, y, f"Admission No: {student.admission_number}")
    y -= 0.3*inch
    p.drawString(1*inch, y, f"Class: {student.class_name} - {student.section}")
    y -= 0.5*inch
    
    # Payment details
    p.setFont("Helvetica-Bold", 14)
    p.drawString(1*inch, y, "Payment Details:")
    p.setFont("Helvetica", 12)
    y -= 0.3*inch
    
    p.drawString(1*inch, y, f"Fee Type: {payment.student_fee.fee_structure.category.name}")
    y -= 0.3*inch
    p.drawString(1*inch, y, f"Amount Paid: ₹{payment.amount}")
    y -= 0.3*inch
    p.drawString(1*inch, y, f"Payment Method: {payment.get_payment_method_display()}")
    y -= 0.3*inch
    if payment.transaction_id:
        p.drawString(1*inch, y, f"Transaction ID: {payment.transaction_id}")
        y -= 0.3*inch
    
    # Footer
    p.drawString(1*inch, 1*inch, "This is a computer generated receipt.")
    
    p.showPage()
    p.save()
    
    return response


# ==================== DISCOUNT VIEWS ====================

@login_required
def discount_list(request):
    """List all discounts"""
    discounts = FeeDiscount.objects.filter(is_active=True)
    
    context = {
        'discounts': discounts,
    }
    return render(request, 'fees/discount_list.html', context)


@login_required
def discount_add(request):
    """Add new discount"""
    if request.method == 'POST':
        form = FeeDiscountForm(request.POST)
        if form.is_valid():
            discount = form.save()
            messages.success(request, f'Discount "{discount.name}" added successfully!')
            return redirect('fees:discount_list')
    else:
        form = FeeDiscountForm()
    
    return render(request, 'fees/discount_form.html', {'form': form, 'title': 'Add Discount'})


# ==================== REPORTS ====================

@login_required
def fee_reports(request):
    """Fee reports and analytics"""
    # Monthly collection
    from django.db.models.functions import TruncMonth
    monthly_collection = FeePayment.objects.filter(
        status='completed'
    ).annotate(
        month=TruncMonth('payment_date')
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('-month')[:12]
    
    # Class-wise pending
    class_wise_pending = StudentFee.objects.values(
        'student__class_name'
    ).annotate(
        total_pending=Sum('final_amount') - Sum('payments__amount')
    ).order_by('student__class_name')
    
    context = {
        'monthly_collection': monthly_collection,
        'class_wise_pending': class_wise_pending,
    }
    return render(request, 'fees/reports.html', context)


@login_required
def defaulter_list(request):
    """List of fee defaulters"""
    # Students with overdue installments
    overdue_installments = FeeInstallment.objects.filter(
        status='pending',
        due_date__lt=date.today()
    ).select_related('student_fee__student__user')
    
    context = {
        'overdue_installments': overdue_installments,
    }
    return render(request, 'fees/defaulter_list.html', context)