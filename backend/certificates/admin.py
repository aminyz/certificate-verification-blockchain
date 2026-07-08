from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django import forms
from django.core.exceptions import ValidationError
from django.contrib import messages
from .models import Certificate, AdminProfile


class AdminProfileCreationForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150,
        label="نام کاربری",
        required=True,
        help_text="یک نام کاربری یکتا برای ادمین دانشگاه وارد کنید (مثلاً نام خانوادگی)"
    )

    class Meta:
        model = AdminProfile
        fields = ['username', 'national_id', 'mobile', 'university', 'is_approved']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError('❌ این نام کاربری قبلاً استفاده شده است. لطفاً نام دیگری انتخاب کنید.')
        return username

    def clean_national_id(self):
        national_id = self.cleaned_data.get('national_id')
        if AdminProfile.objects.filter(national_id=national_id).exists():
            raise ValidationError('❌ این کد ملی قبلاً ثبت شده است.')
        if len(national_id) != 10 or not national_id.isdigit():
            raise ValidationError('❌ کد ملی باید ۱۰ رقمی باشد.')
        return national_id

    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if len(mobile) != 11 or not mobile.isdigit():
            raise ValidationError('❌ شماره موبایل باید ۱۱ رقمی باشد (مثال: 09123456789).')
        return mobile

    def save(self, commit=True):
        username = self.cleaned_data['username']
        mobile = self.cleaned_data['mobile']  # رمز = شماره موبایل

        user = User.objects.create_user(
            username=username,
            password=mobile,  # 🔑 رمز پیش‌فرض = شماره موبایل
            is_staff=True
        )

        profile = super().save(commit=False)
        profile.user = user
        profile.created_by = self.current_user
        if commit:
            profile.save()
        return profile


@admin.register(AdminProfile)
class AdminProfileAdmin(admin.ModelAdmin):
    form = AdminProfileCreationForm

    list_display = ['username_display', 'national_id', 'mobile', 'university', 'is_approved', 'created_by_display']
    search_fields = ['national_id', 'mobile', 'user__username']
    list_filter = ['university', 'is_approved']
    exclude = ['user', 'created_by']

    fieldsets = (
        ('اطلاعات کاربری', {
            'fields': ('username',),
            'description': '⚠️ نام کاربری باید یکتا باشد. 📱 رمز عبور پیش‌فرض = شماره موبایل'
        }),
        ('اطلاعات شخصی', {
            'fields': ('national_id', 'mobile')
        }),
        ('اطلاعات دانشگاهی', {
            'fields': ('university', 'is_approved')
        }),
    )

    def username_display(self, obj):
        return obj.user.username
    username_display.short_description = '👤 نام کاربری'

    def created_by_display(self, obj):
        if obj.created_by:
            return f"👑 {obj.created_by.username}"
        return '-'
    created_by_display.short_description = 'ایجاد شده توسط'

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        form.current_user = request.user
        return form

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
            messages.success(request, '✅ ادمین دانشگاه با موفقیت ایجاد شد!')
            messages.info(request, f'📱 رمز عبور پیش‌فرض: شماره موبایل ({obj.mobile})')
        super().save_model(request, obj, form, change)

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.none()


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ['certificate_id', 'student_name', 'degree_type', 'institution', 'issue_date', 'created_at']
    search_fields = ['certificate_id', 'student_name', 'institution']
    list_filter = ['degree_type', 'institution', 'issue_date']
    readonly_fields = ['transaction_hash', 'created_at']

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser


class CustomUserAdmin(BaseUserAdmin):
    def has_module_permission(self, request):
        return request.user.is_superuser

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.none()


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

admin.site.site_header = '🎓 پنل مدیریت سامانه تأیید مدارک'
admin.site.site_title = 'مدیریت مدارک تحصیلی'
admin.site.index_title = '👑 پنل سوپر ادمین (امیر)'