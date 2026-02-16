from django import forms
from .models import (Exam, ExamSchedule, QuestionBank, OnlineTest, 
                     ExamMarks, Result, AdmitCard)
from teachers.models import Subject, Teacher

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['name', 'exam_type', 'academic_year', 'start_date', 'end_date', 
                  'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'exam_type': forms.Select(attrs={'class': 'form-select'}),
            'academic_year': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '2024-25'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ExamScheduleForm(forms.ModelForm):
    class Meta:
        model = ExamSchedule
        fields = ['exam', 'subject', 'class_name', 'section', 'exam_date', 'start_time', 
                  'end_time', 'duration_minutes', 'total_marks', 'passing_marks', 
                  'room_number', 'invigilator', 'instructions']
        widgets = {
            'exam': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'class_name': forms.TextInput(attrs={'class': 'form-control'}),
            'section': forms.TextInput(attrs={'class': 'form-control'}),
            'exam_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-control'}),
            'total_marks': forms.NumberInput(attrs={'class': 'form-control'}),
            'passing_marks': forms.NumberInput(attrs={'class': 'form-control'}),
            'room_number': forms.TextInput(attrs={'class': 'form-control'}),
            'invigilator': forms.Select(attrs={'class': 'form-select'}),
            'instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class QuestionBankForm(forms.ModelForm):
    class Meta:
        model = QuestionBank
        fields = ['subject', 'class_name', 'question_text', 'question_type', 'difficulty', 
                  'marks', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_option',
                  'correct_answer', 'explanation', 'is_active']
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'class_name': forms.TextInput(attrs={'class': 'form-control'}),
            'question_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'question_type': forms.Select(attrs={'class': 'form-select', 'onchange': 'toggleQuestionFields()'}),
            'difficulty': forms.Select(attrs={'class': 'form-select'}),
            'marks': forms.NumberInput(attrs={'class': 'form-control'}),
            'option_a': forms.TextInput(attrs={'class': 'form-control'}),
            'option_b': forms.TextInput(attrs={'class': 'form-control'}),
            'option_c': forms.TextInput(attrs={'class': 'form-control'}),
            'option_d': forms.TextInput(attrs={'class': 'form-control'}),
            'correct_option': forms.Select(attrs={'class': 'form-select'}, choices=[
                ('', 'Select'),
                ('A', 'Option A'),
                ('B', 'Option B'),
                ('C', 'Option C'),
                ('D', 'Option D'),
            ]),
            'correct_answer': forms.Select(attrs={'class': 'form-select'}, choices=[
                ('', 'Select'),
                ('True', 'True'),
                ('False', 'False'),
            ]),
            'explanation': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ExamMarksForm(forms.ModelForm):
    class Meta:
        model = ExamMarks
        fields = ['marks_obtained', 'is_absent', 'remarks']
        widgets = {
            'marks_obtained': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_absent': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }