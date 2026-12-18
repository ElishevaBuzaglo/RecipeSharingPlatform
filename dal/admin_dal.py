from models.models import User, Recipe, db

def get_pending_upgrades():
    """
    שליפת כל המשתמשים שביקשו שדרוג (requested_upgrade=True)
    אך טרם אושרו על ידי מנהל (is_approved_uploader=False).
    """
    return User.query.filter_by(requested_upgrade=True, is_approved_uploader=False).all()

def approve_user_upgrade(user_id):
    """
    עדכון סטטוס המשתמש למעלה תכנים מאושר ושינוי התפקיד ל-Uploader.
    """
    try:
        user = User.query.get(user_id)
        if user:
            user.is_approved_uploader = True
            user.role = 'Uploader'
            user.requested_upgrade = False  # הבקשה טופלה
            user.save()
            return True
        return False
    except Exception:
        db.session.rollback()
        return False

def update_user_block_status(user_id, block_status):
    """
    עדכון מצב חסימה של משתמש (חסימה או שחרור חסימה).
    """
    try:
        user = User.query.get(user_id)
        if user:
            user.is_blocked = block_status
            user.save()
            return True
        return False
    except Exception:
        db.session.rollback()
        return False

def get_user_by_id_for_admin(user_id):
    """
    שליפת משתמש לפי ID (משמש ללוגיקת חתימה על טופס).
    """
    return User.query.get(user_id)

def get_recipe_for_admin_delete(recipe_id):
    """
    שליפת אובייקט המתכון לפני מחיקה (משמש את ה-Service לצורך איתור נתיב התמונות).
    """
    return Recipe.query.get(recipe_id)

def delete_recipe_from_db_admin(recipe_obj):
    """
    מחיקת המתכון מהמסד.
    בזכות ה-cascade="all, delete-orphan" שהגדרת במודל,
    זה ימחק אוטומטית גם את המצרכים והדירוגים שלו.
    """
    try:
        db.session.delete(recipe_obj)
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False

def get_admin_dashboard_stats():
    """
    שליפת נתוני BI עבור המנהל.
    """
    return {
        "total_users": User.query.count(),
        "total_recipes": Recipe.query.count(),
        "pending_upgrades": User.query.filter_by(requested_upgrade=True, is_approved_uploader=False).count()
    }