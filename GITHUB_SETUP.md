# نشر AQARMESH على GitHub

هذا الدليل يفترض أنك صاحب حساب GitHub وتريد إنشاء مستودع عام باسم `aqarmesh`.

## 1. أنشئ المستودع

1. سجّل الدخول إلى GitHub.
2. أنشئ مستودعاً جديداً باسم `aqarmesh` واجعله **Public**.
3. لا تطلب من GitHub إنشاء README أو License أو `.gitignore`؛ هذه الملفات موجودة في المشروع بالفعل.
4. لا ترفع قاعدة بيانات حقيقية أو ملفات عملاء.

## 2. ارفع النسخة الأولية

افتح PowerShell داخل مجلد المشروع المستخرج، ثم نفّذ:

```powershell
git init -b main
git add .
git status
git commit -m "Initial AQARMESH alpha release"
git remote add origin https://github.com/YOUR-GITHUB-USERNAME/aqarmesh.git
git push -u origin main
```

استبدل `YOUR-GITHUB-USERNAME` باسم حساب GitHub الحقيقي. سيطلب GitHub المصادقة وفق إعداد جهازك؛ لا تضع كلمة مرورك أو رمز الوصول داخل ملفات المشروع أو المحادثات.

إن لم تضبط هوية Git على جهازك بعد، عيّنها محلياً لهذا المستودع قبل تنفيذ `git commit`:

```powershell
git config user.name "Your public contributor name"
git config user.email "Your verified GitHub email or GitHub noreply address"
```

## 3. بعد النشر

- تأكد أن صفحة المشروع تعرض `README.md` و`README.ar.md`.
- تحقق من تبويب **Actions** وانتظر نجاح الاختبارات على Python 3.11 و3.12 و3.13.
- فعّل Issues وميزة الإبلاغ الأمني الخاص إن كانت متاحة.
- أضف وصف المشروع والوسوم: `real-estate`, `crm`, `property-matching`, `arabic`, `fastapi`, `open-source`.
- لا تدّعِ وجود مستخدمين أو تنزيلات أو مساهمين لم تحدث فعلاً.

## 4. بناء سجل صيانة حقيقي

بعد النشر، استقبل ملاحظات مستخدمين فعليين، وحوّل المشكلات القابلة للتكرار إلى Issues، وراجع طلبات السحب، واختبر كل إصدار، ووثّق التغييرات في `CHANGELOG.md`. احتفظ بسجل واضح لما صلحته وما راجعته وما أصدرته بصفتك المشرف الفعلي.

وجود المستودع العام وحده لا يثبت وجود مشروع واسع الاستخدام أو صيانة نشطة، ولا يضمن القبول في أي برنامج دعم.
