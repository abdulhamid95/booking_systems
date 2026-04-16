# المهام الحالية

## مهام معلّقة من مراحل سابقة

- [ ] إعداد PostgreSQL كقاعدة بيانات (تأجيل مقصود — نستخدم SQLite في التطوير)
- [ ] دعم إنشاء حساب جديد للمنشآت — `POST /api/auth/register/` (PB-01)
- [ ] إعداد نظام الصلاحيات الأساسي (admin vs staff permission classes)

---

## المرحلة السادسة: طبقة API — المصادقة والمنشآت

- [ ] إنشاء `RegisterBusinessSerializer` يُنشئ Business + User (admin) في خطوة واحدة
- [ ] إنشاء `POST /api/auth/register/` — تسجيل منشأة جديدة (PB-01)
- [ ] إضافة URL الجديد إلى `booking_system/urls.py`

---

## المرحلة السابعة: API الخدمات

- [ ] إنشاء `ServiceSerializer`
- [ ] إنشاء `ServiceViewSet` (CRUD) محمي بصلاحية admin المنشأة
- [ ] `GET /api/services/` — قائمة خدمات المنشأة (PB-03)
- [ ] `POST /api/services/` — إضافة خدمة (PB-03)
- [ ] `PATCH /api/services/{id}/` — تعديل خدمة (PB-04)
- [ ] `PATCH /api/services/{id}/` — تفعيل/إيقاف خدمة (PB-05)

---

## المرحلة الثامنة: API الموظفين

- [ ] إنشاء `StaffSerializer` + `WorkingHoursSerializer` + `StaffServiceSerializer`
- [ ] إنشاء `StaffViewSet` محمي بصلاحية admin المنشأة
- [ ] `POST /api/staff/` — إضافة موظف جديد (PB-06)
- [ ] `POST /api/staff/{id}/services/` — ربط الموظف بخدمة (PB-07)
- [ ] `PUT /api/staff/{id}/working-hours/` — تحديد أوقات العمل (PB-10)

---

## المرحلة التاسعة: API الحجز العام (Public)

- [ ] `GET /api/public/{business_id}/services/` — الخدمات النشطة (PB-12)
- [ ] `GET /api/public/{business_id}/staff/` — الموظفون المتاحون للخدمة (PB-13)
- [ ] `GET /api/public/{business_id}/slots/` — الأوقات المتاحة (PB-14)
- [ ] `POST /api/public/{business_id}/bookings/` — إتمام الحجز بدون حساب (PB-15, PB-16, PB-17)
- [ ] `DELETE /api/public/bookings/{reference_code}/` — إلغاء الحجز من العميل (PB-19)

---

## المرحلة العاشرة: API إدارة الحجوزات (Admin)

- [ ] `GET /api/bookings/` — عرض جميع حجوزات المنشأة (PB-20)
- [ ] `POST /api/bookings/{id}/cancel/` — إلغاء حجز من المنشأة (PB-22)
