from django.db import models
from django.contrib.auth.models import User
from datetime import datetime


class AdminProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="کاربر")
    national_id = models.CharField(max_length=10, unique=True, verbose_name="کد ملی")
    mobile = models.CharField(max_length=11, verbose_name="شماره موبایل")
    university = models.CharField(max_length=255, verbose_name="دانشگاه محل خدمت")
    is_approved = models.BooleanField(default=True, verbose_name="تأیید شده")
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        related_name='created_admins', verbose_name="ایجاد شده توسط"
    )

    class Meta:
        verbose_name = "پروفایل ادمین دانشگاه"
        verbose_name_plural = "پروفایل‌های ادمین‌های دانشگاه"

    def __str__(self):
        return f"{self.user.username} - {self.university}"


class Certificate(models.Model):
    certificate_id = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="شماره مدرک",
        blank=True
    )
    student_name = models.CharField(max_length=255, verbose_name="نام دانشجو")
    degree_type = models.CharField(max_length=100, verbose_name="نوع مدرک")
    issue_date = models.DateField(verbose_name="تاریخ صدور")
    institution = models.CharField(max_length=255, verbose_name="مؤسسه")
    metadata_uri = models.URLField(blank=True, null=True, verbose_name="لینک متادیتا")
    transaction_hash = models.CharField(max_length=255, blank=True, null=True, verbose_name="هش تراکنش")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")

    class Meta:
        verbose_name = "مدرک"
        verbose_name_plural = "مدارک"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.certificate_id:
            year = self.issue_date.year if self.issue_date else datetime.now().year
            last_cert = Certificate.objects.filter(
                certificate_id__startswith=f'CERT-{year}-'
            ).order_by('-certificate_id').first()

            if last_cert:
                try:
                    last_num = int(last_cert.certificate_id.split('-')[-1])
                    new_num = last_num + 1
                except:
                    new_num = 1
            else:
                new_num = 1

            self.certificate_id = f'CERT-{year}-{new_num:03d}'

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student_name} - {self.degree_type} ({self.certificate_id})"