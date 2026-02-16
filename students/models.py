from django.db import models
from accounts.models import User

class Student(models.Model):
    BLOOD_GROUP_CHOICES = (
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    )
    
    GENDER_CHOICES = (
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    )
    
    # Basic Info
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    admission_number = models.CharField(max_length=20, unique=True)
    roll_number = models.CharField(max_length=10)
    admission_date = models.DateField()
    
    # Personal Info
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='male')  # ✅ Default added
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES, blank=True)
    nationality = models.CharField(max_length=50, default='Indian')
    religion = models.CharField(max_length=50, blank=True)
    category = models.CharField(max_length=20, blank=True)
    
    # Academic Info
    class_name = models.CharField(max_length=20)
    section = models.CharField(max_length=5)
    academic_year = models.CharField(max_length=10, default='2024-25')  # ✅ Default added
    
    # Parent/Guardian Info
    father_name = models.CharField(max_length=100)
    father_phone = models.CharField(max_length=15)
    father_occupation = models.CharField(max_length=100, blank=True)
    
    mother_name = models.CharField(max_length=100, blank=True)  # ✅ Made optional
    mother_phone = models.CharField(max_length=15, blank=True)
    mother_occupation = models.CharField(max_length=100, blank=True)
    
    guardian_name = models.CharField(max_length=100, blank=True)
    guardian_phone = models.CharField(max_length=15, blank=True)
    guardian_relation = models.CharField(max_length=50, blank=True)
    
    # Medical Info
    health_issues = models.TextField(blank=True)
    allergies = models.TextField(blank=True)
    
    # Address
    current_address = models.TextField()
    permanent_address = models.TextField(blank=True)
    
    # Documents
    birth_certificate = models.FileField(upload_to='student_documents/', blank=True, null=True)
    transfer_certificate = models.FileField(upload_to='student_documents/', blank=True, null=True)
    aadhar_card = models.FileField(upload_to='student_documents/', blank=True, null=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['class_name', 'section', 'roll_number']
        verbose_name = 'Student'
        verbose_name_plural = 'Students'
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.admission_number}"
    
    def get_full_class(self):
        return f"Class {self.class_name} - Section {self.section}"


class StudentAttendance(models.Model):
    STATUS_CHOICES = (
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('half_day', 'Half Day'),
    )
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    remarks = models.TextField(blank=True)
    marked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date']
        unique_together = ['student', 'date']
    
    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.date} - {self.status}"