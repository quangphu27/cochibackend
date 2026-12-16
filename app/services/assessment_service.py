"""Teacher-authored assessments with multi-format questions + share-link take."""
import json
import re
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
MAX_DESCRIPTION = 20000
MAX_PROMPT = 5000
MAX_PASSAGES = 30
AUTO_TYPES = {"mcq", "true_false", "gap_fill", "ordering"}
MANUAL_TYPES = {"essay", "speaking"}
ALL_TYPES = AUTO_TYPES | MANUAL_TYPES
PASSAGE_KINDS = {"reading", "listening", "advertisement", "dialogue", "other"}
_REVIEW_MARKER = re.compile(r"\n?⟦REVIEW:(\d+)\|([\s\S]*?)⟧\s*$")


def _share_code(n=8):
    alphabet = string.ascii_letters + string.digits
    for _ in range(20):
        code = "".join(secrets.choice(alphabet) for _ in range(n))
        if not assessment_repo.find_one({"share_code": code}):
            return code
    return secrets.token_urlsafe(8)[:10]


def _parse_score_scale(raw):
    if raw is None or raw == "":
        return None
    try:
        scale = float(raw)
    except (TypeError, ValueError):
        return None
    if scale <= 0:
        return None
    return max(1.0, min(100.0, round(scale, 2)))


def _norm_text(s):
    return re.sub(r"\s+", " ", str(s or "").strip().lower())


def _clean_passages(raw):
    out = []
    for i, p in enumerate(raw or []):
        if not isinstance(p, dict):
            continue
        content = (p.get("content") or "").strip()
        if not content:
            continue
        kind = (p.get("kind") or p.get("type") or "reading").strip().lower()
        if kind not in PASSAGE_KINDS:
            kind = "other"
        item = {
            "id": (p.get("id") or f"p{i + 1}").strip()[:40],
            "kind": kind,
            "title": (p.get("title") or "").strip()[:200],
            "content": content[:MAX_DESCRIPTION],
        }
        audio = (p.get("audio_url") or p.get("audioUrl") or "").strip()
        if audio:
            item["audio_url"] = audio[:500]
        out.append(item)
        if len(out) >= MAX_PASSAGES:
            break
    return out


_SECTION_SPLIT = re.compile(r"={3,}\s*(.+?)\s*={3,}")


def _slug_passage_id(title, index):
    slug = re.sub(r"[^a-z0-9]+", "_", (title or "").lower()).strip("_")[:28]
    return f"auto_{slug or f'p{index + 1}'}"


def _infer_passage_kind(title, content=""):
    t = f"{title} {content[:80]}".lower()
    if "listen" in t:
        return "listening"
    if "advert" in t or "quảng cáo" in t:
        return "advertisement"
    if "dialogue" in t or "conversation" in t:
        return "dialogue"
    if "reading" in t or "đọc" in t:
        return "reading"
    return "other"


def _extract_passages_from_description(description):
    """Tách mô tả dạng ========== Title ========== thành passages + intro ngắn."""
    raw = (description or "").strip()
    if not raw or not _SECTION_SPLIT.search(raw):
        return raw, []

    markers = []
    for m in _SECTION_SPLIT.finditer(raw):
        markers.append({"title": (m.group(1) or "").strip(), "start": m.start(), "end": m.end()})
    if not markers:
        return raw, []

    intro = raw[: markers[0]["start"]].strip()
    passages = []
    for i, marker in enumerate(markers):
        content_end = markers[i + 1]["start"] if i + 1 < len(markers) else len(raw)
        content = raw[marker["end"] : content_end].strip()
        if not content:
            continue
        title = marker["title"]
        passages.append(
            {
                "id": _slug_passage_id(title, i),
                "kind": _infer_passage_kind(title, content),
                "title": title[:200],
                "content": content[:MAX_DESCRIPTION],
            }
        )
        if len(passages) >= MAX_PASSAGES:
            break
    return intro, passages


