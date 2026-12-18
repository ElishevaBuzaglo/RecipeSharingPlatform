import os
import shutil
from dal.admin_dal import (
    get_pending_upgrades,
    approve_user_upgrade,
    get_admin_dashboard_stats,
    get_recipe_for_admin_delete,
    delete_recipe_from_db_admin,
    # פונקציות ה-DAL החדשות שצריך להוסיף ב-admin_dal:
    update_user_block_status,
    get_user_by_id_for_admin
)

UPLOAD_BASE = os.path.join('static', 'uploads', 'recipes')

# רשימת הממתינים לאישור
def list_pending_requests_service():
    pending = get_pending_upgrades()
    return [{"id": u.id, "username": u.username, "email": u.email} for u in pending]

# אישור המשתמש להעלות תוכן
def approve_uploader_service(user_id):
    if approve_user_upgrade(user_id):
        return {"message": "המשתמש אושר והרשאותיו עודכנו ל-Uploader"}, 200
    return {"error": "אישור המשתמש נכשל - משתמש לא נמצא"}, 404

# קבלת נתונים סטטיסטים
def get_admin_dashboard_stats_service():
    return get_admin_dashboard_stats()

# חסימת משתמש (על ידי מנהל)
def block_user_service(user_id):
    if update_user_block_status(user_id, True):
        return {"message": "המשתמש נחסם בהצלחה והעלאת מתכונים הוגבלה"}, 200
    return {"error": "לא ניתן לחסום - משתמש לא נמצא"}, 404

# ביטול חסימת משתמש (על ידי מנהל)
def unblock_user_service(user_id):
    if update_user_block_status(user_id, False):
        return {"message": "החסימה הוסרה והמשתמש יכול לחזור להעלות תוכן"}, 200
    return {"error": "ביטול חסימה נכשל - משתמש לא נמצא"}, 404

# לוגיקת חתימה על טופס (לשחרור חסימה עצמי)
def sign_terms_logic(user_id):
    user = get_user_by_id_for_admin(user_id)
    if user and user.is_blocked:
        user.is_blocked = False
        user.save()  # שימוש ב-save() מה-BaseModel
        return True
    return False

def admin_delete_recipe_service(recipe_id):
    """
    מנהל מוחק מתכון:
    1. איתור המתכון ומחיקת תיקיית התמונות מהשרת (כל 4 הוריאציות).
    2. מחיקת הרשומה מהמסד.
    """
    recipe = get_recipe_for_admin_delete(recipe_id)
    if not recipe:
        return {"error": "המתכון לא נמצא"}, 404

    # מחיקה פיזית של הקבצים
    if recipe.image_path:
        try:
            # התיקייה היא תמיד הרמה שמעל שם הקובץ (UUID)
            folder_name = recipe.image_path.split('/')[-2]
            folder_path = os.path.join(UPLOAD_BASE, folder_name)
            if os.path.exists(folder_path):
                shutil.rmtree(folder_path)
        except Exception as e:
            print(f"File System Error: {str(e)}")

    delete_recipe_from_db_admin(recipe)
    return {"message": "המתכון וכל קבציו נמחקו בהצלחה על ידי המנהל"}, 200