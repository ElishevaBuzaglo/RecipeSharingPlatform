from models.models import User, db

def get_user_by_id(user_id):
    """שליפת משתמש לפי ID"""
    return User.query.get(user_id)

def get_user_by_email(email):
    """שליפת משתמש לפי אימייל"""
    return User.query.filter_by(email=email).first()

def get_user_by_username(username):
    """שליפת משתמש לפי שם משתמש"""
    return User.query.filter_by(username=username).first()

def create_user(username, email, password_hash):
    """יצירת משתמש חדש כ-Reader ושימוש ב-save()"""
    new_user = User(
        username=username,
        email=email,
        password=password_hash,
        role='Reader',
        requested_upgrade=False,
        is_approved_uploader=False,
        is_blocked=False
    )
    new_user.save()  # מתודה מה-BaseModel המבצעת add ו-commit
    return new_user

def update_user_request_upgrade(user_id):
    """עדכון סטטוס בקשת שדרוג למשתמש קיים"""
    user = User.query.get(user_id)
    if user:
        user.requested_upgrade = True
        user.save()  # שמירה למסד הנתונים
        return True
    return False