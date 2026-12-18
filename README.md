**English** | [עברית](README.he.md)

# Recipe Sharing Platform API

A Flask REST API for sharing recipes. Users can browse, search by ingredients, rate and comment. Approved uploaders can publish recipes with images, and admins manage users and content.

## Features

- **Roles:** Reader (default), Uploader (needs admin approval), Admin.
- **Authentication:** register and login with JWT. Passwords are stored hashed.
- **Recipes:** upload a recipe with ingredients and an image. Each image is saved in 4 variations: original, thumbnail (300px), display (800px) and grayscale.
- **Search by ingredients:** results are ranked by a matching score (recipes under 20% match are filtered out), and show which ingredients are included and which are missing.
- **Ratings and comments:** 1-5 score per user per recipe, with an optional comment. A user can update an existing rating after confirmation.
- **Moderation:** admins can block and unblock uploaders and delete any recipe. A blocked user is released after signing a terms form.
- **Admin dashboard stats** and an interactive **Swagger** documentation.

## Tech stack

Python 3.13, Flask, Flask-SQLAlchemy (SQLite), Flask-JWT-Extended, Pillow, flasgger (Swagger), python-dotenv.

## Project structure

```
App.py          # app factory, config, DB setup
routes/         # Flask blueprints: users, recipes, admin
services/       # business logic
dal/            # database access layer
dto/            # data transfer objects
models/         # SQLAlchemy models
permissions/    # admin_required / uploader_required decorators
```

## Getting started

```powershell
# 1. create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. install dependencies
pip install -r requirements.txt

# 3. create your .env from the template
copy .env.example .env
```

Fill in `.env` (see `.env.example`). Generate each secret key with:

```
python -c "import secrets; print(secrets.token_hex(32))"
```

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | yes | Flask secret key |
| `JWT_SECRET_KEY` | yes | key used to sign JWT tokens |
| `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` | for first run | the first admin, created only if no admin exists |
| `FLASK_DEBUG` | no | set to `1` for local development only |

The server will not start without `SECRET_KEY` and `JWT_SECRET_KEY`.

```powershell
# 4. run
python App.py
```

The API runs on `http://127.0.0.1:5000`. Interactive docs: `http://127.0.0.1:5000/apidocs/`.

## API overview

All routes are under `/api`. Routes marked with a token need `Authorization: Bearer <token>`.

| Method | Route | Access | Description |
|---|---|---|---|
| POST | `/users/register` | public | register |
| POST | `/users/login` | public | login, returns a JWT |
| POST | `/users/request-upgrade` | token | ask to become an uploader |
| GET | `/recipes/gallery` | public | all recipes |
| GET | `/recipes/<id>` | public | full recipe with ratings |
| POST | `/recipes/search` | public | search by ingredients |
| POST | `/recipes/add` | uploader | add a recipe (multipart: `data` JSON + `image`) |
| GET | `/recipes/my-recipes` | token | my recipes |
| POST | `/recipes/rate` | token | rate and comment |
| DELETE | `/recipes/delete/<id>` | owner | delete my recipe |
| POST | `/recipes/sign-terms` | token | sign the form to be unblocked |
| GET | `/admin/pending-requests` | admin | pending upgrade requests |
| POST | `/admin/approve-user/<id>` | admin | approve an uploader |
| POST | `/admin/block-user/<id>` | admin | block a user |
| POST | `/admin/unblock-user/<id>` | admin | unblock a user |
| DELETE | `/admin/delete-recipe/<id>` | admin | delete any recipe |
| GET | `/admin/stats` | admin | dashboard statistics |

## Notes

- The SQLite database and uploaded images are created locally (`instance/`, `static/Uploads/`) and are not part of the repository.
- Never commit your `.env` file.
