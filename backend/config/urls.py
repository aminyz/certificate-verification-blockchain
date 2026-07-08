from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from certificates.views import custom_login

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('certificates.urls')),

    # صفحه اصلی
    path('', TemplateView.as_view(template_name='home.html'), name='home'),

    # لاگین 
    path('login/', custom_login, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),

    # پنل‌ها
    path('admin-panel/', login_required(
        TemplateView.as_view(template_name='admin_panel.html')
    ), name='admin_panel'),
    path('verify-page/', TemplateView.as_view(template_name='verify_page.html'), name='verify_page'),
]