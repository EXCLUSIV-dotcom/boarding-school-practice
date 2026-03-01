from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from .models import Resident, Lesson, MedicalRecord, User, Room, Activity, Staff, Role
from datetime import date, timedelta
from .forms import ResidentForm, LessonForm, MedicalRecordForm, RoomForm


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)

            # Проверка пароля
            if user.check_password(password):
                auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')

                # Сохраняем базовые данные
                request.session['user_id'] = user.id
                request.session['username'] = user.username

                # === НОВОЕ: Формируем красивое имя для отображения ===
                display_name = user.username  # Запасной вариант, если нет сотрудника

                if user.staff:
                    # Если сотрудник привязан, берем его Должность и ФИО
                    # Пример: "Врач-педиатр Петрова Анна Сергеевна"
                    display_name = f"{user.staff.position} {user.staff.full_name}"
                elif user.role:
                    # Если сотрудника нет, но есть роль (например, чистый админ)
                    display_name = f"Администратор ({user.role.name})"

                request.session['display_name'] = display_name
                # =======================================================

                # Проверка прав доступа
                if user.role and user.role.name in ['admin', 'staff']:
                    request.session['is_admin'] = True
                else:
                    request.session['is_admin'] = False

                return redirect('home')
            else:
                messages.error(request, 'Неверный логин или пароль.')
        except User.DoesNotExist:
            messages.error(request, 'Неверный логин или пароль.')

    return render(request, 'login.html')


def logout_view(request):
    auth_logout(request)
    request.session.flush()
    return redirect('login')


# === Главная страница ===
def home(request):
    residents_count = Resident.objects.count()
    lessons_count = Lesson.objects.count()
    medical_count = MedicalRecord.objects.count()
    rooms_count = Room.objects.count()  # <-- Добавили подсчет

    return render(request, 'home.html', {
        'residents_count': residents_count,
        'lessons_count': lessons_count,
        'medical_count': medical_count,
        'rooms_count': rooms_count,  # <-- Передали число в шаблон
    })


# === Воспитанники (CRUD + Поиск) ===
def resident_list(request):
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status')

    # Защита от слова "None" если оно вдруг придет
    if query == 'None':
        query = ''

    residents = Resident.objects.select_related('room').all()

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
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method == "POST":
        form = ResidentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Воспитанник успешно добавлен.')
            return redirect('resident_list')
    else:
        form = ResidentForm()

    return render(request, 'residents/form.html', {'form': form, 'title': 'Добавить воспитанника'})


def resident_edit(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')

    resident = get_object_or_404(Resident, pk=pk)

    if request.method == "POST":
        form = ResidentForm(request.POST, instance=resident)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные воспитанника обновлены.')
            return redirect('resident_list')
    else:
        form = ResidentForm(instance=resident)

    return render(request, 'residents/form.html', {'form': form, 'title': 'Редактировать воспитанника'})


def resident_delete(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')

    resident = get_object_or_404(Resident, pk=pk)

    if request.method == "POST":
        resident.delete()
        messages.success(request, 'Воспитанник удален.')
        return redirect('resident_list')

    return render(request, 'residents/confirm_delete.html', {'resident': resident})


# === Комнаты (CRUD) ===
def room_list(request):
    query = request.GET.get('q')
    rooms = Room.objects.all()

    if query:
        rooms = rooms.filter(room_number__icontains=query)

    return render(request, 'rooms/list.html', {
        'rooms': rooms,
        'query': query,
    })


def room_create(request):
    if not request.user.is_authenticated or not request.session.get('is_admin'):
        return redirect('login')

    if request.method == "POST":
        form = RoomForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Комната успешно добавлена.')
            return redirect('room_list')
    else:
        form = RoomForm()
    return render(request, 'rooms/form.html', {'form': form, 'title': 'Добавить комнату'})


def room_edit(request, pk):
    if not request.user.is_authenticated or not request.session.get('is_admin'):
        return redirect('login')

    room = get_object_or_404(Room, pk=pk)
    if request.method == "POST":
        form = RoomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные комнаты обновлены.')
            return redirect('room_list')
    else:
        form = RoomForm(instance=room)
    return render(request, 'rooms/form.html', {'form': form, 'title': 'Редактировать комнату'})


def room_delete(request, pk):
    if not request.user.is_authenticated or not request.session.get('is_admin'):
        return redirect('login')

    room = get_object_or_404(Room, pk=pk)
    if request.method == "POST":
        room.delete()
        messages.success(request, 'Комната удалена.')
        return redirect('room_list')
    return render(request, 'rooms/confirm_delete.html', {'room': room})


# === Занятия (CRUD + Поиск по активности) ===
def lesson_list(request):
    query = request.GET.get('q', '')
    activity_filter = request.GET.get('activity')

    if query == 'None':
        query = ''

    lessons = Lesson.objects.select_related('resident', 'staff', 'activity').all()

    if query:
        lessons = lessons.filter(activity__name__icontains=query) | lessons.filter(notes__icontains=query)

    if activity_filter:
        lessons = lessons.filter(activity_id=activity_filter)

    activities = Activity.objects.all()

    return render(request, 'lessons/list.html', {
        'lessons': lessons,
        'query': query,
        'activity_filter': activity_filter,
        'activities': activities,
    })

def lesson_create(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method == "POST":
        form = LessonForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Занятие добавлено.')
            return redirect('lesson_list')
    else:
        form = LessonForm()

    return render(request, 'lessons/form.html', {'form': form, 'title': 'Добавить занятие'})


def lesson_edit(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')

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
    if not request.user.is_authenticated:
        return redirect('login')

    lesson = get_object_or_404(Lesson, pk=pk)

    if request.method == "POST":
        lesson.delete()
        return redirect('lesson_list')

    return render(request, 'lessons/confirm_delete.html', {'lesson': lesson})


# === Медзаписи (CRUD + Фильтр по дате) ===
def medical_list(request):
    from datetime import date, timedelta

    query = request.GET.get('q', '')
    date_filter = request.GET.get('date')

    if query == 'None':
        query = ''

    records = MedicalRecord.objects.select_related('resident').all()

    if query:
        records = records.filter(description__icontains=query) | records.filter(
            doctor_name__icontains=query) | records.filter(resident__full_name__icontains=query)

    if date_filter:
        today = date.today()
        if date_filter == '7':
            records = records.filter(record_date__gte=today - timedelta(days=7))
        elif date_filter == '30':
            records = records.filter(record_date__gte=today - timedelta(days=30))

    return render(request, 'medical/list.html', {
        'records': records,
        'query': query,
        'date_filter': date_filter,
    })


def medical_create(request):
    if not request.user.is_authenticated:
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
    if not request.user.is_authenticated:
        return redirect('login')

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
    if not request.user.is_authenticated:
        return redirect('login')

    record = get_object_or_404(MedicalRecord, pk=pk)

    if request.method == "POST":
        record.delete()
        return redirect('medical_list')

    return render(request, 'medical/confirm_delete.html', {'record': record})