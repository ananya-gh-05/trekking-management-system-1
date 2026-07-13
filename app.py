from datetime import datetime
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from models import Booking, Trek, Users, db

app=Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"]="sqlite:///trekking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"]=False
app.config["SECRET_KEY"]="super_secret_key_for_sessions"

db.init_app(app)

with app.app_context():
    db.create_all()
    admin_user=Users.query.filter_by(role="admin").first()
    if not admin_user:
        print("first time setup detected.")
        print("creating default admin (admin@trek.com)...")
        setup_psw="password"
        hashed_psw=generate_password_hash(setup_psw)
        new_admin=Users(
            name="Super Admin",
            email="admin@trek.com",
            password=hashed_psw,
            role="admin",
            status="active",
        )
        db.session.add(new_admin)
        db.session.commit()
        print("Database is built and default admin is created. email: admin@trek.com, admin password: use the password you entered before.")


@app.route("/")
def home():
    if "user_id" in session:
        user_role=session.get("role")
        if user_role=="admin":
            return redirect(url_for("admin_dashboard"))
        elif user_role=="staff":
            return redirect(url_for("staff_dashboard"))
        else:
            return redirect(url_for("trekker_dashboard"))
    return redirect(url_for("login"))


# login and register routes
@app.route("/register", methods=["POST", "GET"])
def register():
    if request.method=="POST":
        name=request.form.get("name")
        email=request.form.get("email")
        password=request.form.get("password")
        role=request.form.get("role")
        phone=request.form.get("phone")
        emergencycontact=request.form.get("emergencycontact")
        yoe=request.form.get("yoe")

        if role=="user" and not emergencycontact:
            flash("Emergency contact is mandatory to be filled for a trekker.","danger")
            return redirect(url_for("register"))
        if role=="staff" and not yoe:
            flash("Years of experience is mandatory to be filled for a staff member.","danger")
            return redirect(url_for("register"))
        existing_user=Users.query.filter_by(email=email).first()
        if existing_user:
            flash("Email already registered, please log in.", "danger")
            return redirect(url_for("login"))

        status="pending" if role=="staff" else "active"
        hashed_psw=generate_password_hash(password)

        new_user=Users(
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

        if role=="staff":
            flash("staff registeration completed, wait for admin approval.","warning")
        if role=="user":
            flash("user registration completed! please log in!","success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        email=request.form.get("email")
        password=request.form.get("password")
        user1=Users.query.filter_by(email=email).first()
        if user1 and check_password_hash(user1.password,password):
            if user1.status=="blacklisted":
                flash("Your account has been suspended by the admin, and you cannot move forward.","danger",)
                return redirect(url_for("login"))
            if user1.role=="staff" and user1.status=="pending":
                flash("Your registration is under verification. you will be notified when you're ready to go!","warning",)
                return redirect(url_for("login"))

            session["user_id"]=user1.id
            session["name"]=user1.name
            session["role"]=user1.role

            flash(f"Welcome back {user1.name}!","success")
            if user1.role=="admin":
                return redirect(url_for("admin_dashboard"))
            elif user1.role=="staff":
                return redirect(url_for("staff_dashboard"))
            else:
                return redirect(url_for("trekker_dashboard"))
        else:
            flash("invalid credentials. try again.","danger")
            return redirect(url_for("login"))

    return render_template("login.html")


# admin dashboard and operations routes
@app.route("/admin/dashboard")
def admin_dashboard():
    if session.get("role")!="admin":
        flash("access denied. please login first.", "danger")
        return redirect(url_for("login"))

    if session.get("role")=="admin":
        total_treks=Trek.query.count()
        total_users=Users.query.filter_by(role="user").count()
        total_staff=Users.query.filter_by(role="staff").count()
        total_bookings=Booking.query.count()
        all_treks=Trek.query.all()
        pending_staff=Users.query.filter_by(role="staff",status="pending").all()
        active_staff=Users.query.filter_by(role="staff",status="active").all()
        return render_template("admin/admin_dashboard.html",
            name=session["name"],
            total_treks=total_treks,
            total_users=total_users,
            total_staff=total_staff,
            total_bookings=total_bookings,
            all_treks=all_treks,
            pending_staff=pending_staff,
            active_staff=active_staff,
        )


@app.route("/admin/approve_staff/<int:staff_id>", methods=["POST"])
def approve_staff(staff_id):
    if session.get("role")!="admin":
        flash("Unauthorized access!","danger")
        return redirect(url_for("login"))

    staff1=Users.query.get(staff_id)
    if staff1 and staff1.role=="staff":
        staff1.status="active"
        db.session.commit()
        flash(f"Staff member {staff1.name} has been approved.","success")

    return redirect(url_for("admin_dashboard")+"#staffpendingtable")


@app.route("/admin/reject_staff/<int:staff_id>", methods=["POST"])
def reject_staff(staff_id):
    if session.get("role") != "admin":
        flash("Unauthorized access!", "danger")
        return redirect(url_for("login"))

    staff1 = Users.query.get(staff_id)
    if staff1 and staff1.role == "staff":
        db.session.delete(staff1)
        db.session.commit()
        flash(f"Staff member {staff1.name} has been rejected.", "danger")

    return redirect(url_for("admin_dashboard")+"#staffpendingtable")


@app.route("/admin/blacklist_staff/<int:staff_id>",methods=["POST"])
def blacklist_staff(staff_id):
    if session.get("role")!="admin":
        flash("Unauthorized access detected!","danger")
        return redirect(url_for("login"))

    staff1=Users.query.get(staff_id)
    if staff1 and staff1.role=="staff":
        staff1.status="blacklisted"
        db.session.commit()
        flash(f"Staff member {staff1.name} has been blacklisted.","danger")

    return redirect(url_for("admin_dashboard")+"#staffpendingtable")


@app.route("/admin/create_trek",methods=["POST","GET"])
def create_trek():
    if session.get("role")!="admin":
        flash("Unauthorised access detected!","danger")
        return redirect(url_for("login"))
    if request.method=="POST":
        name=request.form.get("name")
        location=request.form.get("location")
        difficulty=request.form.get("difficulty")
        available_slots=request.form.get("available_slots")
        meeting_point=request.form.get("meeting_point")
        cost=request.form.get("cost")
        start_date_str=request.form.get("start_date")
        end_date_str=request.form.get("end_date")

        start_date=datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date=datetime.strptime(end_date_str, "%Y-%m-%d").date()

        if start_date<date.today():
            flash("Error: The start date of the trek cannot be in the past!","danger")
            return redirect(url_for("create_trek"))
        if start_date>end_date:
            flash("Error: The start date of the trek cannot be AFTER the end date!","danger")
            return redirect(url_for("create_trek"))

        duration=(end_date-start_date).days
        if duration==0:
            duration=1

        new_trek = Trek(
            name=name,
            location=location,
            difficulty=difficulty,
            duration_days=int(duration),
            available_slots=int(available_slots),
            start_date=start_date,
            end_date=end_date,
            meeting_point=meeting_point,
            status="open",
            cost=float(cost),
        )
        db.session.add(new_trek)
        db.session.commit()
        flash(f"Success! {name} has been added to the system.", "success")
        return redirect(url_for("admin_dashboard"))

    return render_template("admin/create_trek.html")


@app.route("/admin/edit_trek_status/<int:trek_id>", methods=["POST"])
def edit_trek_status(trek_id):
    if session.get('role')!='admin':
        flash("Unauthorized access!", "danger")
        return redirect(url_for('login'))

    trek=Trek.query.get_or_404(trek_id)
    new_status=request.form.get("status")
    assigned_staff_id=request.form.get("staff_id")

    if new_status:
        clean_status=new_status.strip().lower()
        if clean_status in ['open', 'closed', 'completed']:
            trek.status=clean_status
        else:
            flash(f"Invalid status value: {new_status}", "danger")
            return redirect(url_for('admin_dashboard') + "#assigning")

    if "staff_id" in request.form:
        if assigned_staff_id and assigned_staff_id != "None":
            new_staff_id = int(assigned_staff_id)
            overlapping_trek=Trek.query.filter(
                Trek.staff_id==new_staff_id,
                Trek.id!=trek.id,
                Trek.start_date<=trek.end_date,
                Trek.end_date>=trek.start_date
            ).first()
            if overlapping_trek:
                flash("Assignment failed as the selected guide has already been assigned a trek with overlapping timings.","danger")
                return redirect(url_for("admin_dashboard"))
            trek.staff_id=new_staff_id
        else:
            trek.staff_id = None

    db.session.commit()
    flash(f"Successfully updated details for {trek.name}.", "success")
    return redirect(url_for('admin_dashboard'))


# staff dashboard and operations routes
@app.route("/staff/dashboard")
def staff_dashboard():
    if session.get("role")!="staff":
        flash("Unauthorised access detected.","danger")
        return redirect(url_for("login"))
    current_staff_id=session.get("user_id")
    staffs_treks=Trek.query.filter_by(staff_id=current_staff_id).all()

    return render_template("staff/staff_dashboard.html",staff_treks=staffs_treks)


@app.route("/staff/view_manifest/<int:trek_id>")
def view_manifest(trek_id):
    if session.get("role")!="staff":
        flash("Unauthorized access detected.","danger")
        return redirect(url_for("login"))
    trek=Trek.query.get_or_404(trek_id)
    if trek.staff_id!=session.get("user_id"):
        flash("Access denied. You are not assigned to this trekking expedition.", "danger")
        return redirect(url_for("staff_dashboard"))
    manifest=Booking.query.filter_by(trek_id=trek_id).all()
    return render_template("staff/manifest.html",trek=trek,manifest=manifest)


@app.route("/staff/update_trek/<int:trek_id>", methods=["POST"])
def staff_update_trek(trek_id):
    if session.get("role")!="staff":
        flash("Unauthorized access. Staff only.","danger")
        return redirect(url_for("login"))

    trek=Trek.query.get_or_404(trek_id)

    if trek.staff_id!=session.get("user_id"):
        flash("Unauthorized access detected.","danger")
        return redirect(url_for("staff_dashboard"))

    new_status=request.form.get("status")
    new_slots=request.form.get("available_slots")
    if new_status in ['open','closed','started','completed']:
        trek.status=new_status
    if new_slots is not None:
        trek.available_slots=int(new_slots)
    db.session.commit()
    flash(f"Operational details for trek {trek.name} have been updated.","success")
    return redirect(url_for("staff_dashboard"))


@app.route("/staff/cancel_booking/<int:booking_id>", methods=["POST"])
def staff_cancel_booking(booking_id):
    if session.get("role")!="staff":
        flash("Unauthorized access detected.","danger")
        return redirect(url_for("login"))

    booking=Booking.query.get_or_404(booking_id)
    trek=booking.trek

    if trek.staff_id!=session.get("user_id"):
        flash("Unauthorized access detected. You are not the assigned guide.","danger")
        return redirect(url_for("staff_dashboard"))

    db.session.delete(booking)
    trek.available_slots+=1
    db.session.commit()
    flash("Booking cancelled. One slot has been added back to the capacity.","success")
    return redirect(url_for("view_manifest",trek_id=trek.id))



# trekker dashboard and trekker action routes
@app.route("/dashboard", methods=["GET"])
def trekker_dashboard():
    if session.get("role")!="user":
        flash("Unauthorized access detected.","danger")
        return redirect(url_for("login"))

    current_user_id=session.get("user_id")
    search_query=request.args.get("search","")
    difficulty_filter=request.args.get("difficulty","")
    location_filter=request.args.get("location","")

    query=Trek.query.filter_by(status="open")
    if search_query:
        query=query.filter(Trek.name.ilike(f"%{search_query}%"))
    if difficulty_filter:
        query=query.filter_by(difficulty=difficulty_filter)
    if location_filter:
        query=query.filter(Trek.location.ilike(f"%{location_filter}%"))

    open_treks=query.all()

    locations=db.session.query(Trek.location).filter_by(status="open").distinct().all()
    unique_locations=[loc[0] for loc in locations]

    active_bookings = Booking.query.join(Trek).filter(Booking.user_id == current_user_id,Trek.status != 'completed').order_by(Booking.booking_date.desc()).all()

    my_bookings=Booking.query.filter_by(user_id=current_user_id).order_by(Booking.booking_date.desc()).all()

    return render_template(
        "user/user_dashboard.html",
        name=session["name"],
        open_treks=open_treks,
        my_bookings=my_bookings,
        unique_locations=unique_locations,
        active_bookings=active_bookings,
        search_query=search_query,
        difficulty_filter=difficulty_filter,
        location_filter=location_filter
    )


@app.route("/history",methods=["GET"])
def trekker_history():
    if session.get("role")!="user":
        flash("Unauthorized access detected.","danger")
        return redirect(url_for("login"))

    current_user_id=session.get("user_id")

    past_history=Booking.query.join(Trek).filter(
        Booking.user_id==current_user_id,
        Trek.status=='completed').order_by(Booking.booking_date.desc()).all()
    return render_template("user/history.html",past_history=past_history)


@app.route("/book_trek/<int:trek_id>",methods=["POST"])
def book_trek(trek_id):
    if session.get("role")!="user":
        flash("Unauthorized access detected.","danger")
        return redirect(url_for("login"))
    current_user_id=session.get("user_id")
    trek=Trek.query.get_or_404(trek_id)

    if trek.available_slots<=0:
        flash(f"Sorry, {trek.name} is fully booked!","danger")
        return redirect(url_for("trekker_dashboard"))

    existing_booking=Booking.query.filter_by(user_id=current_user_id,trek_id=trek_id).first()
    if existing_booking:
        flash("You have already booked a slot for this trek.","danger")
        return redirect(url_for("trekker_dashboard"))
    trek.available_slots-=1
    new_booking=Booking(
        user_id=current_user_id,
        trek_id=trek_id,
        booking_date=datetime.utcnow()
    )
    db.session.add(new_booking)
    db.session.commit()
    flash(f"You have successfully booked a slot for the {trek.name} trek!","success")
    return redirect(url_for("trekker_dashboard"))



# logoout
@app.route("/logout")
def logout():
    session.clear()
    flash("you have been logged out. thank you for using our services.", "success")
    return redirect(url_for("login"))



if __name__ == "__main__":
    app.run(debug=True, port=5000)
