import getpass

from flask import Flask
from werkzeug.security import check_password_hash, generate_password_hash

from models import Booking, Trek, Users, db

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///trekking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "super_secret_key_for_sessions"

db.init_app(app)

with app.app_context():
    db.create_all()
    admin_user = Users.query.filter_by(role="admin").first()
    if not admin_user:
        print("first time setup detected.")
        print("creating default admin (admin@trek.com)...")
        hashed_psw = generate_password_hash("admin123")
        setup_psw = getpass.getpass("enter a secure password for this admin:")
        new_admin = Users(
            name="Super Admin",
            email="admin@trek.com",
            password=hashed_psw,
            role="admin",
            status="Active",
        )
        db.session.add(new_admin)
        db.session.commit()
        print(
            "Database is built and default admin is created. email: admin@trek.com, admin id: admin123"
        )


@app.route("/")
def home():
    return "Engine is running, database is connected!"


if __name__ == "__main__":
    app.run(debug=True, port=5000)
