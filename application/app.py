from flask import Flask, redirect, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import random
import time
import logging


class HealthCheckFilter(logging.Filter):
    def filter(self, record):
        return '/health' not in record.getMessage()


START_TIME = time.time()
logging.basicConfig(format='{"time":"%(asctime)s","level":"%(levelname)s","message":"%(message)s"}')
log = logging.getLogger('werkzeug')
log.addFilter(HealthCheckFilter())

app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["3 per minute"],
    headers_enabled=True,
    storage_uri="memory://"
)


@app.route("/sergei", methods=["GET"])
def sergei_route():
    return "Sergei Fixed It!\n"


@app.route("/raditya", methods=["GET"])
def raditya_route():
    return "Raditya Is Batman!\n"


@app.route("/", methods=["GET"])
def root_route():
    return redirect(random.choice(["/raditya", "/sergei"]), code=302)  # nosec B311


@app.route("/health", methods=["GET"])
@limiter.exempt
def health():
    return jsonify({
        "status": "healthy",
        "uptime_seconds": round(time.time() - START_TIME, 2),
        "version": "1.0.0"
    }), 200


@app.errorhandler(404)
def page_not_found(e):
    return jsonify({"error": "page not found", "status": 404}), 404


@app.errorhandler(429)
def rate_limit_exceeded(e):
    return jsonify({"error": "rate limit exceeded"}), 429


if __name__ == "__main__":
    app.run()