# MOCK API PLAN — نظام الحجوزات

> هذا الملف يحدد جميع الـ endpoints التي يحتاجها مطور الواجهة الأمامية،
> مع أمثلة واضحة على الـ Request والـ Response لكل نقطة.
>
> **Base URL:** `http://localhost:8000`
> **التوثيق التفاعلي:** `http://localhost:8000/api/docs`

---

## الفئات

| الفئة | الوصف | المصادقة |
|-------|-------|----------|
| Auth | تسجيل وتسجيل دخول | لا |
| Public | رحلة الحجز الكاملة للعميل | لا |
| Admin — Services | إدارة الخدمات | Bearer Token |
| Admin — Staff | إدارة الموظفين وأوقات العمل | Bearer Token |
| Admin — Bookings | عرض وإلغاء الحجوزات | Bearer Token |

---

## 1. Auth

### 1.1 تسجيل منشأة جديدة

```
POST /api/auth/register
```

**Request Body:**
```json
{
  "business_name": "صالون النور",
  "business_email": "info@salon-alnoor.com",
  "business_phone": "0501234567",
  "email": "admin@salon-alnoor.com",
  "password": "Admin1234"
}
```

**Response 201:**
```json
{
  "id": 1,
  "email": "admin@salon-alnoor.com",
  "role": "admin",
  "business": 1,
  "is_active": true,
  "created_at": "2026-04-16T10:00:00Z"
}
```

---

### 1.2 تسجيل الدخول

```
POST /api/auth/login
```

**Request Body:**
```json
{
  "email": "admin@salon-alnoor.com",
  "password": "Admin1234"
}
```

**Response 200:**
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

### 1.3 تجديد التوكن

```
POST /api/auth/refresh
```

