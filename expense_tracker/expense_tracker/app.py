# app.py
from flask import Flask
from config import Config
from extensions import db  # import the singleton db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)   # register db with this app

    # import and register blueprints after db is ready
    from routes import main
    app.register_blueprint(main)

    # create tables
    with app.app_context():
        db.create_all()

    return app

# create the app instance at import time so other modules get the same app/db
app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
