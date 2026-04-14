# المهام المنجزة

## المرحلة الأولى: إعداد المشروع

- [x] إنشاء مشروع Django باسم `booking_system` — `manage.py` في جذر المستودع، مجلد الإعدادات `booking_system/`
- [x] إنشاء تطبيقات Django الخمسة: `users`, `businesses`, `staff`, `services`, `bookings`
- [x] تسجيل التطبيقات في `INSTALLED_APPS` داخل `settings.py`

## المرحلة الثانية: النماذج الأساسية

- [x] إنشاء نموذج `Business` داخل `businesses/models.py`
- [x] إنشاء نموذج `User` مخصص (Custom User Model) مبني على `AbstractBaseUser` داخل `users/models.py`
- [x] تسجيل `AUTH_USER_MODEL = 'users.User'` داخل `settings.py`
- [x] إنشاء نماذج `Staff`, `WorkingHours`, `StaffService` داخل `staff/models.py`
- [x] إنشاء نموذج `Service` داخل `services/models.py`
- [x] إنشاء نموذجَي `Customer` و`Booking` داخل `bookings/models.py`
- [x] تسجيل جميع النماذج داخل Django Admin (ملفات `admin.py` لكل تطبيق)
