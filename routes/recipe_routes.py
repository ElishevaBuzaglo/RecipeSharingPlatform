from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.recipe_service import (
    create_recipe_service, search_by_ingredients_service,
    delete_recipe_service, get_full_recipe_details_service,
    rate_recipe_service, get_all_recipes_gallery_service, get_my_recipes_service
)
from services.admin_service import sign_terms_logic
from permissions.decorators import uploader_required
import json

recipe_bp = Blueprint('recipe_bp', __name__)

@recipe_bp.route('/add', methods=['POST'])
@uploader_required
def add_recipe():
    """
    הוספת מתכון חדש (כולל עיבוד תמונה ובדיקת חסימה)
    ---
    tags: [Recipes]
    security:
      - Bearer: []
    consumes: [multipart/form-data]
    parameters:
      - name: data
        in: formData
        type: string
        required: true
        description: JSON string (title, instructions, recipe_type, preparation_time, ingredients_list)
      - name: image
        in: formData
        type: file
        required: true
        description: קובץ תמונה שיעובד ל-4 גדלים שונים
    responses:
      201: {description: "מתכון נוצר בהצלחה"}
      400: {description: "נתונים חסרים או לא תקינים"}
      403: {description: "משתמש חסום - יש לחתום על טופס התחייבות"}
    """
    try:
        recipe_data = json.loads(request.form.get('data'))
        image_file = request.files.get('image')
        user_id = get_jwt_identity()
        result, status = create_recipe_service(recipe_data, image_file, user_id)
        return jsonify(result), status
    except Exception as e:
        return jsonify({"error": "Invalid JSON in 'data' field"}), 400

@recipe_bp.route('/gallery', methods=['GET'])
def get_gallery():
    """
    גלריית מתכונים כללית
    ---
    tags: [Recipes]
    responses:
      200: {description: "רשימת כל המתכונים עם תמונות, מחברים וממוצע דירוגים"}
    """
    results = get_all_recipes_gallery_service()
    return jsonify(results), 200

@recipe_bp.route('/my-recipes', methods=['GET'])
@jwt_required()
def get_my_recipes():
    """
    המתכונים האישיים של המשתמש המחובר
    ---
    tags: [Recipes]
    security:
      - Bearer: []
    responses:
      200: {description: "רשימת המתכונים שהמשתמש העלה כולל כמות תגובות"}
    """
    user_id = get_jwt_identity()
    results = get_my_recipes_service(user_id)
    return jsonify(results), 200

@recipe_bp.route('/<int:recipe_id>', methods=['GET'])
def get_recipe(recipe_id):
    """
    שליפת מתכון מלא כולל תגובות ודירוגים
    ---
    tags: [Recipes]
    parameters:
      - name: recipe_id
        in: path
        type: integer
        required: true
    responses:
      200: {description: "פרטי מתכון מלאים, מצרכים, 4 וריאציות תמונה וכל התגובות"}
      404: {description: "לא נמצא"}
    """
    result, status = get_full_recipe_details_service(recipe_id)
    return jsonify(result), status

@recipe_bp.route('/search', methods=['POST'])
def search_recipes():
    """
    חיפוש מתכונים לפי רכיבים (Matching Score)
    ---
    tags: [Recipes]
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            ingredients: {type: array, items: {type: string}, example: ["קמח", "ביצים"]}
    responses:
      200: {description: "רשימת מתכונים ממוינת לפי אחוז התאמה"}
    """
    data = request.get_json()
    results = search_by_ingredients_service(data.get('ingredients', []))
    return jsonify(results), 200

@recipe_bp.route('/rate', methods=['POST'])
@jwt_required()
def rate_recipe():
    """
    דירוג ותגובה למתכון
    ---
    tags: [Recipes]
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [recipe_id, score]
          properties:
            recipe_id: {type: integer}
            score: {type: integer, minimum: 1, maximum: 5}
            comment: {type: string}
            update_if_exists: {type: boolean}
    responses:
      200: {description: "הדירוג עודכן"}
      201: {description: "הדירוג נשמר"}
      409: {description: "כבר קיים דירוג למשתמש זה"}
    """
    data = request.get_json()
    user_id = get_jwt_identity()
    result, status = rate_recipe_service(
        recipe_id=data.get('recipe_id'),
        user_id=user_id,
        score=data.get('score'),
        comment=data.get('comment', ""),
        update_if_exists=data.get('update_if_exists', False)
    )
    return jsonify(result), status

@recipe_bp.route('/delete/<int:recipe_id>', methods=['DELETE'])
@jwt_required()
def delete_recipe(recipe_id):
    """
    מחיקת מתכון (לבעלים בלבד)
    ---
    tags: [Recipes]
    security:
      - Bearer: []
    parameters:
      - name: recipe_id
        in: path
        type: integer
        required: true
    responses:
      200: {description: "המתכון וכל קבציו נמחקו"}
      403: {description: "אין הרשאה למחוק מתכון זה"}
    """
    user_id = get_jwt_identity()
    result, status = delete_recipe_service(recipe_id, user_id)
    return jsonify(result), status

@recipe_bp.route('/sign-terms', methods=['POST'])
@jwt_required()
def sign_terms():
    """
    חתימה על טופס התחייבות (לשחרור חסימה)
    ---
    tags: [Users]
    security:
      - Bearer: []
    responses:
      200: {description: "החסימה הוסרה בהצלחה"}
      400: {description: "המשתמש אינו חסום או שגיאה בתהליך"}
    """
    user_id = get_jwt_identity()
    if sign_terms_logic(user_id):
        return jsonify({"message": "חתמת על הטופס, החסימה הוסרה."}), 200
    return jsonify({"error": "לא ניתן לבצע חתימה"}), 400