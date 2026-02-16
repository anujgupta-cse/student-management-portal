from django.contrib import admin
from .models import (FeeCategory, FeeStructure, StudentFee, FeePayment, 
                     FeeInstallment, FeeDiscount, FeeReminder)

@admin.register(FeeCategory)
class FeeCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name']


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ['class_name', 'category', 'amount', 'frequency', 'academic_year', 'is_active']
    list_filter = ['class_name', 'category', 'frequency', 'academic_year']
    search_fields = ['class_name']


@admin.register(StudentFee)
class StudentFeeAdmin(admin.ModelAdmin):
    list_display = ['student', 'fee_structure', 'total_amount', 'discount_amount', 'final_amount', 'paid_amount', 'pending_amount']
    list_filter = ['academic_year', 'is_active']
    search_fields = ['student__user__first_name', 'student__user__last_name']


@admin.register(FeePayment)
class FeePaymentAdmin(admin.ModelAdmin):
    list_display = ['receipt_number', 'student_fee', 'amount', 'payment_method', 'payment_date', 'status']
    list_filter = ['payment_method', 'status', 'payment_date']
    search_fields = ['receipt_number', 'student_fee__student__user__first_name']
    date_hierarchy = 'payment_date'


@admin.register(FeeDiscount)
class FeeDiscountAdmin(admin.ModelAdmin):
    list_display = ['name', 'discount_type', 'value', 'is_active']
    list_filter = ['discount_type', 'is_active']