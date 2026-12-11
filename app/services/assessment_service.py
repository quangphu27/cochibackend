"""Teacher-authored assessments (MCQ + essay) with guest student take via share link."""
import secrets
import string
from datetime import datetime

from app.models.collections import COLLECTIONS
from app.repositories.base import BaseRepository


class AssessmentRepo(BaseRepository):
    collection_name = COLLECTIONS["assessments"]


class AttemptRepo(BaseRepository):
    collection_name = COLLECTIONS["assessment_attempts"]


assessment_repo = AssessmentRepo()
attempt_repo = AttemptRepo()

MAX_QUESTIONS = 100
MAX_TITLE = 200


def _share_code(n=8):
    alphabet = string.ascii_letters + string.digits
    for _ in range(20):
        code = "".join(secrets.choice(alphabet) for _ in range(n))
        if not assessment_repo.find_one({"share_code": code}):
            return code
    return secrets.token_urlsafe(8)[:10]


def _clean_questions(raw):
    out = []
    for i, q in enumerate(raw or []):
        if not isinstance(q, dict):
            continue
        qtype = (q.get("type") or "mcq").strip().lower()
        if qtype not in ("mcq", "essay"):
            continue
        prompt = (q.get("prompt") or q.get("question") or "").strip()
        if not prompt:
            continue
        try:
            points = float(q.get("points", 10))
        except (TypeError, ValueError):
            points = 10.0
        points = max(0.01, min(20.0, round(float(points), 4)))
        item = {
            "id": (q.get("id") or f"q{i + 1}").strip()[:40],
            "type": qtype,
            "prompt": prompt[:2000],
            "points": points,
        }
        if qtype == "mcq":
            options = [str(o).strip()[:300] for o in (q.get("options") or []) if str(o).strip()]
            if len(options) < 2:
                continue
            try:
                correct = int(q.get("correct_index", q.get("correctIndex", 0)))
            except (TypeError, ValueError):
                correct = 0
            correct = max(0, min(len(options) - 1, correct))
            item["options"] = options[:8]
            item["correct_index"] = correct
            item["explanation"] = (q.get("explanation") or q.get("explain") or "").strip()[:1000]
        else:
            item["rubric"] = (q.get("rubric") or "").strip()[:500]
            item["explanation"] = (q.get("explanation") or q.get("explain") or "").strip()[:1000]
        out.append(item)
        if len(out) >= MAX_QUESTIONS:
            break
    return out


def _public_questions(questions):
    pub = []
    for q in questions or []:
        item = {
            "id": q.get("id"),
            "type": q.get("type"),
            "prompt": q.get("prompt"),
            "points": q.get("points", 1),
        }
        if q.get("type") == "mcq":
            item["options"] = q.get("options") or []
        else:
            item["rubric"] = q.get("rubric") or ""
        pub.append(item)
    return pub


def _grade_answers(questions, answers):
    by_id = {}
    for a in answers or []:
        if isinstance(a, dict) and a.get("question_id"):
            by_id[str(a["question_id"])] = a

    rows = []
    auto_score = 0.0
    max_auto = 0.0
    essay_pending = False

    for q in questions or []:
        qid = str(q.get("id"))
        ans = by_id.get(qid) or {}
        points = float(q.get("points") or 1)
        if q.get("type") == "mcq":
            max_auto += points
            try:
                chosen = int(ans.get("value"))
            except (TypeError, ValueError):
                chosen = None
            correct = int(q.get("correct_index", 0))
            ok = chosen is not None and chosen == correct
            earned = points if ok else 0.0
            auto_score += earned
            options = q.get("options") or []
            rows.append(
                {
                    "question_id": qid,
                    "type": "mcq",
                    "prompt": q.get("prompt") or "",
                    "options": options,
                    "correct": ok,
                    "chosen": chosen,
                    "correct_index": correct,
                    "correct_option": options[correct] if 0 <= correct < len(options) else "",
                    "chosen_option": options[chosen] if chosen is not None and 0 <= chosen < len(options) else "",
                    "explanation": q.get("explanation") or "",
                    "points": points,
                    "earned": earned,
                }
            )
        else:
            essay_pending = True
            text = str(ans.get("value") or "").strip()[:5000]
            rows.append(
                {
                    "question_id": qid,
                    "type": "essay",
                    "prompt": q.get("prompt") or "",
                    "text": text,
                    "points": points,
                    "earned": None,
                    "needs_manual": True,
                    "explanation": q.get("explanation") or "",
                }
            )

    return {
        "results": rows,
        "auto_score": round(auto_score, 2),
        "max_auto_score": round(max_auto, 2),
        "essay_pending": essay_pending,
        "max_total": round(sum(float(q.get("points") or 1) for q in (questions or [])), 2),
    }


