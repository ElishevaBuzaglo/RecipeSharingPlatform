from functools import wraps
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.models import User


# ---------------------------------------------------------
# דקורטור 1: בדיקת הרשאת מנהל (Admin)
# ---------------------------------------------------------
def admin_required(f):
    @wraps(f)
    @jwt_required()  # קודם כל בודק שיש טוקן תקין
    def decorated_function(*args, **kwargs):
        # שליפת ה-ID של המשתמש מתוך הטוקן
        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        # בדיקה שהמשתמש קיים ושתפקידו Admin
        if not user or user.role != 'Admin':
            return jsonify({"message": "גישת מנהל בלבד! אין לך הרשאות מתאימות."}), 403

        return f(*args, **kwargs)

    return decorated_function


# ---------------------------------------------------------
# דקורטור 2: בדיקת הרשאת מעלה מתכונים מאושר (Uploader)
# ---------------------------------------------------------
def uploader_required(f):
    @wraps(f)
    @jwt_required()
    def decorated_function(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        # בדיקה שהמשתמש קיים
        if not user:
            return jsonify({"message": "משתמש לא נמצא."}), 404

        # לוגיקת הרשאות:
        # 1. מנהל (Admin) מקבל גישה אוטומטית להכל.
        # 2. משתמש בתפקיד Uploader חייב להיות גם מאושר (is_approved_uploader).
        is_authorized = (user.role == 'Admin') or (user.is_approved_uploader)

        if not is_authorized:
            return jsonify({"message": "רק משתמשי תוכן מאושרים יכולים לבצע פעולה זו."}), 403

        return f(*args, **kwargs)

    return decorated_function