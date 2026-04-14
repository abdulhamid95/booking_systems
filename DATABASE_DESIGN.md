# تصميم قاعدة البيانات - نظام إدارة الحجوزات

---

## قرارات التصميم الأساسية

- **User هو الكيان الوحيد للمصادقة** — صاحب المنشأة والموظف كلاهما User بأدوار مختلفة
- **Staff ليس كيانًا للمصادقة** — بل هو ملف تعريفي (Profile) مرتبط بـ User
- **Customer لا يملك حسابًا** — يُنشأ تلقائيًا عند الحجز (Guest Booking)، ويُعاد استخدامه إذا تكرر نفس البريد الإلكتروني
- **الوقت يُخزّن كـ datetime كامل** — لتبسيط حسابات منع التضارب

---

## الكيانات والحقول

### 1. User
يمثل أي شخص يسجّل دخوله إلى النظام (صاحب المنشأة أو الموظف).

| الحقل | النوع | القيود |
|-------|-------|--------|
| id | UUID / AutoField | Primary Key |
| email | EmailField | Unique, Not Null |
| password | CharField | Hashed |
| role | CharField | القيم: `admin` / `staff` |
| business | FK → Business | Not Null |
| is_active | BooleanField | افتراضي: True |
| created_at | DateTimeField | Auto |

> ملاحظة: `role=admin` هو صاحب المنشأة، `role=staff` هو الموظف.

---

### 2. Business
يمثل المنشأة التي تستخدم النظام.

| الحقل | النوع | القيود |
|-------|-------|--------|
| id | AutoField | Primary Key |
| name | CharField | Not Null |
| email | EmailField | Unique |
| phone | CharField | اختياري |
| address | TextField | اختياري |
| created_at | DateTimeField | Auto |

---

### 3. Staff
ملف تعريفي للموظف، مرتبط بـ User وبالمنشأة.

| الحقل | النوع | القيود |
|-------|-------|--------|
| id | AutoField | Primary Key |
| user | OneToOne → User | Not Null |
| business | FK → Business | Not Null |
| is_active | BooleanField | افتراضي: True |
| created_at | DateTimeField | Auto |

---

### 4. Service
يمثل الخدمة التي تقدمها المنشأة.

| الحقل | النوع | القيود |
|-------|-------|--------|
| id | AutoField | Primary Key |
| business | FK → Business | Not Null |
| name | CharField | Not Null |
| duration_minutes | PositiveIntegerField | Not Null, > 0 |
| price | DecimalField | Not Null, >= 0 |
| is_active | BooleanField | افتراضي: True |
| created_at | DateTimeField | Auto |

---

### 5. StaffService *(جدول العلاقة M2M)*
يربط الموظفين بالخدمات التي يقدمونها.

| الحقل | النوع | القيود |
|-------|-------|--------|
| id | AutoField | Primary Key |
| staff | FK → Staff | Not Null |
| service | FK → Service | Not Null |

> قيد: `(staff, service)` Unique Together — لا يتكرر نفس الربط.

---

### 6. WorkingHours
يمثل أوقات عمل كل موظف في كل يوم.

| الحقل | النوع | القيود |
|-------|-------|--------|
| id | AutoField | Primary Key |
| staff | FK → Staff | Not Null |
| day_of_week | IntegerField | 0=الاثنين … 6=الأحد |
| start_time | TimeField | Not Null |
| end_time | TimeField | Not Null, > start_time |

> قيد: `(staff, day_of_week)` Unique Together — لا يتكرر نفس اليوم لنفس الموظف.

---

### 7. Customer
يمثل العميل الذي يقوم بالحجز (بدون حساب).

| الحقل | النوع | القيود |
|-------|-------|--------|
| id | AutoField | Primary Key |
| name | CharField | Not Null |
| email | EmailField | Unique — يُعاد استخدامه إذا تكرر |
| phone | CharField | اختياري |
| created_at | DateTimeField | Auto |

---

### 8. Booking
يمثل عملية الحجز.

| الحقل | النوع | القيود |
|-------|-------|--------|
| id | AutoField | Primary Key |
| business | FK → Business | Not Null |
| service | FK → Service | Not Null |
| staff | FK → Staff | Not Null |
| customer | FK → Customer | Not Null |
| start_datetime | DateTimeField | Not Null |
| end_datetime | DateTimeField | Not Null, > start_datetime |
| status | CharField | القيم: `pending` / `confirmed` / `completed` / `cancelled` |
| reference_code | CharField | Unique, Not Null |
| created_at | DateTimeField | Auto |

> الحالة الافتراضية عند الإنشاء: `confirmed`

---

## العلاقات

```
Business ──< User          (كل مستخدم ينتمي إلى منشأة)
Business ──< Staff         (كل موظف ينتمي إلى منشأة)
Business ──< Service       (كل خدمة تنتمي إلى منشأة)
Business ──< Booking       (كل حجز تابع لمنشأة)

User ──── Staff            (OneToOne — الموظف له User للدخول)

Staff >──< Service         (M2M عبر StaffService)
Staff ──< WorkingHours     (جدول عمل الموظف)
Staff ──< Booking          (حجوزات الموظف)

Service ──< Booking        (كل حجز لخدمة واحدة)
Customer ──< Booking       (عميل يملك عدة حجوزات)
```

---

## القيود الكاملة

| # | القيد | المكان |
|---|-------|--------|
| 1 | لا يمكن أن يكون `end_datetime` قبل `start_datetime` | Booking |
| 2 | `end_datetime = start_datetime + service.duration_minutes` | Booking (منطق التطبيق) |
| 3 | لا يمكن حجز نفس الموظف في نفس الوقت (تضارب) | Booking (منطق التطبيق) |
| 4 | `start_datetime` يجب أن يقع ضمن WorkingHours للموظف | Booking (منطق التطبيق) |
| 5 | لا تظهر Service غير مفعلة (`is_active=False`) في صفحة الحجز | منطق التطبيق |
| 6 | لا يظهر Staff غير مفعّل (`is_active=False`) في صفحة الحجز | منطق التطبيق |
| 7 | `reference_code` فريد عالميًا لكل Booking | DB Unique |
| 8 | `(staff, day_of_week)` فريد في WorkingHours | DB Unique Together |
| 9 | `(staff, service)` فريد في StaffService | DB Unique Together |
| 10 | Staff يجب أن ينتمي لنفس Business الخاصة بالحجز | منطق التطبيق |
| 11 | Service يجب أن تنتمي لنفس Business الخاصة بالحجز | منطق التطبيق |

---

## دورة حياة الحجز

```
confirmed ──→ completed   (بعد انتهاء وقت الموعد)
confirmed ──→ cancelled   (من طرف العميل أو المنشأة)
```

> ملاحظة: حالة `pending` محجوزة للمستقبل إذا أُضيف نظام موافقة يدوية.


## الكيانات الأولى للتنفيذ

- Business
- User
- Service
- Staff
- Booking
