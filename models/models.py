from flask_sqlalchemy import SQLAlchemy
import json

db = SQLAlchemy()

# --- מחלקת בסיס (BaseModel) ---
class BaseModel(db.Model):
    """
    מחלקה מופשטת שחוסכת כתיבת קוד חוזר.
    כל טבלה במערכת תירש ממנה אוטומטית ID ופונקציית שמירה מהירה.
    """
    __abstract__ = True
    id = db.Column(db.Integer, primary_key=True)

    def save(self):
        """מתודה המבצעת שמירה (commit) למסד הנתונים"""
        db.session.add(self)
        db.session.commit()


# --- מודל משתמש (User) ---
class User(BaseModel):
    """
    ניהול משתמשים והרשאות לפי דרישות האפיון.
    כולל מנגנון לבקשת שדרוג ואישור על ידי מנהל.
    """
    __tablename__ = 'users'
    username = db.Column(db.String(80),nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    # תפקידים: 'Admin' (מנהל), 'Uploader' (מעלה), 'Reader' (קורא - ברירת מחדל)
    role = db.Column(db.String(20), default='Reader')

    # האם המשתמש ביקש מהמנהל הרשאת העלאה? (מנגנון חכם לניהול בקשות)
    requested_upgrade = db.Column(db.Boolean, default=False)

    # שדות חדשים למנגנון החסימה והטופס
    is_blocked = db.Column(db.Boolean, default=False)
    block_count = db.Column(db.Integer, default=0)
    signed_terms = db.Column(db.Boolean, default=False)

    # האם המנהל אישר סופית את המשתמש כמעלה תוכן?
    is_approved_uploader = db.Column(db.Boolean, default=False)

    # קשר למתכונים שהמשתמש העלה (One-to-Many)
    recipes = db.relationship('Recipe', backref='author', lazy=True)
    # הוספת קשר לדירוגים כדי שנוכל לראות מי הגיב
    ratings = db.relationship('Rating', backref='commenter', lazy=True)

# --- מודל מתכון (Recipe) ---
class Recipe(BaseModel):
    """
    מודל המתכון המרכזי. כולל שדות לסינון, מיון וניהול גלריית תמונות מתקדמת.
    """
    __tablename__ = 'recipes'
    title = db.Column(db.String(100), nullable=False)
    instructions = db.Column(db.Text, nullable=False)  # הוראות ההכנה
    recipe_type = db.Column(db.String(20))  # כשרות: חלבי, בשרי, פרווה
    preparation_time = db.Column(db.Integer)  # זמן הכנה בדקות - לצורך מיון

    # ניהול תמונות: נתיב למקורית ו-JSON ל-3 הוריאציות הנוספות
    image_path = db.Column(db.String(255))
    variation_paths = db.Column(db.Text)  # נשמר כטקסט בפורמט JSON

    # מזהה המשתמש שהעלה את המתכון
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # קשרים: מחיקת מתכון תמחוק אוטומטית את רכיביו ודירוגיו (Cascade)
    ingredients = db.relationship('IngredientEntry', backref='recipe', lazy=True, cascade="all, delete-orphan")
    ratings = db.relationship('Rating', backref='recipe', lazy=True, cascade="all, delete-orphan")

    def set_variations(self, paths_list):
        """הופכת רשימת נתיבי תמונות לטקסט JSON עבור ה-DB"""
        self.variation_paths = json.dumps(paths_list)

    def get_variations(self):
        """מחזירה את נתיבי הוריאציות כרשימת פייתון לשימוש ב-Frontend/Angular"""
        return json.loads(self.variation_paths) if self.variation_paths else []


# --- מודל רכיב (IngredientEntry) ---
class IngredientEntry(BaseModel):
    """
    מייצג רכיב בודד במתכון. חיוני עבור אלגוריתם ה"חיפוש לפי רכיבים"
    """
    __tablename__ = 'ingredients'
    product = db.Column(db.String(100), nullable=False)  # למשל: 'קמח'
    amount = db.Column(db.Float, nullable=False)  # למשל: 2.5
    unit = db.Column(db.String(50))  # למשל: 'כוסות'
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)


# --- מודל דירוג (Rating) ---
class Rating(BaseModel):
    """
    מערכת דירוג (1-5). מאפשרת מיון מתכונים לפי פופולריות.
    """
    __tablename__ = 'ratings'
    score = db.Column(db.Integer, nullable=False)  # הציון שניתן (1-5)
    comment = db.Column(db.Text, nullable=True)  # שדה חדש: תגובה חופשית של המשתמש

    # קישור למשתמש שנתן את הדירוג
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    # קישור למתכון שקיבל את הדירוג
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)

    # מניעת מצב שבו משתמש מדרג את אותו מתכון יותר מפעם אחת
    __table_args__ = (
        db.UniqueConstraint('user_id', 'recipe_id', name='unique_user_recipe_rating'),
    )