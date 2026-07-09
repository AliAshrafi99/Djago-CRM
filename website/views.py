
import json
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.contrib import messages
from .models import UserProfile, Task, ActivityLog, Client, Note

# ================= مدیریت ورود و خروج =================

def home(request):
    if request.user.is_authenticated:
        return redirect('admin_dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "با موفقیت وارد شدید.")
            return redirect('admin_dashboard')
        else:
            messages.error(request, "نام کاربری یا رمز عبور اشتباه است.")
            return redirect('home')
    else:
        return render(request, 'homelogin.html', {})


def login_user(request):
    # ریدایرکت مستقیم به صفحه خانه برای جلوگیری از سردرگمی کاربر
    return redirect('home')


def logout_user(request):
    logout(request)
    messages.success(request, 'با موفقیت خارج شدید.')
    return redirect('home')


# ================= ویو اصلی داشبورد =================

@login_required(login_url='home')
def admin_dashboard(request):
    user = request.user
    
    # ۱. بررسی سطح دسترسی: آیا کاربر مدیر است یا کارمند عادی؟
    is_admin = user.is_superuser or user.is_staff
    
    # ۲. فیلتر کردن لیست کاربران (پرسنل)
    if is_admin:
        profiles = UserProfile.objects.all()
    else:
        profiles = UserProfile.objects.filter(user=user)
        
    users_list = []
    for p in profiles:
        users_list.append({
            "name": p.user.get_full_name() or p.user.username,
            "role": p.role,
            "online": p.is_online,
            "tasks": p.tasks.filter(status='progress').count(),
            "last": p.last_activity,
            "color": p.avatar_color
        })

    # ۳. فیلتر کردن تسک‌ها (مدیر همه را می‌بیند، کارمند فقط تسک‌های خودش)
    if is_admin:
        tasks_queryset = Task.objects.all().order_by('-id')
    else:
        tasks_queryset = Task.objects.filter(assigned_to__user=user).order_by('-id')
        
    tasks_list = []
    for t in tasks_queryset:
        tasks_list.append({
            "title": t.title,
            "user": t.assigned_to.user.get_full_name() or t.assigned_to.user.username,
            "priority": t.priority,
            "due": t.due_date,
            "status": t.status
        })

    # ۴. فیلتر کردن اقدامات اخیر
    if is_admin:
        activities = ActivityLog.objects.all().order_by('-id')[:10]
    else:
        user_display_name = user.get_full_name() or user.username
        activities = ActivityLog.objects.filter(who=user_display_name).order_by('-id')[:10]
        
    activity_list = []
    for a in activities:
        activity_list.append({
            "who": a.who,
            "what": a.what,
            "time": a.time,
            "type": a.type_choice
        })

    # ۵. فیلتر کردن مشتریان بر اساس نقش (اصلاح تداخل)
    if is_admin:
        all_clients = Client.objects.all().order_by('-id')
    else:
        all_clients = Client.objects.filter(created_by=user).order_by('-id')

    clients_list = []
    for c in all_clients:
        clients_list.append({
            "id": c.id,
            "name": c.name,
            "phone": c.phone,
            "company": c.company or "—",
            "by": c.created_by.get_full_name() or c.created_by.username if c.created_by else "سیستم"
        })

    # ۶. فیلتر کردن یادداشت‌ها بر اساس نقش (اصلاح تداخل)
    if is_admin:
        all_notes = Note.objects.all().order_by('-id')[:10]
    else:
        all_notes = Note.objects.filter(author=user).order_by('-id')[:10]

    notes_list = []
    for n in all_notes:
        notes_list.append({
            "author": n.author.get_full_name() or n.author.username,
            "client": n.client.name if n.client else "عمومی",
            "text": n.text,
            "time": str(n.created_at)
        })

    # ۷. بسته‌بندی نهایی تمام داده‌ها و ارسال به صورت متن امن JSON به همراه متغیرهای تمپلیت
    context = {
        'users_json': json.dumps(users_list, ensure_ascii=False),
        'tasks_json': json.dumps(tasks_list, ensure_ascii=False),
        'activity_json': json.dumps(activity_list, ensure_ascii=False),
        'clients_json': json.dumps(clients_list, ensure_ascii=False),
        'notes_json': json.dumps(notes_list, ensure_ascii=False),
        
        # این گزینه‌ها برای درست کار کردن منوهای فرانت‌اندر (Dropdown) الزامی هستند:
        'all_clients': Client.objects.all() if is_admin else Client.objects.filter(created_by=user),
        'profiles': UserProfile.objects.all(), 
        'is_admin': is_admin,
    }
    
    return render(request, 'adminpanel.html', context)


# ================= توابع عملیاتی و APIها =================

@csrf_exempt
@login_required(login_url='home')
def create_task_api(request):
    """ثبت تسک جدید - فقط برای ادمین و سوپرادمین مجاز است"""
    if not (request.user.is_superuser or request.user.is_staff):
        return JsonResponse({'status': 'error', 'message': 'شما دسترسی ادمین برای واگذاری تسک را ندارید.'}, status=403)
        
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_identifier = data.get('user') # این فیلد در فرانت شما نام یا شناسه است
            title = data.get('title')
            priority = data.get('priority', 'mid')
            due = data.get('due')
            
            if not title or not user_identifier:
                return JsonResponse({'status': 'error', 'message': 'وارد کردن عنوان و انتخاب کارمند الزامی است.'}, status=400)
            
            # جستجوی هوشمند بر اساس شناسه یا نام پرسنل
            profile = None
            if str(user_identifier).isdigit():
                profile = UserProfile.objects.filter(id=int(user_identifier)).first()
            
            if not profile:
                for p in UserProfile.objects.all():
                    name = p.user.get_full_name() or p.user.username
                    if name == user_identifier:
                        profile = p
                        break
            
            if not profile:
                return JsonResponse({'status': 'error', 'message': 'کاربر مورد نظر یافت نشد.'}, status=400)
            
            # ذخیره تسک در دیتابیس
            Task.objects.create(
                title=title,
                assigned_to=profile,
                priority=priority,
                due_date=due if due else "—",
                status='progress'
            )
            
            # ثبت در فعالیت‌های اخیر
            admin_name = request.user.get_full_name() or request.user.username
            ActivityLog.objects.create(
                who=admin_name,
                what=f"تسک جدیدی با عنوان «{title}» برای {profile} تعریف کرد.",
                time="لحظاتی پیش",
                type_choice="amber"
            )
            
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'متد نامعتبر است.'}, status=405)


