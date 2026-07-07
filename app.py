import getpass

from flask import Flask, flash, redirect, render_template, request, session, url_for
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
        setup_psw = getpass.getpass("enter a secure password for this admin:")
        hashed_psw = generate_password_hash(setup_psw)
        new_admin = Users(
            name="Super Admin",
            email="admin@trek.com",
            password=hashed_psw,
            role="admin",
            status="active",
        )
        db.session.add(new_admin)
        db.session.commit()
        print(
            "Database is built and default admin is created. email: admin@trek.com, admin password: use the password you entered before."
        )


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")
        phone = request.form.get("phone")
        emergencycontact = request.form.get("emergencycontact")
        yoe = request.form.get("yoe")

        existing_user = Users.query.filter_by(email=email).first()
        if existing_user:
            flash("Email already registered, please log in.", "danger")
            return redirect(url_for("login"))

        status = "pending" if role == "staff" else "active"
        hashed_psw = generate_password_hash(password)

        new_user = Users(
            name=name,
            email=email,
            password=hashed_psw,
            role=role,
            phone=phone,
            emergencycontact=emergencycontact,
            yoe=yoe,
            status=status,
        )
        db.session.add(new_user)
        db.session.commit()

        if role == "staff":
            flash("staff registeration completed, wait for admin approval.", "warning")
        if role == "user":
            flash("user registration completed! please log in!", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user1 = Users.query.filter_by(email=email).first()
        if user1 and check_password_hash(user1.password, password):
            if user1.status == "blacklisted":
                flash(
                    "Your account has been suspended by the admin, and you cannot move forward.",
                    "danger",
                )
                return redirect(url_for("login"))
            if user1.role == "staff" and user1.status == "pending":
                flash(
                    "Your registration is under verification. you will be notified when you're ready to go!",
                    "warning",
                )
                return redirect(url_for("login"))

            session["user_id"] = user1.id
            session["name"] = user1.name
            session["role"] = user1.role

            flash(f"Welcome back {user1.name}!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("invalid credentials. try again.", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("access denied. please login first.", "danger")
        return redirect(url_for("login"))
    return render_template("dashboard.html", name=session["name"], role=session["role"])


@app.route("/logout")
def logout():
    session.clear()
    flash("you have been logged out. thank you for using our services.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
