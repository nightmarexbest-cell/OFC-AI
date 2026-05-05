from flask import Flask, render_template, request, jsonify, redirect
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import uuid

app = Flask(__name__)

# 🔐 CONFIG
app.config["SECRET_KEY"] = "change-this-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

# -------------------
# DATABASE
# -------------------
class User(UserMixin, db.Model):
    id = db.Column(db.String, primary_key=True)
    username = db.Column(db.String(80), unique=True)

# -------------------
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

# -------------------
# ✅ SAFE AI (works online)
def ask_ai(message):
    return "OFC AI is live 🎉 (real AI coming next)"

# -------------------
# AUTH
# -------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]

        user = User.query.filter_by(username=username).first()

        if not user:
            user = User(id=str(uuid.uuid4()), username=username)
            db.session.add(user)
            db.session.commit()

        login_user(user)
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/login")

# -------------------
# MAIN
# -------------------
@app.route("/")
@login_required
def home():
    return render_template("index.html", user=current_user.username)

@app.route("/chat", methods=["POST"])
@login_required
def chat():
    message = request.json["message"]
    reply = ask_ai(message)
    return jsonify({"reply": reply})

# -------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)