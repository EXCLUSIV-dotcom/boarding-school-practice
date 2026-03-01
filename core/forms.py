from django import forms
from .models import Resident, Lesson, MedicalRecord, Room, Activity

class ResidentForm(forms.ModelForm):
    class Meta:
        model = Resident
        fields = ['full_name', 'birth_date', 'diagnosis', 'admission_date', 'status', 'room']
        widgets = {
            # Явно указываем тип date и формат YYYY-MM-DD (стандарт HTML5)
            'birth_date': forms.DateInput(attrs={'type': 'date', 'format': '%Y-%m-%d'}),
            'admission_date': forms.DateInput(attrs={'type': 'date', 'format': '%Y-%m-%d'}),
            'diagnosis': forms.Textarea(attrs={'rows': 3}),
            # Для статуса можно оставить стандартный select
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Дополнительная страховка: форматируем начальные значения, если они есть
        if self.instance and self.instance.pk:
            if self.instance.birth_date:
                self.fields['birth_date'].widget.format = '%Y-%m-%d'
            if self.instance.admission_date:
                self.fields['admission_date'].widget.format = '%Y-%m-%d'

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        # ЗАМЕНА: lesson_type -> activity
        fields = ['resident', 'staff', 'activity', 'lesson_date', 'notes']
        widgets = {
            'lesson_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = ['resident', 'record_date', 'description', 'doctor_name']
        widgets = {
            'record_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['room_number', 'capacity', 'floor', 'is_available']
        widgets = {
            'room_number': forms.TextInput(attrs={'class': 'form-control'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control'}),
            'floor': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_available': forms.CheckboxInput(), # Чекбокс для доступности
        }