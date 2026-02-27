from django import forms
from .models import Resident, Staff, Lesson, MedicalRecord

class ResidentForm(forms.ModelForm):
    class Meta:
        model = Resident
        fields = ['full_name', 'birth_date', 'diagnosis', 'admission_date', 'status']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'admission_date': forms.DateInput(attrs={'type': 'date'}),
        }

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['resident', 'staff', 'lesson_type', 'lesson_date', 'notes']
        widgets = {
            'lesson_date': forms.DateInput(attrs={'type': 'date'}),
        }

class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = ['resident', 'record_date', 'description', 'doctor_name']
        widgets = {
            'record_date': forms.DateInput(attrs={'type': 'date'}),
        }