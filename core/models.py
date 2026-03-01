from django.db import models
from django.contrib.auth.models import AbstractUser


# 1. Таблица roles (Роли)
class Role(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Название роли")

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'core_roles'
        verbose_name = "Роль"
        verbose_name_plural = "Роли"


# 2. Таблица staff (Сотрудники)
class Staff(models.Model):
    full_name = models.CharField(max_length=150, verbose_name="ФИО сотрудника")
    position = models.CharField(max_length=100, verbose_name="Должность")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    email = models.EmailField(blank=True, verbose_name="Email")

    def __str__(self):
        return f"{self.full_name} ({self.position})"

    class Meta:
        db_table = 'core_staff'
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"


# 3. Таблица users (Пользователи системы)
# Наследуемся от AbstractUser, чтобы использовать стандартную систему авторизации Django
class User(AbstractUser):
    staff = models.OneToOneField(Staff, on_delete=models.CASCADE, null=True, blank=True, related_name='user_account',
                                 verbose_name="Сотрудник")
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, related_name='users', verbose_name="Роль")
    # password_hash хранится автоматически в поле password родительского класса
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def __str__(self):
        return self.username

    class Meta:
        db_table = 'core_users'
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"


# 5. Таблица rooms (Комнаты) - переставил порядок для логической связи
class Room(models.Model):
    room_number = models.CharField(max_length=10, unique=True, verbose_name="Номер комнаты")
    capacity = models.IntegerField(verbose_name="Вместимость (мест)")
    floor = models.IntegerField(default=1, verbose_name="Этаж")
    is_available = models.BooleanField(default=True, verbose_name="Доступна для заселения")

    def __str__(self):
        return f"Комната {self.room_number} ({self.current_occupancy}/{self.capacity})"

    @property
    def current_occupancy(self):
        # Свойство для подсчета текущих жильцов (используется в отображении, триггер считает на уровне БД)
        return self.residents.count()

    class Meta:
        db_table = 'core_rooms'
        verbose_name = "Комната"
        verbose_name_plural = "Комнаты"


# 4. Таблица residents (Воспитанники)
class Resident(models.Model):
    STATUS_CHOICES = [
        ('active', 'Проживает'),
        ('graduated', 'Выписан'),
        ('transferred', 'Переведен'),
    ]

    full_name = models.CharField(max_length=150, verbose_name="ФИО воспитанника")
    birth_date = models.DateField(verbose_name="Дата рождения")
    diagnosis = models.TextField(blank=True, verbose_name="Диагноз (ОВЗ)")
    admission_date = models.DateField(verbose_name="Дата поступления")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="Статус")

    # Связь с комнатой
    room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True, related_name='residents',
                             verbose_name="Комната проживания")

    # Новое поле для триггера №4 (обновление даты последнего занятия)
    last_visit_date = models.DateField(null=True, blank=True, verbose_name="Дата последнего занятия")

    def __str__(self):
        return self.full_name

    class Meta:
        db_table = 'core_residents'
        verbose_name = "Воспитанник"
        verbose_name_plural = "Воспитанники"


# 6. Таблица activities (Виды деятельности)
class Activity(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название активности")
    description = models.TextField(blank=True, verbose_name="Описание")
    duration_minutes = models.IntegerField(default=45, verbose_name="Длительность (мин)")
    is_active = models.BooleanField(default=True, verbose_name="Активно")

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'core_activities'
        verbose_name = "Вид деятельности"
        verbose_name_plural = "Виды деятельности"


# 7. Таблица medical_records (Медицинские записи)
class MedicalRecord(models.Model):
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE, related_name='medical_records',
                                 verbose_name="Воспитанник")
    record_date = models.DateTimeField(verbose_name="Дата и время записи")
    description = models.TextField(verbose_name="Описание / Назначение")
    doctor_name = models.CharField(max_length=150, verbose_name="ФИО врача")

    def __str__(self):
        return f"{self.resident.full_name} - {self.record_date.strftime('%d.%m.%Y')}"

    class Meta:
        db_table = 'core_medical_records'
        verbose_name = "Медицинская запись"
        verbose_name_plural = "Медицинские записи"
        ordering = ['-record_date']


# 8. Таблица lessons (Занятия)
class Lesson(models.Model):
    resident = models.ForeignKey(Resident, on_delete=models.CASCADE, related_name='lessons', verbose_name="Воспитанник")
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='lessons',
                              verbose_name="Сотрудник (Педагог)")
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='lessons', verbose_name="Тип занятия")
    lesson_date = models.DateTimeField(verbose_name="Дата и время проведения")
    notes = models.TextField(blank=True, verbose_name="Заметки о результате")

    def __str__(self):
        return f"{self.activity.name} - {self.resident.full_name} ({self.lesson_date.strftime('%d.%m.%Y')})"

    class Meta:
        db_table = 'core_lessons'
        verbose_name = "Занятие"
        verbose_name_plural = "Занятия"
        ordering = ['-lesson_date']