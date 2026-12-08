import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request

from db import (
    DEFAULT_DB_PATH,
    get_all_members,
    init_db,
    update_member_availability,
)


def create_app(db_path: Path | str | None = None) -> Flask:
    """Create and configure the Team Availability Tracker Flask application."""
    app = Flask(__name__)
    resolved_db_path = Path(db_path) if db_path is not None else DEFAULT_DB_PATH
    app.config["DATABASE"] = resolved_db_path

    init_db(resolved_db_path)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/members")
    def list_members():
        members = get_all_members(app.config["DATABASE"])
        return jsonify(members), 200

    @app.patch("/members/<int:member_id>")
    def patch_member(member_id: int):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or not isinstance(payload.get("available"), bool):
            return (
                jsonify({"error": "Request body must be JSON with boolean 'available'."}),
                400,
            )

        updated = update_member_availability(
            member_id=member_id,
            available=payload["available"],
            db_path=app.config["DATABASE"],
        )
        if updated is None:
            return jsonify({"error": f"Member with id {member_id} not found."}), 404

        return jsonify(updated), 200

    return app


app = create_app()

if __name__ == "__main__":
    debug_enabled = os.environ.get("FLASK_DEBUG", "0") == "1"
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=debug_enabled)
