
from django.contrib import admin
from .models import UserProfile, Task, ActivityLog, Client, Note

admin.site.register(UserProfile)
admin.site.register(Task)
admin.site.register(ActivityLog)
admin.site.register(Client)
admin.site.register(Note)