# Certificate Verification Blockchain

سیستم صدور و تأیید مدارک تحصیلی مبتنی بر بلاک‌چین

## معرفی

این پروژه یک سیستم کامل برای صدور، ذخیره و تأیید مدارک تحصیلی با استفاده از تکنولوژی بلاک‌چین است. مدارک صادر شده در بلاک‌چین اتریوم (Ganache) ذخیره می‌شوند و از طریق QR Code قابل تأیید هستند.

## ساختار پروژه

```
certificate-verification-blockchain/
├── backend/               # بک‌اند Django
│   ├── certificates/      # اپلیکیشن اصلی
│   │   ├── models.py      # مدل‌های دیتابیس
│   │   ├── views.py       # لاجیک API
│   │   ├── blockchain.py  # ارتباط با بلاک‌چین
│   │   └── serializers.py
│   ├── config/            # تنظیمات Django
│   ├── templates/         # قالب‌های HTML
│   ├── static/            # فایل‌های استاتیک
│   └── requirements.txt   # وابستگی‌های پایتون
└── contracts/
    └── Certificate.sol    # قرارداد هوشمند Solidity
```

## پیش‌نیازها

- Python 3.10+
- Ganache (برای بلاک‌چین محلی)

## نصب و راه‌اندازی

### ۱. Clone پروژه
```bash
git clone https://github.com/aminyz/certificate-verification-blockchain.git
cd certificate-verification-blockchain
```

### ۲. ساخت محیط مجازی
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### ۳. نصب وابستگی‌ها
```bash
cd backend
pip install -r requirements.txt
```

### ۴. اجرای Ganache
نرم‌افزار Ganache را روی پورت `7545` اجرا کنید.

### ۵. Deploy قرارداد هوشمند
```bash
python deploy.py
```

### ۶. اجرای سرور
```bash
python manage.py migrate
python manage.py runserver
```

## API Endpoints

| Method | Endpoint | توضیح |
|--------|----------|-------|
| POST | `/api/certificates/issue/` | صدور مدرک جدید |
| GET | `/api/certificates/verify/` | تأیید مدرک با tx hash |
| GET | `/api/certificates/list/` | لیست تمام مدارک |
| GET | `/api/certificates/verify/<id>/` | تأیید با شماره مدرک |

## تکنولوژی‌ها

- **Backend**: Django + Django REST Framework
- **Blockchain**: Web3.py + Solidity + Ganache
- **Database**: SQLite
- **Frontend**: HTML + CSS + JavaScript
