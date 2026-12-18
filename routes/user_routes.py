from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from services.user_service import register_user_service, login_user_service, request_upgrade_service

user_bp = Blueprint('user_bp', __name__)

@user_bp.route('/register', methods=['POST'])
def register():
    """
    רישום משתמש חדש במערכת
    ---
    tags: [Users]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [username, email, password]
          properties:
            username: {type: string, example: "cohen123"}
            email: {type: string, example: "user@example.com"}
            password: {type: string, example: "Pass1234!"}
    responses:
      201: {description: "המשתמש נוצר בהצלחה"}
      400: {description: "נתונים לא תקינים או מייל קיים"}
    """
    data = request.get_json()
    result, status = register_user_service(
        data.get('username'),
        data.get('email'),
        data.get('password')
    )
    return jsonify(result), status

@user_bp.route('/login', methods=['POST'])
def login():
    """
    התחברות וקבלת Token (JWT)
    ---
    tags: [Users]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [email, password]
          properties:
            email: {type: string, example: "user@example.com"}
            password: {type: string, example: "Pass1234!"}
    responses:
      200: {description: "התחברות הצליחה, מחזיר טוקן ופרטי משתמש"}
      401: {description: "אימייל או סיסמה שגויים"}
    """
    data = request.get_json()
    result, status = login_user_service(data.get('email'), data.get('password'))

    if status == 200:
        # יצירת טוקן עם Claims עבור ה-Frontend והדקורטורים
        # אנחנו מוסיפים גם את is_blocked ל-Claims
        access_token = create_access_token(
            identity=str(result['user_id']),
            additional_claims={
                "role": result['role'],
                "is_approved": result['is_approved'],
                "is_blocked": result['is_blocked']
            }
        )
        result['token'] = access_token

    return jsonify(result), status

@user_bp.route('/request-upgrade', methods=['POST'])
@jwt_required()
def request_upgrade():
    """
    בקשת משתמש לשדרוג למעמד מעלה מתכונים (Uploader)
    ---
    tags: [Users]
    security:
      - Bearer: []
    responses:
      200: {description: "הבקשה נרשמה וממתינה לאישור מנהל"}
      401: {description: "משתמש לא מחובר"}
      404: {description: "משתמש לא נמצא"}
    """
    user_id = get_jwt_identity()
    result, status = request_upgrade_service(user_id)
    return jsonify(result), status