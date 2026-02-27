from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Resident, Lesson, MedicalRecord, UserApp
from .forms import ResidentForm, LessonForm, MedicalRecordForm
import hashlib
from datetime import date, timedelta

# === Авторизация ===
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        try:
            user_app = UserApp.objects.get(username=username)
            hashed_input = hashlib.sha256(password.encode()).hexdigest()
            if hashed_input == user_app.password_hash.strip():
                request.session['user_id'] = user_app.id
                request.session['username'] = user_app.username
                request.session['is_admin'] = (user_app.role.name == 'admin')
                return redirect('home')
            else:
                messages.error(request, 'Неверный логин или пароль.')
        except UserApp.DoesNotExist:
            messages.error(request, 'Неверный логин или пароль.')
    return render(request, 'login.html')

def logout_view(request):
    request.session.flush()
    return redirect('login')

# === Главная страница ===
def home(request):
    residents_count = Resident.objects.count()
    lessons_count = Lesson.objects.count()
    medical_count = MedicalRecord.objects.count()
    return render(request, 'home.html', {
        'residents_count': residents_count,
        'lessons_count': lessons_count,
        'medical_count': medical_count,
    })

# === Воспитанники ===
def resident_list(request):
    query = request.GET.get('q')
    status_filter = request.GET.get('status')
    residents = Resident.objects.all()
    if query:
        residents = residents.filter(full_name__icontains=query)
    if status_filter:
        residents = residents.filter(status=status_filter)
    return render(request, 'residents/list.html', {
        'residents': residents,
        'query': query,
        'status_filter': status_filter,
    })

def resident_create(request):
    if 'user_id' not in request.session:
        return redirect('login')
    if request.method == "POST":
        form = ResidentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('resident_list')
    else:
        form = ResidentForm()
    return render(request, 'residents/form.html', {'form': form, 'title': 'Добавить воспитанника'})

def resident_edit(request, pk):
    if 'user_id' not in request.session:
        return redirect('login')
    from django.shortcuts import get_object_or_404
    resident = get_object_or_404(Resident, pk=pk)
    if request.method == "POST":
        form = ResidentForm(request.POST, instance=resident)
        if form.is_valid():
            form.save()
            return redirect('resident_list')
    else:
        form = ResidentForm(instance=resident)
    return render(request, 'residents/form.html', {'form': form, 'title': 'Редактировать воспитанника'})

def resident_delete(request, pk):
    if 'user_id' not in request.session:
        return redirect('login')
    from django.shortcuts import get_object_or_404
    resident = get_object_or_404(Resident, pk=pk)
    if request.method == "POST":
        resident.delete()
        return redirect('resident_list')
    return render(request, 'residents/confirm_delete.html', {'resident': resident})

# === Занятия ===
def lesson_list(request):
    query = request.GET.get('q')
    type_filter = request.GET.get('type')

    lessons = Lesson.objects.select_related('resident', 'staff')

    if query:
        lessons = lessons.filter(lesson_type__icontains=query)
    if type_filter:
        lessons = lessons.filter(lesson_type=type_filter)

    # Получаем уникальные типы для выпадающего списка
    lesson_types = Lesson.objects.values_list('lesson_type', flat=True).distinct()

    return render(request, 'lessons/list.html', {
        'lessons': lessons,
        'query': query,
        'type_filter': type_filter,
        'lesson_types': lesson_types,
    })

def lesson_create(request):
    if 'user_id' not in request.session:
        return redirect('login')
    if request.method == "POST":
        form = LessonForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lesson_list')
    else:
        form = LessonForm()
    return render(request, 'lessons/form.html', {'form': form, 'title': 'Добавить занятие'})

def lesson_edit(request, pk):
    if 'user_id' not in request.session:
        return redirect('login')
    from django.shortcuts import get_object_or_404
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == "POST":
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            return redirect('lesson_list')
    else:
        form = LessonForm(instance=lesson)
    return render(request, 'lessons/form.html', {'form': form, 'title': 'Редактировать занятие'})

def lesson_delete(request, pk):
    if 'user_id' not in request.session:
        return redirect('login')
    from django.shortcuts import get_object_or_404
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == "POST":
        lesson.delete()
        return redirect('lesson_list')
    return render(request, 'lessons/confirm_delete.html', {'lesson': lesson})

# === Медзаписи ===
def medical_list(request):
    query = request.GET.get('q')
    date_filter = request.GET.get('date')

    records = MedicalRecord.objects.select_related('resident')

    if query:
        records = records.filter(description__icontains=query) | records.filter(doctor_name__icontains=query)

    if date_filter:
        today = date.today()
        if date_filter == '7':
            records = records.filter(record_date__gte=today - timedelta(days=7))
        elif date_filter == '30':
            records = records.filter(record_date__gte=today - timedelta(days=30))
        # если 'all' — показываем всё (ничего не делаем)

    return render(request, 'medical/list.html', {
        'records': records,
        'query': query,
        'date_filter': date_filter,
    })

def medical_create(request):
    if 'user_id' not in request.session:
        return redirect('login')
    if request.method == "POST":
        form = MedicalRecordForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('medical_list')
    else:
        form = MedicalRecordForm()
    return render(request, 'medical/form.html', {'form': form, 'title': 'Добавить медзапись'})

def medical_edit(request, pk):
    if 'user_id' not in request.session:
        return redirect('login')
    from django.shortcuts import get_object_or_404
    record = get_object_or_404(MedicalRecord, pk=pk)
    if request.method == "POST":
        form = MedicalRecordForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            return redirect('medical_list')
    else:
        form = MedicalRecordForm(instance=record)
    return render(request, 'medical/form.html', {'form': form, 'title': 'Редактировать запись'})

def medical_delete(request, pk):
    if 'user_id' not in request.session:
        return redirect('login')
    from django.shortcuts import get_object_or_404
    record = get_object_or_404(MedicalRecord, pk=pk)
    if request.method == "POST":
        record.delete()
        return redirect('medical_list')
    return render(request, 'medical/confirm_delete.html', {'record': record})