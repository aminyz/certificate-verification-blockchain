from django.urls import path
from . import views

urlpatterns = [
    path('certificates/', views.issue_certificate, name='issue_certificate'),
    path('verify/', views.verify_certificate, name='verify_certificate'),
    path('qr/<str:tx_hash>/', views.get_qr_code, name='get_qr_code'),
    path('certificates/list/', views.list_certificates, name='list_certificates'),
    path('verify/<str:certificate_id>/', views.verify_by_certificate_id, name='verify_by_id'),
]