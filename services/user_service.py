import re
from werkzeug.security import generate_password_hash, check_password_hash
from dal.user_dal import (
    get_user_by_email, get_user_by_username, create_user,
    update_user_request_upgrade, get_user_by_id
)

def validate_email_format(email):
    """בדיקת Regex לפורמט אימייל תקין"""
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(pattern, email) is not None

def register_user_service(username, email, password):
    # 1. בדיקת פורמט אימייל
    if not validate_email_format(email):
        return {"error": "פורמט אימייל לא תקין"}, 400

    # 2. בדיקה אם המייל קיים
    if get_user_by_email(email):
        return {"error": "האימייל כבר קיים במערכת"}, 400

    # # 3. בדיקה אם שם המשתמש תפוס
    # if get_user_by_username(username):
    #     return {"error": "שם המשתמש כבר תפוס"}, 400

    try:
        hashed_pw = generate_password_hash(password)
        new_user = create_user(username, email, hashed_pw)
        return {"message": "המשתמש נוצר בהצלחה", "user_id": new_user.id}, 201
    except Exception as e:
        return {"error": f"שגיאה פנימית ביצירת המשתמש: {str(e)}"}, 500

def login_user_service(email, password):
    """
    לוגיקה להתחברות.
    מחזירה מילון עם נתוני המשתמש שיוכנסו ל-JWT ב-Route.
    """
    user = get_user_by_email(email)

    if not user or not check_password_hash(user.password, password):
        return {"error": "אימייל או סיסמה שגויים"}, 401

    # מחזירים את הפרטים שה-Route צריך בשביל ה-Claims ב-JWT
    return {
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "is_approved": user.is_approved_uploader,
        "is_blocked": user.is_blocked
    }, 200

def request_upgrade_service(user_id):
    """בקשת שדרוג למעמד Uploader"""
    success = update_user_request_upgrade(user_id)
    if success:
        return {"message": "הבקשה נרשמה וממתינה לאישור מנהל"}, 200
    return {"error": "משתמש לא נמצא"}, 404