from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .models import Certificate, AdminProfile
from .serializers import CertificateSerializer
from .blockchain import BlockchainService
import qrcode
from io import BytesIO
import base64

blockchain_service = BlockchainService()


def custom_login(request):
    if request.user.is_authenticated:
        return redirect('admin_panel')

    if request.method == 'POST':
        national_id = request.POST.get('username')  
        mobile = request.POST.get('password')  

        try:
            profile = AdminProfile.objects.get(national_id=national_id, is_approved=True)

            user = authenticate(request, username=profile.user.username, password=mobile)

            if user is not None:
                login(request, user)
                messages.success(request, f'✅ خوش آمدید {profile.user.username}!')
                return redirect('admin_panel')
            else:
                messages.error(request, '❌ کد ملی یا رمز عبور اشتباه است.')
        except AdminProfile.DoesNotExist:
            messages.error(request, '❌ این کد ملی در سیستم ثبت نشده یا تأیید نشده است.')

    return render(request, 'login.html')


@csrf_exempt
@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def issue_certificate(request):
    serializer = CertificateSerializer(data=request.data)
    if serializer.is_valid():
        certificate = serializer.save()

        try:
            tx_hash = blockchain_service.issue_certificate(
                certificate_id=certificate.certificate_id,
                student_name=certificate.student_name,
                degree_type=certificate.degree_type,
                issue_date=str(certificate.issue_date),
                institution=certificate.institution,
                metadata_uri=certificate.metadata_uri or ""
            )

            certificate.transaction_hash = tx_hash
            certificate.save()

            qr_data = f"http://192.168.43.190:8000/verify-page/?tx={tx_hash}"
            qr_img = qrcode.make(qr_data)
            buffer = BytesIO()
            qr_img.save(buffer, format="PNG")
            qr_base64 = base64.b64encode(buffer.getvalue()).decode()

            return Response({
                'certificate': CertificateSerializer(certificate).data,
                'qr_code': f"data:image/png;base64,{qr_base64}",
                'verify_url': qr_data,
                'message': 'مدرک با موفقیت در بلاک‌چین ثبت شد'
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            certificate.delete()
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def verify_certificate(request):
    tx_hash = request.query_params.get('tx')
    cert_id = request.query_params.get('cert_id')

    if not tx_hash and not cert_id:
        return Response({'error': 'Transaction hash or Certificate ID required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        if tx_hash:
            certificate = get_object_or_404(Certificate, transaction_hash=tx_hash)
        else:
            certificate = get_object_or_404(Certificate, certificate_id=cert_id)

        blockchain_data = blockchain_service.get_certificate(certificate.certificate_id)

        if blockchain_data['exists']:
            return Response({
                'verified': True,
                'blockchain_data': blockchain_data,
                'database_data': CertificateSerializer(certificate).data,
                'message': 'مدرک معتبر است'
            })
        else:
            return Response({
                'verified': False,
                'blockchain_data': None,
                'database_data': CertificateSerializer(certificate).data,
                'message': 'مدرک در دیتابیس هست ولی در بلاک‌چین یافت نشد'
            })

    except Certificate.DoesNotExist:
        return Response({'verified': False, 'message': 'مدرک در سیستم یافت نشد'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'verified': False, 'message': f'خطا در ارتباط با بلاک‌چین: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def get_qr_code(request, tx_hash):
    qr_data = f"http://localhost:8000/verify-page/?tx={tx_hash}"
    qr_img = qrcode.make(qr_data)
    buffer = BytesIO()
    qr_img.save(buffer, format="PNG")
    return HttpResponse(buffer.getvalue(), content_type="image/png")


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def list_certificates(request):
    certificates = Certificate.objects.all().order_by('-created_at')
    serializer = CertificateSerializer(certificates, many=True)
    return Response({'certificates': serializer.data, 'total_count': certificates.count()})


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def verify_by_certificate_id(request, certificate_id):
    try:
        certificate = Certificate.objects.get(certificate_id=certificate_id)
        try:
            blockchain_data = blockchain_service.get_certificate(certificate_id)
            return Response({
                'verified': blockchain_data['exists'],
                'certificate': CertificateSerializer(certificate).data,
                'blockchain_data': blockchain_data
            })
        except Exception as e:
            return Response({
                'verified': False,
                'certificate': CertificateSerializer(certificate).data,
                'message': f'مدرک در دیتابیس موجود است اما خطای بلاک‌چین رخ داد: {str(e)}'
            })
    except Certificate.DoesNotExist:
        return Response({'verified': False, 'message': 'مدرک یافت نشد'}, status=status.HTTP_404_NOT_FOUND)