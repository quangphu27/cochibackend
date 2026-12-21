"""Seed ĐỀ ÔN THI HK1 – Tiếng Anh 10 (Global Success) cho tài khoản giáo viên.

1) cd frontend && node scripts/export-hk1-lop10-gs.mjs   (tạo seed_hk1_lop10_gs.json)
2) cd backend && .\\.venv\\Scripts\\python.exe scripts\\seed_hk1_lop10_gs.py

Chạy lại sẽ cập nhật đề cùng tiêu đề (không tạo trùng).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv

load_dotenv()

from app import create_app
from app.extensions import get_db
from app.models.collections import COLLECTIONS
from app.services.assessment_service import AssessmentService

TEACHER_EMAIL = os.environ.get("SEED_TEACHER_EMAIL", "giaovien@gmail.com")
FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")

with open(os.path.join(os.path.dirname(__file__), "seed_hk1_lop10_gs.json"), encoding="utf-8") as f:
    DATA = json.load(f)


def main():
    app = create_app()
    with app.app_context():
        db = get_db()
        teacher = db[COLLECTIONS["users"]].find_one({"email": TEACHER_EMAIL.lower()})
        if not teacher:
            print(f"Không tìm thấy giáo viên: {TEACHER_EMAIL}")
            sys.exit(1)
        teacher_id = str(teacher["_id"])

        body = {
            "title": DATA["title"],
            "description": DATA["description"],
            "time_limit_minutes": DATA["time_limit_minutes"],
            "status": "published",
            "score_scale": DATA["score_scale"],
            "passages": DATA["passages"],
            "questions": DATA["questions"],
        }

        service = AssessmentService()
        existing = db[COLLECTIONS["assessments"]].find_one(
            {"created_by": teacher_id, "title": DATA["title"], "status": {"$ne": "closed"}}
        )
        if existing:
            result, status = service.update(teacher_id, str(existing["_id"]), body)
            action = "Đã cập nhật đề."
        else:
            result, status = service.create(teacher_id, body)
            action = "Đã tạo đề thành công."
        if status >= 400:
            print("Lỗi:", result)
            sys.exit(1)

        item = result.get("item") or {}
        code = item.get("share_code") or (existing or {}).get("share_code")
        print(action)
        print(f"id: {item.get('id') or (existing or {}).get('_id')}")
        print(f"share_code: {code}")
        print(f"questions: {item.get('question_count') or len(DATA['questions'])}")
        print(f"link: {FRONTEND_ORIGIN.rstrip('/')}/lam-bai/{code}")


if __name__ == "__main__":
    main()
