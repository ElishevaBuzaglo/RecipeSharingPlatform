from models.models import Recipe, IngredientEntry, Rating, db

def create_recipe(recipe_data, ingredients_list, user_id):
    """יצירת מתכון ומצרכים. שימוש ב-flush ל-ID וב-save לסיום."""
    try:
        new_recipe = Recipe(
            title=recipe_data.get('title'),
            instructions=recipe_data.get('instructions'),
            recipe_type=recipe_data.get('recipe_type'),
            preparation_time=recipe_data.get('preparation_time'),
            image_path=recipe_data.get('image_path'),
            user_id=user_id
        )
        new_recipe.set_variations(recipe_data.get('variation_paths', []))

        db.session.add(new_recipe)
        db.session.flush()

        for ing in ingredients_list:
            new_ingredient = IngredientEntry(
                product=ing.get('product', '').lower().strip(),
                amount=ing.get('amount', 0),
                unit=ing.get('unit', ''),
                recipe_id=new_recipe.id
            )
            db.session.add(new_ingredient)

        new_recipe.save() # שימוש במתודה שלך
        return new_recipe
    except Exception as e:
        db.session.rollback()
        raise e

def delete_recipe_from_db(recipe_id):
    """מחיקת מתכון"""
    try:
        recipe = Recipe.query.get(recipe_id)
        if recipe:
            db.session.delete(recipe)
            db.session.commit()
            return True
        return False
    except Exception:
        db.session.rollback()
        return False

def get_all_recipes():
    return Recipe.query.all()

def get_recipe_by_id(recipe_id):
    return Recipe.query.get(recipe_id)

def get_rating(r_id, u_id):
    return Rating.query.filter_by(recipe_id=r_id, user_id=u_id).first()

def add_rating_to_db(u_id, r_id, score, comment=None):
    """הוספת דירוג חדש עם save()"""
    try:
        new_rating = Rating(user_id=u_id, recipe_id=r_id, score=score, comment=comment)
        new_rating.save()
        return True
    except Exception:
        db.session.rollback()
        return False

def update_rating_in_db(rating_obj, score, comment=None):
    """עדכון דירוג קיים עם save()"""
    try:
        rating_obj.score = score
        rating_obj.comment = comment
        rating_obj.save()
        return True
    except Exception:
        db.session.rollback()
        return False