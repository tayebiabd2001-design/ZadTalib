from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

app = Flask(__name__)
app.secret_key = "zad-talib-secret"
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///zad_talib.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ===================== MODELS =====================
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    card_id = db.Column(db.String(20), unique=True)
    full_name = db.Column(db.String(100))
    university = db.Column(db.String(100))
    specialty = db.Column(db.String(100))
    group_name = db.Column(db.String(50))

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    room = db.Column(db.String(50))
    sender = db.Column(db.String(100))
    text = db.Column(db.String(500))

# ===================== ROUTES =====================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    if "student" not in session:
        return redirect("/")
    return render_template("dashboard.html", student=session["student"])

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    student = Student.query.filter_by(card_id=data["card_id"]).first()

    if student:
        session["student"] = {
            "name": student.full_name,
            "specialty": student.specialty,
            "group": student.group_name,
            "university": student.university
        }
        return jsonify({"status": "success"})
    return jsonify({"status": "error"})

@app.route("/api/chat/<room>", methods=["GET", "POST"])
def chat(room):
    if request.method == "POST":
        data = request.json
        msg = Message(room=room, sender=data["sender"], text=data["text"])
        db.session.add(msg)
        db.session.commit()
        return jsonify({"status": "sent"})

    messages = Message.query.filter_by(room=room).all()
    return jsonify([{"sender": m.sender, "text": m.text} for m in messages])

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ===================== START =====================
if __name__ == "__main__":
    db.create_all()

    # طالب تجريبي
    if not Student.query.first():
        demo = Student(
            card_id="20240001",
            full_name="طالب تجريبي",
            university="جامعة الجزائر",
            specialty="إعلام آلي",
            group_name="G1"
        )
        db.session.add(demo)
        db.session.commit()

    app.run(host="0.0.0.0", port=8080)