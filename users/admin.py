from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser, UserOTP, Lesson, Attendance


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff', 'is_active', 'date_joined', 'last_login')
    list_filter = ('role', 'is_staff', 'is_active')
    readonly_fields = ('password', 'date_joined', 'last_login')
    search_fields = ('username', 'email')
    ordering = ('username',)
    list_per_page = 10
    fieldsets = UserAdmin.fieldsets + (
        ('Role & Profile', {'fields': ('role', 'profile_image', 'about')}),
    )

    actions = ['make_active', 'make_inactive', 'make_teacher', 'make_student']

    def make_active(self, request, queryset):
        queryset.update(is_active=True)
    make_active.short_description = "Belgilangan User Aktivlashsin"

    def make_inactive(self, request, queryset):
        queryset.update(is_active=False)
    make_inactive.short_description = "Belgilangan User Unaktivlashsin"

    def make_teacher(self, request, queryset):
        queryset.update(role='teacher')
    make_teacher.short_description = "Belgilangan User Teacher qilinsin"

    def make_student(self, request, queryset):
        queryset.update(role='student')
    make_student.short_description = "Belgilangan User Student qilinsin"


admin.site.register(UserOTP)
admin.site.register(Lesson)
admin.site.register(Attendance)