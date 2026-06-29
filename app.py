from flask import Flask, request, jsonify
from celery.result import AsyncResult
from pipeline import run_pipeline
from celery_worker import celery
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()

    if not data or "text" not in data:
        return jsonify({
            "error": "Request body must be JSON with a 'text' field"
        }), 400

    text = data["text"].strip()

    if not text:
        return jsonify({
            "error": "text field cannot be empty"
        }), 400

    if len(text) > 10000:
        return jsonify({
            "error": "text too long. Maximum 10000 characters."
        }), 400

    task_id = run_pipeline(text)

    logger.info(f"Pipeline started with task_id: {task_id}")

    return jsonify({
        "task_id": task_id,
        "status": "processing",
        "message": "Your text is being analyzed. Poll /results/<task_id> for results."
    }), 202


@app.route("/results/<task_id>", methods=["GET"])
def get_results(task_id):
    task = AsyncResult(task_id, app=celery)

    if task.state == "PENDING":
        return jsonify({
            "task_id": task_id,
            "status": "pending",
            "message": "Task is waiting in queue"
        }), 202

    if task.state == "STARTED":
        return jsonify({
            "task_id": task_id,
            "status": "started",
            "message": "Task is currently running"
        }), 202

    if task.state == "FAILURE":
        return jsonify({
            "task_id": task_id,
            "status": "failed",
            "error": str(task.info),
        }), 500

    if task.state == "SUCCESS":
        return jsonify({
            "task_id": task_id,
            "status": "success",
            "result": task.result,
        }), 200

    return jsonify({
        "task_id": task_id,
        "status": task.state,
    }), 202


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)