@csrf_exempt
@login_required(login_url='home')
def create_client_api(request):
    """افزودن مشتری جدید"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = data.get('name')
            phone = data.get('phone')
            email = data.get('email', '')
            company = data.get('company', '')
            
            if not name or not phone:
                return JsonResponse({'status': 'error', 'message': 'نام و شماره تماس الزامی هستند.'}, status=400)
            
            # ذخیره مشتری جدید در دیتابیس متصل به یوزر فعلی
            Client.objects.create(
                name=name,
                phone=phone,
                email=email,
                company=company,
                created_by=request.user
            )
            
            # ثبت در فعالیت‌های اخیر
            user_display_name = request.user.get_full_name() or request.user.username
            ActivityLog.objects.create(
                who=user_display_name,
                what=f"مشتری جدیدی به نام «{name}» را به سیستم اضافه کرد.",
                time="لحظاتی پیش",
                type_choice="teal"
            )
            
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'متد نامعتبر است.'}, status=405)


@csrf_exempt
@login_required(login_url='home')
def create_note_api(request):
    """افزودن یادداشت جدید"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            client_id = data.get('client_id')
            text = data.get('text')
            
            if not text:
                return JsonResponse({'status': 'error', 'message': 'متن یادداشت نمی‌تواند خالی باشد.'}, status=400)
            
            client_obj = None
            if client_id and client_id != "":
                client_obj = Client.objects.filter(id=client_id).first()
                
            # ذخیره یادداشت با زمان فعلی
            Note.objects.create(
                client=client_obj,
                author=request.user,
                text=text
            )
            
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'متد نامعتبر است.'}, status=405)
