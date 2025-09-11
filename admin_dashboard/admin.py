from django.contrib import admin
from .models import *
# Register your models here.

@admin.register(HitCounter)
class counthit(admin.ModelAdmin):
    list_display = [
         'id','date', 'count', 'user'
    ]

@admin.register(notifications)
class notify(admin.ModelAdmin):
    list_display = [
         'id','date'
    ]

@admin.register(chat)
class notify(admin.ModelAdmin):
    list_display = [
         'id','sent_at'
    ]
