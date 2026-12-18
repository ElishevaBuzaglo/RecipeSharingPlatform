<div dir="rtl">

[English](README.md) | **עברית**

# Recipe Sharing Platform API

‏API בפייתון (Flask) לשיתוף מתכונים. משתמשים יכולים לעיין במתכונים, לחפש לפי רכיבים, לדרג ולהגיב. מעלים מאושרים מפרסמים מתכונים עם תמונות, ומנהלים מנהלים משתמשים ותוכן.

## יכולות

- **תפקידים:** קורא (ברירת מחדל), מעלה (דורש אישור מנהל) ומנהל.
- **הרשאות והתחברות:** הרשמה והתחברות עם JWT. הסיסמאות נשמרות מוצפנות.
- **מתכונים:** העלאת מתכון עם רכיבים ותמונה. כל תמונה נשמרת ב-4 גרסאות: מקורית, ממוזערת (300px), לתצוגה (800px) ושחור-לבן.
- **חיפוש לפי רכיבים:** התוצאות ממוינות לפי אחוז התאמה (מתכונים מתחת ל-20% מסוננים), ומוצגים הרכיבים שיש והרכיבים שחסרים.
- **דירוגים ותגובות:** ציון 1-5 לכל משתמש לכל מתכון, עם תגובה אופציונלית. אפשר לעדכן דירוג קיים אחרי אישור.
- **ניהול ואכיפה:** מנהל יכול לחסום ולבטל חסימה של מעלים, ולמחוק כל מתכון. משתמש חסום משתחרר אחרי חתימה על טופס התחייבות.
- **סטטיסטיקות למנהל** ותיעוד אינטראקטיבי ב-**Swagger**.

## טכנולוגיות

‏Python 3.13, Flask, Flask-SQLAlchemy (SQLite), Flask-JWT-Extended, Pillow, flasgger (Swagger), python-dotenv.

## מבנה הפרויקט

```
App.py          # יצירת האפליקציה, הגדרות ובסיס הנתונים
routes/         # ניתובים: משתמשים, מתכונים, מנהל
services/       # לוגיקה עסקית
dal/            # שכבת גישה לנתונים
dto/            # אובייקטי העברת נתונים
models/         # מודלים של SQLAlchemy
permissions/    # דקורטורים admin_required ו-uploader_required
```

## הרצה

```powershell
# 1. יצירה והפעלה של סביבה וירטואלית
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. התקנת תלויות
pip install -r requirements.txt

# 3. יצירת קובץ .env מהתבנית
copy .env.example .env
```

ממלאים את `.env` (ראו `.env.example`). מפתח סודי יוצרים כך:

```
python -c "import secrets; print(secrets.token_hex(32))"
```

| משתנה | חובה | תיאור |
|---|---|---|
| `SECRET_KEY` | כן | מפתח סודי של Flask |
| `JWT_SECRET_KEY` | כן | מפתח לחתימה על טוקני JWT |
| `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` | בהרצה ראשונה | המנהל הראשון. נוצר רק אם אין עדיין מנהל |
| `FLASK_DEBUG` | לא | `1` לפיתוח מקומי בלבד |

השרת לא יעלה בלי `SECRET_KEY` ו-`JWT_SECRET_KEY`.

```powershell
# 4. הרצה
python App.py
```

‏השרת רץ בכתובת `http://127.0.0.1:5000`. התיעוד האינטראקטיבי: `http://127.0.0.1:5000/apidocs/`.

## סקירת ה-API

כל הנתיבים תחת `/api`. נתיב שמסומן "טוקן" דורש את הכותרת `Authorization: Bearer <token>`.

| שיטה | נתיב | גישה | תיאור |
|---|---|---|---|
| POST | `/users/register` | פתוח | הרשמה |
| POST | `/users/login` | פתוח | התחברות, מחזיר JWT |
| POST | `/users/request-upgrade` | טוקן | בקשה להפוך למעלה |
| GET | `/recipes/gallery` | פתוח | כל המתכונים |
| GET | `/recipes/<id>` | פתוח | מתכון מלא עם דירוגים |
| POST | `/recipes/search` | פתוח | חיפוש לפי רכיבים |
| POST | `/recipes/add` | מעלה | הוספת מתכון (multipart: שדה `data` ב-JSON ו-`image`) |
| GET | `/recipes/my-recipes` | טוקן | המתכונים שלי |
| POST | `/recipes/rate` | טוקן | דירוג ותגובה |
| DELETE | `/recipes/delete/<id>` | בעלים | מחיקת מתכון שלי |
| POST | `/recipes/sign-terms` | טוקן | חתימה על טופס לשחרור חסימה |
| GET | `/admin/pending-requests` | מנהל | בקשות שדרוג ממתינות |
| POST | `/admin/approve-user/<id>` | מנהל | אישור מעלה |
| POST | `/admin/block-user/<id>` | מנהל | חסימת משתמש |
| POST | `/admin/unblock-user/<id>` | מנהל | ביטול חסימה |
| DELETE | `/admin/delete-recipe/<id>` | מנהל | מחיקת כל מתכון |
| GET | `/admin/stats` | מנהל | סטטיסטיקות |

## הערות

- בסיס הנתונים (SQLite) והתמונות שהועלו נוצרים מקומית (`instance/`, `static/Uploads/`) ואינם חלק מה-repository.
- אין להעלות את קובץ `.env` לגיט.

</div>
