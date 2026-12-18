import os, shutil, uuid, re
from PIL import Image
from models.models import Recipe, User
from dal.recipe_dal import (
    create_recipe, delete_recipe_from_db, get_recipe_by_id,
    get_all_recipes, get_rating, add_rating_to_db, update_rating_in_db
)

# נתיב הבסיס לאחסון תמונות
UPLOAD_BASE = os.path.join('static', 'uploads', 'recipes')


def validate_email_format(email):
    """בדיקה אם האימייל בפורמט תקין"""
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(pattern, email) is not None


def process_and_save_images(image_file):
    """עיבוד תמונה ל-4 וריאציות ושמירה בתיקייה ייחודית"""
    if not os.path.exists(UPLOAD_BASE):
        os.makedirs(UPLOAD_BASE, exist_ok=True)

    recipe_uuid = str(uuid.uuid4())
    folder_path = os.path.join(UPLOAD_BASE, recipe_uuid)
    os.makedirs(folder_path, exist_ok=True)

    img = Image.open(image_file)
    if img.mode in ("RGBA", "P"): img = img.convert("RGB")

    ext = ".jpg"
    orig_name = f"ORIGINAL_{recipe_uuid}{ext}"
    orig_path = os.path.join(folder_path, orig_name)
    img.save(orig_path, optimize=True, quality=95)

    variation_urls = []
    configs = {"THUMBNAIL": (300, 300), "DISPLAY": (800, 800), "GRAYSCALE": None}

    for v_type, size in configs.items():
        v_name = f"{v_type}_{recipe_uuid}.jpg"
        temp_img = img.copy()
        if size: temp_img.thumbnail(size)
        if v_type == "GRAYSCALE": temp_img = temp_img.convert("L")
        v_save_path = os.path.join(folder_path, v_name)
        temp_img.save(v_save_path, optimize=True, quality=85)
        variation_urls.append(f"/static/uploads/recipes/{recipe_uuid}/{v_name}")

    return f"/static/uploads/recipes/{recipe_uuid}/{orig_name}", variation_urls


def create_recipe_service(data, image_file, user_id):
    """יצירת מתכון חדש עם בדיקת חסימה"""
    user = User.query.get(user_id)
    if user and user.is_blocked:
        return {"error": "חשבונך חסום להעלאת תכנים. עליך לחתום על טופס התחייבות."}, 403

        # בדיקה משופרת: האם הקובץ קיים והאם יש לו שם (כלומר נבחר קובץ באמת)
    if image_file is None or image_file.filename == '':
        return {"error": "חובה לצרף תמונה תקינה"}, 400

    main_url, var_urls = process_and_save_images(image_file)
    data['image_path'], data['variation_paths'] = main_url, var_urls

    try:
        recipe = create_recipe(data, data.get('ingredients_list', []), user_id)
        return {"message": "המתכון נוצר בהצלחה", "id": recipe.id}, 201
    except Exception as e:
        folder_to_clean = os.path.join(UPLOAD_BASE, main_url.split('/')[-2])
        # shutil.rmtree(folder_to_clean, ignore_errors=True)
        return {"error": str(e)}, 500


def get_all_recipes_gallery_service():
    """שליפת כל המתכונים לגלריה כולל ממוצע דירוגים"""
    recipes = get_all_recipes()
    return [{
        "id": r.id,
        "title": r.title,
        "image": r.image_path,
        "author": r.author.username if r.author else "Unknown",
        "avg_rating": sum(rat.score for rat in r.ratings) / len(r.ratings) if r.ratings else 0
    } for r in recipes]


def get_my_recipes_service(user_id):
    """שליפת המתכונים שהמשתמש הנוכחי העלה"""
    user = User.query.get(user_id)
    if not user: return []
    return [{
        "id": r.id,
        "title": r.title,
        "image": r.image_path,
        "comments_count": len(r.ratings),
        "avg_rating": sum(rat.score for rat in r.ratings) / len(r.ratings) if r.ratings else 0
    } for r in user.recipes]


def get_full_recipe_details_service(recipe_id):
    """שליפת פרטי מתכון מלאים כולל תגובות ודירוגים"""
    recipe = get_recipe_by_id(recipe_id)
    if not recipe: return {"error": "המתכון לא נמצא"}, 404

    return {
        "id": recipe.id,
        "title": recipe.title,
        "instructions": recipe.instructions,
        "recipe_type": recipe.recipe_type,
        "preparation_time": recipe.preparation_time,
        "image": recipe.image_path,
        "author": recipe.author.username if recipe.author else "Unknown",
        "variations": recipe.get_variations(),
        "ingredients": [{"product": i.product, "amount": i.amount, "unit": i.unit} for i in recipe.ingredients],
        "ratings": [{"user": r.commenter.username, "score": r.score, "comment": r.comment} for r in recipe.ratings]
    }, 200


def search_by_ingredients_service(user_ingredients):
    """חיפוש חכם לפי רכיבים ואחוז התאמה"""
    all_recipes = get_all_recipes()
    user_set = set(i.lower().strip() for i in user_ingredients)
    results = []
    for recipe in all_recipes:
        recipe_set = set(i.product.lower() for i in recipe.ingredients)
        if not recipe_set: continue
        matches = user_set & recipe_set
        score = (len(matches) / len(recipe_set)) * 100
        if score >= 20:
            results.append({
                "id": recipe.id, "title": recipe.title, "score": round(score, 2),
                "image": recipe.image_path, "included": list(matches),
                "missing": list(recipe_set - user_set)
            })
    return sorted(results, key=lambda x: x['score'], reverse=True)


def rate_recipe_service(recipe_id, user_id, score, comment, update_if_exists=False):
    """דירוג מתכון ושימוש ב-save() לעדכון או יצירה"""
    if not (1 <= score <= 5): return {"error": "ציון 1-5 בלבד"}, 400
    existing = get_rating(recipe_id, user_id)
    if existing:
        if update_if_exists:
            update_rating_in_db(existing, score, comment)
            return {"message": "הדירוג עודכן בהצלחה"}, 200
        return {"message": "כבר דירגת מתכון זה", "needs_confirmation": True}, 409
    add_rating_to_db(user_id, recipe_id, score, comment)
    return {"message": "הדירוג נשמר בהצלחה"}, 201


def delete_recipe_service(recipe_id, user_id):
    """מחיקת מתכון כולל הקבצים הפיזיים שלו"""
    recipe = get_recipe_by_id(recipe_id)
    if not recipe or str(recipe.user_id) != str(user_id):
        return {"error": "אין לך הרשאה למחוק מתכון זה"}, 403

    if recipe.image_path:
        folder_path = os.path.join(UPLOAD_BASE, recipe.image_path.split('/')[-2])
        shutil.rmtree(folder_path, ignore_errors=True)

    delete_recipe_from_db(recipe_id)
    return {"message": "המתכון נמחק בהצלחה"}, 200