**Request Body:**
```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response 200:**
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

## 2. Public — رحلة الحجز (بدون مصادقة)

> جميع هذه المسارات تبدأ بـ `/api/public/{business_id}/`
> حيث `business_id` هو معرّف المنشأة المُدمج في رابط الصفحة.

### 2.1 جلب الخدمات النشطة للمنشأة

```
GET /api/public/{business_id}/services
```

**مثال:** `GET /api/public/1/services`

**Response 200:**
```json
[
  {
    "id": 1,
    "name": "قصة شعر",
    "duration_minutes": 30,
    "price": "50.00",
    "is_active": true
  },
  {
    "id": 2,
    "name": "صبغة شعر",
    "duration_minutes": 90,
    "price": "150.00",
    "is_active": true
  }
]
```

---

### 2.2 جلب الموظفين المتاحين لخدمة معينة

```
GET /api/public/{business_id}/staff?service_id={service_id}
```

**مثال:** `GET /api/public/1/staff?service_id=1`

**Response 200:**
```json
[
  {
    "id": 1,
    "email": "staff1@salon-alnoor.com"
  },
  {
    "id": 2,
    "email": "staff2@salon-alnoor.com"
  }
]
```

---

### 2.3 جلب الأوقات المتاحة للحجز

```
GET /api/public/{business_id}/slots?service_id={id}&staff_id={id}&date=YYYY-MM-DD
```

**مثال:** `GET /api/public/1/slots?service_id=1&staff_id=1&date=2026-04-20`

**Response 200:**
```json
{
  "date": "2026-04-20",
  "slots": [
    "09:00:00",
    "09:30:00",
    "10:00:00",
    "10:30:00",
    "14:00:00",
    "14:30:00"
  ]
}
```

---

### 2.4 إنشاء حجز جديد (Guest)

```
POST /api/public/{business_id}/bookings
```

**مثال:** `POST /api/public/1/bookings`

**Request Body:**
```json
{
  "customer_name": "محمد علي",
  "customer_email": "mohammed@example.com",
  "customer_phone": "0551234567",
  "service_id": 1,
  "staff_id": 1,
  "start_datetime": "2026-04-20T09:00:00Z"
}
```

**Response 201:**
```json
{
  "id": 10,
  "reference_code": "ABC123",
  "business": 1,
  "service": 1,
  "service_name": "قصة شعر",
  "staff": 1,
  "staff_email": "staff1@salon-alnoor.com",
  "customer": {
    "id": 5,
    "name": "محمد علي",
    "email": "mohammed@example.com",
    "phone": "0551234567"
  },
  "start_datetime": "2026-04-20T09:00:00Z",
  "end_datetime": "2026-04-20T09:30:00Z",
  "status": "confirmed",
  "created_at": "2026-04-16T10:15:00Z"
}
```

---

### 2.5 إلغاء حجز من طرف العميل

```
POST /api/public/bookings/{reference_code}/cancel
```

**مثال:** `POST /api/public/bookings/ABC123/cancel`

**Request Body:** _(فارغ — لا يوجد body)_

**Response 200:**
```json
{
  "detail": "Booking cancelled.",
  "reference_code": "ABC123"
}
```

---

## 3. Admin — Services (يتطلب Bearer Token)

> Header: `Authorization: Bearer <access_token>`

### 3.1 قائمة الخدمات

```
GET /api/services/
```

**Response 200:**
```json
[
  {
    "id": 1,
    "name": "قصة شعر",
    "duration_minutes": 30,
    "price": "50.00",
    "is_active": true,
    "created_at": "2026-04-16T08:00:00Z"
  }
]
```

---

### 3.2 إضافة خدمة جديدة

```
POST /api/services/
```

**Request Body:**
```json
{
  "name": "قصة شعر",
  "duration_minutes": 30,
  "price": "50.00"
}
```

**Response 201:** _(نفس شكل الـ Response في 3.1 لعنصر واحد)_

---

### 3.3 تفاصيل خدمة

```
GET /api/services/{id}
```

**Response 200:** _(نفس شكل عنصر واحد من 3.1)_

---

### 3.4 تعديل خدمة (تعطيل / تفعيل / تحديث)

```
PATCH /api/services/{id}
```

**Request Body (مثال تعطيل):**
```json
{
  "is_active": false
}
```

**Response 200:** _(الخدمة بعد التعديل)_

---

## 4. Admin — Staff (يتطلب Bearer Token)

### 4.1 قائمة الموظفين

```
GET /api/staff/
```

**Response 200:**
```json
[
  {
    "id": 1,
    "email": "staff1@salon-alnoor.com",
    "is_active": true,
    "created_at": "2026-04-16T08:00:00Z",
    "working_hours": [
      {
        "id": 1,
        "day_of_week": 0,
        "start_time": "09:00:00",
        "end_time": "17:00:00"
      }
    ],
    "services": [
      {
        "id": 1,
        "service_id": 1,
        "service_name": "قصة شعر"
      }
    ]
  }
]
```

---

### 4.2 إضافة موظف جديد

```
POST /api/staff/
```

**Request Body:**
```json
{
  "email": "newstaff@salon-alnoor.com",
  "password": "Staff1234"
}
```

**Response 201:** _(نفس شكل عنصر واحد من 4.1)_

---

### 4.3 تعطيل / تفعيل موظف

```
PATCH /api/staff/{id}
```

**Request Body:**
```json
{
  "is_active": false
}
```

**Response 200:** _(بيانات الموظف بعد التعديل)_

---

### 4.4 ربط موظف بخدمة

```
POST /api/staff/{id}/services
```

**Request Body:**
```json
{
  "service_id": 2
}
```

**Response 201:**
```json
{
  "detail": "Service linked."
}
```

---

### 4.5 إلغاء ربط موظف بخدمة

```
DELETE /api/staff/{id}/services/{service_id}
```

**Response 204:** _(فارغ)_

---

### 4.6 تحديد يوم عمل للموظف

```
PUT /api/staff/{id}/working-hours
```

**Request Body:**
```json
{
  "day_of_week": 0,
  "start_time": "09:00:00",
  "end_time": "17:00:00"
}
```

> `day_of_week`: 0=الاثنين، 1=الثلاثاء، 2=الأربعاء، 3=الخميس، 4=الجمعة، 5=السبت، 6=الأحد

**Response 200:**
```json
{
  "id": 1,
  "day_of_week": 0,
  "start_time": "09:00:00",
  "end_time": "17:00:00"
}
```

---

### 4.7 حذف يوم عمل

```
DELETE /api/staff/{id}/working-hours/{day_of_week}
```

**Response 204:** _(فارغ)_

---

## 5. Admin — Bookings (يتطلب Bearer Token)

### 5.1 قائمة حجوزات المنشأة

```
GET /api/bookings/
```

**Response 200:**
```json
[
  {
    "id": 10,
    "reference_code": "ABC123",
    "business": 1,
    "service": 1,
    "service_name": "قصة شعر",
    "staff": 1,
    "staff_email": "staff1@salon-alnoor.com",
    "customer": {
      "id": 5,
      "name": "محمد علي",
      "email": "mohammed@example.com",
      "phone": "0551234567"
    },
    "start_datetime": "2026-04-20T09:00:00Z",
    "end_datetime": "2026-04-20T09:30:00Z",
    "status": "confirmed",
    "created_at": "2026-04-16T10:15:00Z"
  }
]
```

---

### 5.2 إلغاء حجز من طرف المنشأة

```
POST /api/bookings/{id}/cancel
```

**Request Body:** _(فارغ — لا يوجد body)_

**Response 200:** _(بيانات الحجز بعد الإلغاء، `status: "cancelled"`)_

---

## ملخص جميع الـ Endpoints

| # | Method | Endpoint | المصادقة | الوصف |
|---|--------|----------|----------|-------|
| 1 | POST | `/api/auth/register` | لا | تسجيل منشأة جديدة |
| 2 | POST | `/api/auth/login` | لا | تسجيل دخول |
| 3 | POST | `/api/auth/refresh` | لا | تجديد التوكن |
| 4 | GET | `/api/public/{business_id}/services` | لا | الخدمات النشطة |
| 5 | GET | `/api/public/{business_id}/staff?service_id=` | لا | الموظفون للخدمة |
| 6 | GET | `/api/public/{business_id}/slots?...` | لا | الأوقات المتاحة |
| 7 | POST | `/api/public/{business_id}/bookings` | لا | إنشاء حجز (Guest) |
| 8 | POST | `/api/public/bookings/{reference_code}/cancel` | لا | إلغاء حجز (العميل) |
| 9 | GET | `/api/services/` | Bearer | قائمة الخدمات |
| 10 | POST | `/api/services/` | Bearer | إضافة خدمة |
| 11 | GET | `/api/services/{id}` | Bearer | تفاصيل خدمة |
| 12 | PATCH | `/api/services/{id}` | Bearer | تعديل خدمة |
| 13 | GET | `/api/staff/` | Bearer | قائمة الموظفين |
| 14 | POST | `/api/staff/` | Bearer | إضافة موظف |
| 15 | PATCH | `/api/staff/{id}` | Bearer | تعطيل/تفعيل موظف |
| 16 | POST | `/api/staff/{id}/services` | Bearer | ربط موظف بخدمة |
| 17 | DELETE | `/api/staff/{id}/services/{service_id}` | Bearer | إلغاء الربط |
| 18 | PUT | `/api/staff/{id}/working-hours` | Bearer | تحديد يوم عمل |
| 19 | DELETE | `/api/staff/{id}/working-hours/{day_of_week}` | Bearer | حذف يوم عمل |
| 20 | GET | `/api/bookings/` | Bearer | قائمة الحجوزات |
| 21 | POST | `/api/bookings/{id}/cancel` | Bearer | إلغاء حجز (المنشأة) |

---

## رحلة الاستخدام الأساسية (Customer Flow)

```
1. GET  /api/public/{business_id}/services
        → المستخدم يختار الخدمة

2. GET  /api/public/{business_id}/staff?service_id={id}
        → المستخدم يختار الموظف

3. GET  /api/public/{business_id}/slots?service_id={id}&staff_id={id}&date={YYYY-MM-DD}
        → المستخدم يختار الوقت المناسب

4. POST /api/public/{business_id}/bookings
        → المستخدم يدخل بياناته ويتم تأكيد الحجز
        → يحصل على reference_code

5. POST /api/public/bookings/{reference_code}/cancel
        → (اختياري) إلغاء الحجز
```

---

## حالات الخطأ الشائعة

| الحالة | Status | Response |
|--------|--------|----------|
| بيانات غير صحيحة | 400 | `{"field": ["error message"]}` |
| غير مصادق | 401 | `{"detail": "Authentication credentials were not provided."}` |
| غير مخوّل | 403 | `{"detail": "Only business admins can perform this action."}` |
| غير موجود | 404 | `{"detail": "Not found."}` |
| تضارب في الحجز | 400 | `{"non_field_errors": ["This time slot conflicts with an existing booking."]}` |