def _norm_key(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _link_questions_to_passages(questions, passages):
    if not passages:
        return questions
    by_key = {}
    for p in passages:
        by_key[_norm_key(p.get("title") or "")] = p["id"]
        by_key[_norm_key(p.get("id") or "")] = p["id"]

    out = []
    for q in questions:
        item = dict(q)
        pid = (item.get("passage_id") or "").strip()
        if pid and any(p["id"] == pid for p in passages):
            out.append(item)
            continue

        section_key = _norm_key(item.get("section") or "")
        if section_key and section_key in by_key:
            item["passage_id"] = by_key[section_key]
            out.append(item)
            continue

        prompt = item.get("prompt") or ""
        prompt_head = _norm_key(re.split(r"[–\-:.\n]", prompt, maxsplit=1)[0])
        linked = None
        for key, pid in by_key.items():
            if not key:
                continue
            if prompt_head == key or prompt_head.startswith(key) or key.startswith(prompt_head):
                linked = pid
                break
            if key in prompt_head or (section_key and key in section_key):
                linked = pid
                break
        if not linked:
            prompt_key = _norm_key(prompt)
            for p in passages:
                t = _norm_key(p.get("title") or "")
                if t and (t in section_key or t in prompt_key):
                    linked = p["id"]
                    break
        if linked:
            item["passage_id"] = linked
            if not item.get("section"):
                match = next((p for p in passages if p["id"] == linked), None)
                if match and match.get("title"):
                    item["section"] = match["title"][:80]
        out.append(item)
    return out


def _ensure_passages_material(description, passages, questions):
    """
    Đảm bảo đề có passages gắn câu hỏi.
    - Nếu đã có passages: giữ nguyên, chỉ link câu còn thiếu passage_id
    - Nếu chưa: tách từ description ========== ... ==========
    """
    cleaned_passages = _clean_passages(passages)
    intro = (description or "").strip()
    if not cleaned_passages:
        intro, extracted = _extract_passages_from_description(description)
        cleaned_passages = _clean_passages(extracted)
        if cleaned_passages and not intro:
            intro = (
                f"Đề gồm {len(questions or [])} câu. "
                "Đoạn văn và câu hỏi hiện khi bắt đầu làm bài."
            )
    linked = _link_questions_to_passages(questions or [], cleaned_passages)
    return intro[:MAX_DESCRIPTION], cleaned_passages, linked


def _clean_questions(raw):
    out = []
    for i, q in enumerate(raw or []):
        if not isinstance(q, dict):
            continue
        qtype = (q.get("type") or "mcq").strip().lower()
        if qtype not in ALL_TYPES:
            continue
        prompt = (q.get("prompt") or q.get("question") or "").strip()
        explanation = (q.get("explanation") or q.get("explain") or "").strip()
        marker = _REVIEW_MARKER.search(prompt)
        if marker:
            prompt = _REVIEW_MARKER.sub("", prompt).strip()
            if not explanation:
                explanation = (marker.group(2) or "").strip()
        if not prompt:
            continue
        try:
            points = float(q.get("points", 1))
        except (TypeError, ValueError):
            points = 1.0
        points = max(0.01, min(20.0, round(float(points), 4)))
        item = {
            "id": (q.get("id") or f"q{i + 1}").strip()[:40],
            "type": qtype,
            "prompt": prompt[:MAX_PROMPT],
            "points": points,
            "explanation": explanation[:1000],
        }
        section = (q.get("section") or "").strip()
        if section:
            item["section"] = section[:80]
        passage_id = (q.get("passage_id") or q.get("passageId") or "").strip()
        if passage_id:
            item["passage_id"] = passage_id[:40]

        if qtype in ("mcq", "true_false"):
            options = [str(o).strip()[:300] for o in (q.get("options") or []) if str(o).strip()]
            if qtype == "true_false" and len(options) < 2:
                options = ["True", "False"]
            if len(options) < 2:
                continue
            try:
                correct = int(q.get("correct_index", q.get("correctIndex", 0)))
            except (TypeError, ValueError):
                correct = 0
            if marker:
                try:
                    correct = int(marker.group(1))
                except (TypeError, ValueError):
                    pass
            item["options"] = options[:8]
            item["correct_index"] = max(0, min(len(options) - 1, correct))

        elif qtype == "gap_fill":
            answers = q.get("correct_answers") or q.get("answers") or []
            if isinstance(answers, str):
                answers = [answers]
            cleaned = [_norm_text(a)[:120] for a in answers if _norm_text(a)]
            if not cleaned:
                single = _norm_text(q.get("correct_text") or q.get("answer") or "")
                if single:
                    cleaned = [single]
            if not cleaned:
                continue
            item["correct_answers"] = cleaned[:10]

        elif qtype == "ordering":
            options = [str(o).strip()[:500] for o in (q.get("options") or []) if str(o).strip()]
            if len(options) < 2:
                continue
            order = q.get("correct_order") or q.get("correctOrder") or list(range(len(options)))
            try:
                order = [int(x) for x in order]
            except (TypeError, ValueError):
                order = list(range(len(options)))
            order = [x for x in order if 0 <= x < len(options)]
            if len(order) != len(options):
                order = list(range(len(options)))
            item["options"] = options[:12]
            item["correct_order"] = order

        else:  # essay / speaking
            item["rubric"] = (q.get("rubric") or "").strip()[:500]

        out.append(item)
        if len(out) >= MAX_QUESTIONS:
            break
    return out


def _apply_score_scale(questions, score_scale):
    if not score_scale or not questions:
        return questions
    n = len(questions)
    each = round(float(score_scale) / n, 4)
    for q in questions:
        q["points"] = max(0.01, each)
    total = round(sum(q["points"] for q in questions), 4)
    drift = round(float(score_scale) - total, 4)
    if questions and abs(drift) >= 0.0001:
        questions[-1]["points"] = round(questions[-1]["points"] + drift, 4)
    return questions


def _is_auto(qtype):
    return qtype in AUTO_TYPES


def _scale_grading(grading, score_scale, questions):
    if not score_scale:
        return grading
    auto_qs = [q for q in (questions or []) if _is_auto(q.get("type"))]
    if not auto_qs:
        return grading
    rows = grading.get("results") or []
    correct = sum(1 for r in rows if _is_auto(r.get("type")) and r.get("correct"))
    scaled = round((correct / len(auto_qs)) * float(score_scale), 2)
    grading["auto_score"] = scaled
    grading["max_auto_score"] = float(score_scale)
    manual_pts = sum(float(q.get("points") or 0) for q in (questions or []) if not _is_auto(q.get("type")))
    if not grading.get("essay_pending"):
        grading["max_total"] = float(score_scale)
    else:
        grading["max_total"] = round(float(score_scale) + manual_pts, 2)
    per = round(float(score_scale) / len(auto_qs), 4)
    for r in rows:
        if _is_auto(r.get("type")):
            r["points"] = per
            r["earned"] = per if r.get("correct") else 0.0
    return grading


def _public_questions(questions):
    pub = []
    for q in questions or []:
        item = {
            "id": q.get("id"),
            "type": q.get("type"),
            "prompt": q.get("prompt"),
            "points": q.get("points", 1),
        }
        if q.get("section"):
            item["section"] = q.get("section")
        if q.get("passage_id"):
            item["passage_id"] = q.get("passage_id")
        qtype = q.get("type")
        if qtype in ("mcq", "true_false", "ordering"):
            item["options"] = q.get("options") or []
        if qtype in MANUAL_TYPES:
            item["rubric"] = q.get("rubric") or ""
        # gap_fill: no correct answers exposed
        pub.append(item)
    return pub


def _parse_order_value(value):
    if isinstance(value, list):
        try:
            return [int(x) for x in value]
        except (TypeError, ValueError):
            return []
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [int(x) for x in parsed]
        except (TypeError, ValueError, json.JSONDecodeError):
            pass
        try:
            return [int(x.strip()) for x in text.split(",") if x.strip() != ""]
        except (TypeError, ValueError):
            return []
    return []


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
        qtype = q.get("type")

        if qtype in ("mcq", "true_false"):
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
                    "type": qtype,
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

        elif qtype == "gap_fill":
            max_auto += points
            text = str(ans.get("value") or "").strip()[:300]
            accepted = q.get("correct_answers") or []
            ok = _norm_text(text) in accepted if text else False
            earned = points if ok else 0.0
            auto_score += earned
            rows.append(
                {
                    "question_id": qid,
                    "type": qtype,
                    "prompt": q.get("prompt") or "",
                    "text": text,
                    "correct": ok,
                    "correct_answers": accepted,
                    "explanation": q.get("explanation") or "",
                    "points": points,
                    "earned": earned,
                }
            )

        elif qtype == "ordering":
            max_auto += points
            chosen_order = _parse_order_value(ans.get("value"))
            correct_order = list(q.get("correct_order") or [])
            ok = chosen_order == correct_order and len(chosen_order) == len(correct_order)
            earned = points if ok else 0.0
            auto_score += earned
            options = q.get("options") or []
            rows.append(
                {
                    "question_id": qid,
                    "type": qtype,
                    "prompt": q.get("prompt") or "",
                    "options": options,
                    "correct": ok,
                    "chosen_order": chosen_order,
                    "correct_order": correct_order,
                    "explanation": q.get("explanation") or "",
                    "points": points,
                    "earned": earned,
                }
            )

        else:  # essay / speaking
            essay_pending = True
            text = str(ans.get("value") or "").strip()[:5000]
            rows.append(
                {
                    "question_id": qid,
                    "type": qtype,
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
            return {"error": "Cần ít nhất 1 câu hỏi"}, 400
        status = (body.get("status") or "published").strip()
        if status not in ("draft", "published", "closed"):
            status = "published"
        try:
            time_limit = int(body.get("time_limit_minutes") or 0)
        except (TypeError, ValueError):
            time_limit = 0
        time_limit = max(0, min(300, time_limit))
        score_scale = _parse_score_scale(body.get("score_scale"))
        if score_scale:
            questions = _apply_score_scale(questions, score_scale)

        description, passages, questions = _ensure_passages_material(
            body.get("description") or "",
            body.get("passages"),
            questions,
        )

        doc = {
            "title": title[:MAX_TITLE],
            "description": description,
            "share_code": _share_code(),
            "created_by": user_id,
            "status": status,
            "passages": passages,
            "questions": questions,
            "time_limit_minutes": time_limit,
            "question_count": len(questions),
            "mcq_count": sum(1 for q in questions if q["type"] in ("mcq", "true_false")),
            "essay_count": sum(1 for q in questions if q["type"] in MANUAL_TYPES),
        }
        if score_scale:
            doc["score_scale"] = score_scale
        created = assessment_repo.create(doc)
        return {"item": created}, 201

    def update(self, user_id: str, assessment_id: str, body: dict):
        existing = assessment_repo.find_by_id(assessment_id)
        if not existing or existing.get("created_by") != user_id:
            return {"error": "Không tìm thấy đề"}, 404

        patch = {}
        if "title" in body:
            patch["title"] = (body.get("title") or "").strip()[:MAX_TITLE] or existing["title"]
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
        score_scale = existing.get("score_scale")
        if "score_scale" in body:
            score_scale = _parse_score_scale(body.get("score_scale"))
            patch["score_scale"] = score_scale

        touching_content = any(k in body for k in ("description", "passages", "questions"))
        if touching_content:
            questions = (
                _clean_questions(body.get("questions"))
                if "questions" in body
                else list(existing.get("questions") or [])
            )
            if len(questions) < 1:
                return {"error": "Cần ít nhất 1 câu hỏi"}, 400
            if score_scale:
                questions = _apply_score_scale(questions, score_scale)
            description = (
                body.get("description")
                if "description" in body
                else existing.get("description") or ""
            )
            passages_raw = body.get("passages") if "passages" in body else existing.get("passages")
            description, passages, questions = _ensure_passages_material(
                description, passages_raw, questions
            )
            patch["description"] = description
            patch["passages"] = passages
            patch["questions"] = questions
            patch["question_count"] = len(questions)
            patch["mcq_count"] = sum(1 for q in questions if q["type"] in ("mcq", "true_false"))
            patch["essay_count"] = sum(1 for q in questions if q["type"] in MANUAL_TYPES)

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

        # Áp dụng cho đề cũ: tách đoạn từ description nếu thiếu passages
        description, passages, questions = _ensure_passages_material(
            item.get("description") or "",
            item.get("passages") or [],
            item.get("questions") or [],
        )
        return {
            "item": {
                "id": item["id"],
                "title": item.get("title"),
                "description": description,
                "share_code": item.get("share_code"),
                "time_limit_minutes": item.get("time_limit_minutes") or 0,
                "score_scale": item.get("score_scale"),
                "question_count": item.get("question_count"),
                "mcq_count": item.get("mcq_count"),
                "essay_count": item.get("essay_count"),
                "passages": passages,
                "questions": _public_questions(questions),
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

        questions = item.get("questions") or []
        grading = _grade_answers(questions, body.get("answers"))
        score_scale = _parse_score_scale(item.get("score_scale"))
        # Default Practice-test style: if all MCQ and totals look like /10 intent, keep as stored points;
        # when score_scale is set, normalize to that scale.
        if score_scale:
            grading = _scale_grading(grading, score_scale, questions)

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
                "score_scale": score_scale,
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
