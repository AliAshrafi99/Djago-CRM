from django.db import models
from django.contrib.auth.models import User

# ۱. جدول مشخصات تکمیلی کاربران


class UserProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(
        max_length=100, verbose_name="نقش کاربر (مثلا: کارشناس فروش)")
    avatar_color = models.CharField(
        max_length=7, default="#C8792A", verbose_name="رنگ آواتار (کد هگز)")
    is_online = models.BooleanField(default=False, verbose_name="وضعیت آنلاین")
    last_activity = models.CharField(
        max_length=100, default="نامشخص", verbose_name="آخرین فعالیت")

    def __str__(self):
        return self.user.get_full_name() or self.user.username

# ۲. جدول تسک‌ها (فقط یک بار تعریف می‌شود)


class Task(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'کم'),
        ('mid', 'متوسط'),
        ('high', 'زیاد'),
    ]
    STATUS_CHOICES = [
        ('progress', 'در حال انجام'),
        ('done', 'انجام شده'),
        ('overdue', 'عقب‌افتاده'),
    ]
    STAGE_CHOICES = [
        ('assigned', 'محول شده'),
        ('progress', 'در حال انجام'),
        ('review', 'در بازبینی'),
        ('done', 'انجام شده'),
    ]

    title = models.CharField(max_length=255, verbose_name="عنوان تسک")
    description = models.TextField(
        blank=True, null=True, verbose_name="توضیحات تسک")
    assigned_to = models.ForeignKey(
        UserProfile, on_delete=models.CASCADE, related_name='tasks', verbose_name="مسئول تسک")
    priority = models.CharField(
        max_length=10, choices=PRIORITY_CHOICES, default='mid', verbose_name="اولویت")
    due_date = models.CharField(max_length=50, blank=True, default="—", verbose_name="مهلت انجام")
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default='progress', verbose_name="وضعیت")
    stage = models.CharField(
        max_length=10, choices=STAGE_CHOICES, default='assigned', verbose_name="مرحله")

    def __str__(self):
        return self.title

# ۳. جدول گزارش فعالیت‌ها


class ActivityLog(models.Model):
    who = models.CharField(max_length=100)
    what = models.TextField()
    time = models.CharField(max_length=100)
    # مقادیر مجاز: teal, amber, red
    type_choice = models.CharField(max_length=10, default="amber")

    def __str__(self):
        return f"{self.who} - {self.what}"


class Client(models.Model):
    name = models.CharField(max_length=255, verbose_name="نام مشتری")
    phone = models.CharField(max_length=20, verbose_name="شماره تماس")
    email = models.EmailField(blank=True, null=True, verbose_name="ایمیل")
    company = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="نام شرکت/برند")
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, verbose_name="ثبت‌کننده")
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name="تاریخ ثبت")

    def __str__(self):
        return self.name


class Note(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE,
                               related_name='notes', blank=True, null=True, verbose_name="مشتری مرتبط")
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="نویسنده یادداشت")
    text = models.TextField(verbose_name="متن یادداشت")
    created_at = models.CharField(
        max_length=100, default="لحظاتی پیش", verbose_name="زمان ثبت")

    def __str__(self):
        return f"یادداشت {self.author.username} برای {self.client.name if self.client else 'عمومی'}"