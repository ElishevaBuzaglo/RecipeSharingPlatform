from flask import Blueprint, jsonify
from services.admin_service import (
    list_pending_requests_service, approve_uploader_service,
    get_admin_dashboard_stats_service, admin_delete_recipe_service,
    block_user_service, unblock_user_service
)
from permissions.decorators import admin_required

admin_bp = Blueprint('admin_bp', __name__)

@admin_bp.route('/pending-requests', methods=['GET'])
@admin_required
def get_pending_requests():
    """
    רשימת בקשות שדרוג ממתינות (מנהל בלבד)
    ---
    tags: [Admin]
    security:
      - Bearer: []
    responses:
      200: {description: "רשימת ממתינים"}
    """
    result = list_pending_requests_service()
    return jsonify(result), 200

@admin_bp.route('/approve-user/<int:user_id>', methods=['POST'])
@admin_required
def approve_user(user_id):
    """
    אישור שדרוג משתמש ל-Uploader
    ---
    tags: [Admin]
    security:
      - Bearer: []
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
    responses:
      200: {description: "המשתמש אושר"}
    """
    result, status = approve_uploader_service(user_id)
    return jsonify(result), status

@admin_bp.route('/block-user/<int:user_id>', methods=['POST'])
@admin_required
def block_user(user_id):
    """
    חסימת משתמש מהעלאת תוכן (מנהל בלבד)
    ---
    tags: [Admin]
    security:
      - Bearer: []
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
    responses:
      200: {description: "המשתמש נחסם"}
    """
    result, status = block_user_service(user_id)
    return jsonify(result), status

@admin_bp.route('/unblock-user/<int:user_id>', methods=['POST'])
@admin_required
def unblock_user(user_id):
    """
    ביטול חסימת משתמש (מנהל בלבד)
    ---
    tags: [Admin]
    security:
      - Bearer: []
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
    responses:
      200: {description: "החסימה הוסרה"}
    """
    result, status = unblock_user_service(user_id)
    return jsonify(result), status

@admin_bp.route('/delete-recipe/<int:recipe_id>', methods=['DELETE'])
@admin_required
def delete_recipe(recipe_id):
    """
    מחיקה כפויה של מתכון כולל קבציו (מנהל בלבד)
    ---
    tags: [Admin]
    security:
      - Bearer: []
    parameters:
      - name: recipe_id
        in: path
        type: integer
        required: true
    responses:
      200: {description: "המתכון נמחק"}
    """
    result, status = admin_delete_recipe_service(recipe_id)
    return jsonify(result), status

@admin_bp.route('/stats', methods=['GET'])
@admin_required
def get_stats():
    """
    נתוני BI ללוח הבקרה (מנהל בלבד)
    ---
    tags: [Admin]
    security:
      - Bearer: []
    responses:
      200: {description: "נתוני סטטיסטיקה"}
    """
    result = get_admin_dashboard_stats_service()
    return jsonify(result), 200