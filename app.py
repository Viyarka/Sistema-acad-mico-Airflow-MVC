from __future__ import annotations

from flask import Flask, redirect, render_template, request, session, url_for

from routes import alumnos_bp, asignaturas_bp, auth_bp, main_bp, matriculas_bp, profesores_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-change-in-production"

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(profesores_bp)
    app.register_blueprint(alumnos_bp)
    app.register_blueprint(asignaturas_bp)
    app.register_blueprint(matriculas_bp)

    @app.before_request
    def require_login():
        if request.endpoint in (None, "static", "auth.login"):
            return None
        if request.endpoint and request.endpoint.startswith("auth."):
            return None
        if "username" not in session:
            return redirect(url_for("auth.login"))
        return None

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("errors/500.html"), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
