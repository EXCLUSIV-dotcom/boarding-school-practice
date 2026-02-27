# core/models.py
from django.db import models

class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    def __str__(self): return self.name

class Staff(models.Model):
    full_name = models.CharField(max_length=150)
    position = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(unique=True, blank=True)
    def __str__(self): return self.full_name

class Resident(models.Model):
    full_name = models.CharField(max_length=150)
    birth_date = models.DateField()
    diagnosis = models.TextField(blank=True)
    admission_date = models.DateField()
    status = models.CharField(max_length=20, default='активный')
    def __str__(self): return self.full_name

# 👇 ЭТА МОДЕЛЬ ДОЛЖНА БЫТЬ
class UserApp(models.Model):
    username = models.CharField(max_length=100, unique=True)
    password_hash = models.CharField(max_length=64)  # SHA-256
    staff = models.ForeignKey(Staff, null=True, on_delete=models.SET_NULL)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)

    class Meta:
        db_table = 'users'  # ← именно такая таблица уже есть в MySQL

    def __str__(self):
        return self.username

class Lesson(models.Model):
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    lesson_type = models.CharField(max_length=100)
    lesson_date = models.DateField()
    notes = models.TextField(blank=True)

class MedicalRecord(models.Model):
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE)
    record_date = models.DateField()
    description = models.TextField()
    doctor_name = models.CharField(max_length=150, blank=True)