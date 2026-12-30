"""Flask routes for SkillBridge. Business logic lives in services/."""
from flask import Flask, jsonify, render_template, request

from config import load_env
from services import ai_roadmap, readiness
from services.gap_analyzer import CAREERS, validate_profile


def create_app():
    """Application factory."""
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

    def body():
        return request.get_json(silent=True)

    @app.errorhandler(ValueError)
    def bad_input(error):
        return jsonify(error=str(error)), 400

    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/profile")
    def profile_page():
        return render_template("profile.html")

    @app.get("/dashboard")
    def dashboard():
        return render_template("dashboard.html")

    @app.get("/api/careers")
    def careers():
        return jsonify(CAREERS)

    @app.post("/api/profile")
    def profile():
        return jsonify(validate_profile(body())), 201

    @app.post("/api/analyze")
    def analyze():
        return jsonify(readiness.report(validate_profile(body()))["gaps"])

    @app.post("/api/score")
    def score():
        return jsonify(readiness.report(validate_profile(body())))

    @app.post("/api/roadmap")
    def roadmap():
        student = validate_profile(body())
        return jsonify(ai_roadmap.generate(student, readiness.report(student)))

    @app.post("/api/simulate")
    def simulate():
        data = body()
        student = validate_profile(data)
        return jsonify(readiness.simulate(student, data.get("added", [])))

    return app


load_env()
app = create_app()

if __name__ == "__main__":
    app.run()
