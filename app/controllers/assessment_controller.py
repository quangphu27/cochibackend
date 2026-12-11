"""Assessments API — teacher create MCQ/essay papers; students take via share link."""
from flask import Blueprint, request, jsonify

from app.middleware.auth_middleware import teacher_required
from app.services.assessment_service import AssessmentService

assessments_bp = Blueprint("assessments", __name__, url_prefix="/api/assessments")
service = AssessmentService()


@assessments_bp.route("", methods=["GET"])
@teacher_required
def list_mine(current_user):
    page = request.args.get("page", 1, type=int)
    result, status = service.list_mine(current_user["id"], page=page)
    return jsonify(result), status


@assessments_bp.route("", methods=["POST"])
@teacher_required
def create(current_user):
    result, status = service.create(current_user["id"], request.get_json() or {})
    return jsonify(result), status


@assessments_bp.route("/<assessment_id>", methods=["GET"])
@teacher_required
def get_one(assessment_id, current_user):
    result, status = service.get_mine(current_user["id"], assessment_id)
    return jsonify(result), status


@assessments_bp.route("/<assessment_id>", methods=["PUT"])
@teacher_required
def update(assessment_id, current_user):
    result, status = service.update(current_user["id"], assessment_id, request.get_json() or {})
    return jsonify(result), status


@assessments_bp.route("/<assessment_id>", methods=["DELETE"])
@teacher_required
def delete(assessment_id, current_user):
    result, status = service.delete(current_user["id"], assessment_id)
    return jsonify(result), status


@assessments_bp.route("/<assessment_id>/attempts", methods=["GET"])
@teacher_required
def list_attempts(assessment_id, current_user):
    page = request.args.get("page", 1, type=int)
    result, status = service.list_attempts(current_user["id"], assessment_id, page=page)
    return jsonify(result), status


@assessments_bp.route("/attempts/<attempt_id>/grade", methods=["PUT"])
@teacher_required
def grade_attempt(attempt_id, current_user):
    result, status = service.grade_attempt(current_user["id"], attempt_id, request.get_json() or {})
    return jsonify(result), status


@assessments_bp.route("/public/<share_code>", methods=["GET"])
def get_public(share_code):
    result, status = service.get_public(share_code)
    return jsonify(result), status


@assessments_bp.route("/public/<share_code>/submit", methods=["POST"])
def submit_public(share_code):
    result, status = service.submit_public(share_code, request.get_json() or {})
    return jsonify(result), status
