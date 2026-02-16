from django.db import models
from accounts.models import User
from students.models import Student
from teachers.models import Teacher, Subject
from datetime import timedelta

class Exam(models.Model):
    """Main Exam (Mid-term, Final, etc.)"""
    EXAM_TYPE_CHOICES = (
        ('unit_test', 'Unit Test'),
        ('mid_term', 'Mid Term'),
        ('final', 'Final Exam'),
        ('quarterly', 'Quarterly'),
        ('half_yearly', 'Half Yearly'),
        ('annual', 'Annual'),
    )
    
    name = models.CharField(max_length=200)
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPE_CHOICES)
    academic_year = models.CharField(max_length=10)
    start_date = models.DateField()
    end_date = models.DateField()
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    result_published = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-start_date']
    
    def __str__(self):
        return f"{self.name} - {self.academic_year}"


class ExamSchedule(models.Model):
    """Subject-wise exam schedule"""
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='schedules')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    class_name = models.CharField(max_length=20)
    section = models.CharField(max_length=5)
    exam_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    duration_minutes = models.IntegerField(help_text="Duration in minutes")
    total_marks = models.IntegerField()
    passing_marks = models.IntegerField()
    room_number = models.CharField(max_length=50, blank=True)
    invigilator = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True)
    instructions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['exam_date', 'start_time']
        unique_together = ['exam', 'subject', 'class_name', 'section']
    
    def __str__(self):
        return f"{self.exam.name} - {self.subject.name} - Class {self.class_name}"
    
    @property
    def duration_display(self):
        hours = self.duration_minutes // 60
        mins = self.duration_minutes % 60
        if hours > 0:
            return f"{hours}h {mins}m"
        return f"{mins}m"


class QuestionBank(models.Model):
    """Question bank for online tests"""
    QUESTION_TYPE_CHOICES = (
        ('mcq', 'Multiple Choice'),
        ('true_false', 'True/False'),
        ('short', 'Short Answer'),
        ('long', 'Long Answer'),
    )
    
    DIFFICULTY_CHOICES = (
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    )
    
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='questions')
    class_name = models.CharField(max_length=20)
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPE_CHOICES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='medium')
    marks = models.IntegerField(default=1)
    
    # For MCQ
    option_a = models.CharField(max_length=500, blank=True)
    option_b = models.CharField(max_length=500, blank=True)
    option_c = models.CharField(max_length=500, blank=True)
    option_d = models.CharField(max_length=500, blank=True)
    correct_option = models.CharField(max_length=1, blank=True, help_text="A, B, C, or D")
    
    # For True/False
    correct_answer = models.CharField(max_length=10, blank=True, help_text="True or False")
    
    explanation = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.subject.name} - {self.question_text[:50]}"


class OnlineTest(models.Model):
    """Online MCQ Test"""
    exam_schedule = models.OneToOneField(ExamSchedule, on_delete=models.CASCADE, related_name='online_test')
    is_active = models.BooleanField(default=True)
    show_result_immediately = models.BooleanField(default=False)
    randomize_questions = models.BooleanField(default=True)
    allow_review = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Online Test - {self.exam_schedule}"


class OnlineTestQuestion(models.Model):
    """Questions in online test"""
    online_test = models.ForeignKey(OnlineTest, on_delete=models.CASCADE, related_name='test_questions')
    question = models.ForeignKey(QuestionBank, on_delete=models.CASCADE)
    question_order = models.IntegerField()
    
    class Meta:
        ordering = ['question_order']
        unique_together = ['online_test', 'question']
    
    def __str__(self):
        return f"{self.online_test} - Q{self.question_order}"


class StudentTestAttempt(models.Model):
    """Student's test attempt"""
    STATUS_CHOICES = (
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('submitted', 'Submitted'),
        ('auto_submitted', 'Auto Submitted'),
    )
    
    online_test = models.ForeignKey(OnlineTest, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='test_attempts')
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_marks = models.IntegerField()
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['online_test', 'student']
    
    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.online_test}"
    
    def calculate_score(self):
        """Calculate test score"""
        correct_answers = self.answers.filter(is_correct=True).count()
        total_questions = self.answers.count()
        
        if total_questions > 0:
            self.score = (correct_answers / total_questions) * self.total_marks
            self.percentage = (correct_answers / total_questions) * 100
        else:
            self.score = 0
            self.percentage = 0
        
        self.save()


class StudentTestAnswer(models.Model):
    """Student's answer to test question"""
    attempt = models.ForeignKey(StudentTestAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(QuestionBank, on_delete=models.CASCADE)
    selected_option = models.CharField(max_length=1, blank=True)
    answer_text = models.TextField(blank=True)
    is_correct = models.BooleanField(default=False)
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    answered_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.attempt.student.user.get_full_name()} - {self.question.question_text[:30]}"


class ExamMarks(models.Model):
    """Student marks for exams"""
    exam_schedule = models.ForeignKey(ExamSchedule, on_delete=models.CASCADE, related_name='marks')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='exam_marks')
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    is_absent = models.BooleanField(default=False)
    remarks = models.TextField(blank=True)
    entered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['exam_schedule', 'student']
    
    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.exam_schedule}"
    
    @property
    def percentage(self):
        if self.exam_schedule.total_marks > 0:
            return (self.marks_obtained / self.exam_schedule.total_marks) * 100
        return 0
    
    @property
    def grade(self):
        """Calculate grade based on percentage"""
        percent = self.percentage
        if percent >= 90:
            return 'A+'
        elif percent >= 80:
            return 'A'
        elif percent >= 70:
            return 'B+'
        elif percent >= 60:
            return 'B'
        elif percent >= 50:
            return 'C'
        elif percent >= 40:
            return 'D'
        else:
            return 'F'
    
    @property
    def pass_status(self):
        return self.marks_obtained >= self.exam_schedule.passing_marks


class Result(models.Model):
    """Final result for student"""
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='results')
    total_marks_obtained = models.DecimalField(max_digits=7, decimal_places=2)
    total_max_marks = models.IntegerField()
    percentage = models.DecimalField(max_digits=5, decimal_places=2)
    grade = models.CharField(max_length=5)
    rank = models.IntegerField(null=True, blank=True)
    result_status = models.CharField(max_length=20, choices=(
        ('pass', 'Pass'),
        ('fail', 'Fail'),
        ('promoted', 'Promoted'),
        ('detained', 'Detained'),
    ))
    remarks = models.TextField(blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['exam', 'student']
        ordering = ['-percentage']
    
    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.exam.name}"


class AdmitCard(models.Model):
    """Admit card for students"""
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='admit_cards')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='admit_cards')
    admit_card_number = models.CharField(max_length=50, unique=True)
    issued_date = models.DateField(auto_now_add=True)
    instructions = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['exam', 'student']
    
    def __str__(self):
        return f"{self.admit_card_number} - {self.student.user.get_full_name()}"
    
    def save(self, *args, **kwargs):
        if not self.admit_card_number:
            # Generate admit card number
            year = self.exam.start_date.year
            last_card = AdmitCard.objects.filter(
                admit_card_number__startswith=f'ADM{year}'
            ).order_by('-id').first()
            
            if last_card:
                last_num = int(last_card.admit_card_number[-6:])
                new_num = last_num + 1
            else:
                new_num = 1
            
            self.admit_card_number = f'ADM{year}{new_num:06d}'
        
        super().save(*args, **kwargs)