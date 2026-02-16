from django.db import models
from accounts.models import User
from students.models import Student
from decimal import Decimal

class FeeCategory(models.Model):
    """Fee Categories like Tuition, Transport, Library etc."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Fee Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class FeeStructure(models.Model):
    """Class-wise fee structure"""
    FREQUENCY_CHOICES = (
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('half_yearly', 'Half Yearly'),
        ('annually', 'Annually'),
    )
    
    class_name = models.CharField(max_length=20)
    academic_year = models.CharField(max_length=10)  # 2024-25
    category = models.ForeignKey(FeeCategory, on_delete=models.CASCADE, related_name='structures')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default='monthly')
    due_day = models.IntegerField(default=10, help_text="Due day of month (1-31)")
    late_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['class_name', 'category']
        unique_together = ['class_name', 'academic_year', 'category']
    
    def __str__(self):
        return f"{self.class_name} - {self.category.name} - ₹{self.amount}"


class StudentFee(models.Model):
    """Individual student fee assignment"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fees')
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_reason = models.CharField(max_length=200, blank=True)
    final_amount = models.DecimalField(max_digits=10, decimal_places=2)
    academic_year = models.CharField(max_length=10)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.fee_structure.category.name}"
    
    def save(self, *args, **kwargs):
        # Auto calculate final amount
        self.final_amount = self.total_amount - self.discount_amount
        super().save(*args, **kwargs)
    
    @property
    def paid_amount(self):
        """Total amount paid by student"""
        return self.payments.filter(status='completed').aggregate(
            total=models.Sum('amount')
        )['total'] or 0
    
    @property
    def pending_amount(self):
        """Remaining amount to be paid"""
        return self.final_amount - self.paid_amount


class FeePayment(models.Model):
    """Fee payment records"""
    PAYMENT_METHOD_CHOICES = (
        ('cash', 'Cash'),
        ('online', 'Online'),
        ('cheque', 'Cheque'),
        ('dd', 'Demand Draft'),
        ('card', 'Card'),
    )
    
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    )
    
    student_fee = models.ForeignKey(StudentFee, on_delete=models.CASCADE, related_name='payments')
    receipt_number = models.CharField(max_length=50, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    payment_date = models.DateField()
    transaction_id = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='completed')
    remarks = models.TextField(blank=True)
    late_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    collected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='collected_payments')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-payment_date', '-created_at']
    
    def __str__(self):
        return f"{self.receipt_number} - {self.student_fee.student.user.get_full_name()} - ₹{self.amount}"
    
    def save(self, *args, **kwargs):
        if not self.receipt_number:
            # Auto generate receipt number
            import datetime
            year = datetime.datetime.now().year
            last_receipt = FeePayment.objects.filter(
                receipt_number__startswith=f'REC{year}'
            ).order_by('-id').first()
            
            if last_receipt:
                last_num = int(last_receipt.receipt_number[-6:])
                new_num = last_num + 1
            else:
                new_num = 1
            
            self.receipt_number = f'REC{year}{new_num:06d}'
        
        super().save(*args, **kwargs)


class FeeInstallment(models.Model):
    """Fee installment plans"""
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('partial', 'Partial'),
    )
    
    student_fee = models.ForeignKey(StudentFee, on_delete=models.CASCADE, related_name='installments')
    installment_number = models.IntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment = models.ForeignKey(FeePayment, on_delete=models.SET_NULL, null=True, blank=True, related_name='installments')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['installment_number']
        unique_together = ['student_fee', 'installment_number']
    
    def __str__(self):
        return f"Installment {self.installment_number} - {self.student_fee.student.user.get_full_name()}"
    
    @property
    def is_overdue(self):
        """Check if installment is overdue"""
        from datetime import date
        return self.status == 'pending' and self.due_date < date.today()


class FeeDiscount(models.Model):
    """Discount and scholarship records"""
    DISCOUNT_TYPE_CHOICES = (
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    )
    
    name = models.CharField(max_length=100)
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE_CHOICES)
    value = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        if self.discount_type == 'percentage':
            return f"{self.name} - {self.value}%"
        return f"{self.name} - ₹{self.value}"
    
    def calculate_discount(self, amount):
        """Calculate discount amount"""
        if self.discount_type == 'percentage':
            return (amount * self.value) / 100
        return self.value


class FeeReminder(models.Model):
    """Fee payment reminders"""
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
    )
    
    student_fee = models.ForeignKey(StudentFee, on_delete=models.CASCADE, related_name='reminders')
    reminder_date = models.DateField()
    message = models.TextField()
    sent_via = models.CharField(max_length=20, choices=(('sms', 'SMS'), ('email', 'Email'), ('both', 'Both')))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-reminder_date']
    
    def __str__(self):
        return f"Reminder for {self.student_fee.student.user.get_full_name()} - {self.reminder_date}"