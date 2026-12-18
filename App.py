import os
from flask import Flask
from flask_jwt_extended import JWTManager
from flasgger import Swagger
from models.models import db, User  # ייבוא המודלים לניהול ה-DB וה-Seeding
from werkzeug.security import generate_password_hash
from datetime import timedelta
from dotenv import load_dotenv

# ייבוא ה-Blueprints (חלוקת הניתובים לקבצים נפרדים)
from routes.user_routes import user_bp
from routes.admin_routes import admin_bp
from routes.recipe_routes import recipe_bp

# טעינת משתנים מקובץ .env (הקובץ לא עולה לגיט - ראו .env.example)
load_dotenv()


def _require_env(name):
    """סודות חייבים להגיע מהסביבה. עדיף שהשרת לא יעלה מאשר שירוץ עם מפתח ידוע."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name} (see .env.example)")
    return value


def create_app():
    """
    Application Factory - פונקציה המייצרת ומגדירה את השרת.
    שיטה זו מומלצת כדי לאפשר גמישות בבדיקות ובניהול ההגדרות.
    """
    app = Flask(__name__)

    # --- הגדרות (Configurations) ---

    basedir = os.path.abspath(os.path.dirname(__file__))

    # הגדרת נתיב לתיקיית instance ויצירתה אם אינה קיימת
    instance_path = os.path.join(basedir, 'instance')
    os.makedirs(instance_path, exist_ok=True)

    # הגדרת בסיס הנתונים בתוך תיקיית ה-instance
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(instance_path, 'recipes_v2.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # מפתחות סודיים להצפנת טוקנים (JWT) וסשנים
    app.config['SECRET_KEY'] = _require_env('SECRET_KEY')
    app.config['JWT_SECRET_KEY'] = _require_env('JWT_SECRET_KEY')

    # תוקף הטוקן - 24 שעות (נוח מאוד לשלב הפיתוח)
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

    # --- הרחבות (Extensions) ---
    db.init_app(app)  # חיבור ה-SQLAlchemy לאפליקציה
    jwt = JWTManager(app)  # הגדרת מנהל ה-JWT לזיהוי משתמשים

    # --- הגדרות Swagger (תיעוד ה-API) ---
    template = {
        "swagger": "2.0",
        "info": {
            "title": "Recipe Platform API",
            "description": "Backend System with Admin, Uploader and Reader roles",
            "version": "1.0.0"
        },
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "יש להזין: Bearer <your_token>"
            }
        }
    }
    Swagger(app, template=template)

    # --- רישום ה-Blueprints ---
    # כל קבוצת ניתובים מקבלת תחילית (prefix) משלה לסדר וארגון
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(recipe_bp, url_prefix='/api/recipes')

    # --- הקמת בסיס הנתונים ויצירת נתונים ראשוניים (Seeding) ---
    with app.app_context():
        db.create_all()  # יצירת הטבלאות במידה ואינן קיימות

        # יצירת מנהל מערכת (Admin) ראשוני אם הטבלה ריקה ממנהלים.
        # הפרטים מגיעים מהסביבה, כדי שלא יישמרו בקוד (ולא יידפסו ללוג).
        admin_exists = User.query.filter_by(role='Admin').first()
        admin_email = os.environ.get('ADMIN_EMAIL')
        admin_password = os.environ.get('ADMIN_PASSWORD')
        if not admin_exists:
            if admin_email and admin_password:
                first_admin = User(
                    username=os.environ.get('ADMIN_USERNAME', 'Admin'),
                    email=admin_email,
                    password=generate_password_hash(admin_password),
                    role='Admin',
                    is_approved_uploader=True,
                    requested_upgrade=False,
                    is_blocked=False
                )
                # שימוש ב-save() העקבי שלנו מה-BaseModel
                first_admin.save()
                print("\n[SEEDING] המנהל הראשוני נוצר.\n")
            else:
                print("\n[SEEDING] לא נוצר מנהל: הגדירי ADMIN_EMAIL ו-ADMIN_PASSWORD ב-.env\n")

    return app


# נקודת הכניסה של התוכנית
if __name__ == '__main__':
    app = create_app()
    # debug מאפשר הרצת קוד מרחוק דרך ה-debugger, לכן כבוי כברירת מחדל.
    # לפיתוח מקומי: FLASK_DEBUG=1 ב-.env
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1')