class AssessmentService:
    def list_mine(self, user_id: str, page: int = 1, limit: int = 30):
        return assessment_repo.find_all(
            {"created_by": user_id},
            page=page,
            limit=min(limit, 100),
            sort=[("updated_at", -1)],
        ), 200

    def get_mine(self, user_id: str, assessment_id: str):
        item = assessment_repo.find_by_id(assessment_id)
        if not item or item.get("created_by") != user_id:
            return {"error": "Không tìm thấy đề"}, 404
        return {"item": item}, 200

    def create(self, user_id: str, body: dict):
        title = (body.get("title") or "").strip() or "Đề kiểm tra mới"
        questions = _clean_questions(body.get("questions"))
        if len(questions) < 1:
            return {"error": "Cần ít nhất 1 câu hỏi (trắc nghiệm hoặc tự luận)"}, 400
        status = (body.get("status") or "published").strip()
        if status not in ("draft", "published", "closed"):
            status = "published"
        try:
            time_limit = int(body.get("time_limit_minutes") or 0)
        except (TypeError, ValueError):
            time_limit = 0
        time_limit = max(0, min(300, time_limit))

        doc = {
            "title": title[:MAX_TITLE],
            "description": (body.get("description") or "").strip()[:1000],
            "share_code": _share_code(),
            "created_by": user_id,
            "status": status,
            "questions": questions,
            "time_limit_minutes": time_limit,
            "question_count": len(questions),
            "mcq_count": sum(1 for q in questions if q["type"] == "mcq"),
            "essay_count": sum(1 for q in questions if q["type"] == "essay"),
        }
        created = assessment_repo.create(doc)
        return {"item": created}, 201

    def update(self, user_id: str, assessment_id: str, body: dict):
        existing = assessment_repo.find_by_id(assessment_id)
        if not existing or existing.get("created_by") != user_id:
            return {"error": "Không tìm thấy đề"}, 404

        patch = {}
        if "title" in body:
            patch["title"] = (body.get("title") or "").strip()[:MAX_TITLE] or existing["title"]
        if "description" in body:
            patch["description"] = (body.get("description") or "").strip()[:1000]
        if "status" in body:
            st = (body.get("status") or "").strip()
            if st in ("draft", "published", "closed"):
                patch["status"] = st
        if "time_limit_minutes" in body:
            try:
                tl = int(body.get("time_limit_minutes") or 0)
            except (TypeError, ValueError):
                tl = 0
            patch["time_limit_minutes"] = max(0, min(300, tl))
        if "questions" in body:
            questions = _clean_questions(body.get("questions"))
            if len(questions) < 1:
                return {"error": "Cần ít nhất 1 câu hỏi"}, 400
            patch["questions"] = questions
            patch["question_count"] = len(questions)
            patch["mcq_count"] = sum(1 for q in questions if q["type"] == "mcq")
            patch["essay_count"] = sum(1 for q in questions if q["type"] == "essay")

        if not patch:
            return {"item": existing}, 200
        updated = assessment_repo.update(assessment_id, patch)
        return {"item": updated}, 200

    def delete(self, user_id: str, assessment_id: str):
        existing = assessment_repo.find_by_id(assessment_id)
        if not existing or existing.get("created_by") != user_id:
            return {"error": "Không tìm thấy đề"}, 404
        assessment_repo.delete(assessment_id)
        return {"ok": True}, 200

    def get_public(self, share_code: str):
        item = assessment_repo.find_one({"share_code": share_code})
        if not item:
            return {"error": "Không tìm thấy đề"}, 404
        if item.get("status") == "draft":
            return {"error": "Đề chưa được mở"}, 403
        if item.get("status") == "closed":
            return {"error": "Đề đã đóng", "closed": True, "title": item.get("title")}, 403
        return {
            "item": {
                "id": item["id"],
                "title": item.get("title"),
                "description": item.get("description"),
                "share_code": item.get("share_code"),
                "time_limit_minutes": item.get("time_limit_minutes") or 0,
                "question_count": item.get("question_count"),
                "mcq_count": item.get("mcq_count"),
                "essay_count": item.get("essay_count"),
                "questions": _public_questions(item.get("questions")),
            }
        }, 200

    def submit_public(self, share_code: str, body: dict):
        item = assessment_repo.find_one({"share_code": share_code})
        if not item:
            return {"error": "Không tìm thấy đề"}, 404
        if item.get("status") != "published":
            return {"error": "Đề không nhận bài lúc này"}, 403

        student_name = (body.get("student_name") or body.get("name") or "").strip()
        class_name = (body.get("class_name") or body.get("class") or "").strip()
        if len(student_name) < 2:
            return {"error": "Vui lòng nhập họ tên học sinh"}, 400
        if len(class_name) < 1:
            return {"error": "Vui lòng nhập lớp"}, 400

        grading = _grade_answers(item.get("questions"), body.get("answers"))
        essay_scores = {}
        teacher_score = None
        final_score = grading["auto_score"]
        status = "partial" if grading["essay_pending"] else "graded"
        if not grading["essay_pending"]:
            final_score = grading["auto_score"]
            teacher_score = 0

        attempt = attempt_repo.create(
            {
                "assessment_id": item["id"],
                "share_code": share_code,
                "student_name": student_name[:120],
                "class_name": class_name[:80],
                "answers": body.get("answers") or [],
                "grading": grading,
                "auto_score": grading["auto_score"],
                "max_auto_score": grading["max_auto_score"],
                "max_total": grading["max_total"],
                "essay_scores": essay_scores,
                "teacher_score": teacher_score,
                "final_score": round(final_score, 2),
                "status": status,
                "feedback": "",
                "submitted_at": datetime.utcnow(),
            }
        )
        return {
            "attempt": {
                "id": attempt["id"],
                "student_name": attempt["student_name"],
                "class_name": attempt["class_name"],
                "auto_score": attempt["auto_score"],
                "max_auto_score": attempt["max_auto_score"],
                "max_total": attempt["max_total"],
                "final_score": attempt["final_score"],
                "status": attempt["status"],
                "essay_pending": grading["essay_pending"],
                "review": grading.get("results") or [],
            }
        }, 201

    def list_attempts(self, user_id: str, assessment_id: str, page: int = 1):
        item = assessment_repo.find_by_id(assessment_id)
        if not item or item.get("created_by") != user_id:
            return {"error": "Không tìm thấy đề"}, 404
        data = attempt_repo.find_all(
            {"assessment_id": assessment_id},
            page=page,
            limit=100,
            sort=[("submitted_at", -1)],
        )
        data["assessment"] = {
            "id": item["id"],
            "title": item.get("title"),
            "share_code": item.get("share_code"),
            "question_count": item.get("question_count"),
            "mcq_count": item.get("mcq_count"),
            "essay_count": item.get("essay_count"),
        }
        return data, 200

    def grade_attempt(self, user_id: str, attempt_id: str, body: dict):
        attempt = attempt_repo.find_by_id(attempt_id)
        if not attempt:
            return {"error": "Không tìm thấy bài làm"}, 404
        assessment = assessment_repo.find_by_id(attempt.get("assessment_id"))
        if not assessment or assessment.get("created_by") != user_id:
            return {"error": "Không có quyền chấm bài này"}, 403

        essay_scores = dict(attempt.get("essay_scores") or {})
        incoming = body.get("essay_scores") or {}
        if isinstance(incoming, dict):
            for qid, score in incoming.items():
                try:
                    essay_scores[str(qid)] = max(0.0, min(20.0, float(score)))
                except (TypeError, ValueError):
                    continue

        teacher_essay_total = sum(float(v) for v in essay_scores.values())
        auto = float(attempt.get("auto_score") or 0)
        final_score = round(auto + teacher_essay_total, 2)
        feedback = (body.get("feedback") or attempt.get("feedback") or "").strip()[:2000]

        # Mark essay rows earned if possible
        grading = dict(attempt.get("grading") or {})
        rows = list(grading.get("results") or [])
        for row in rows:
            if row.get("type") == "essay" and str(row.get("question_id")) in essay_scores:
                row["earned"] = essay_scores[str(row["question_id"])]
                row["needs_manual"] = False
        pending = any(r.get("type") == "essay" and r.get("earned") is None for r in rows)
        grading["results"] = rows

        updated = attempt_repo.update(
            attempt_id,
            {
                "essay_scores": essay_scores,
                "teacher_score": round(teacher_essay_total, 2),
                "final_score": final_score,
                "feedback": feedback,
                "grading": grading,
                "status": "partial" if pending else "graded",
            },
        )
        return {"attempt": updated}, 200
