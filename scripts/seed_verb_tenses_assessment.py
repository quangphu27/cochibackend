"""Seed đề Kiểm tra thì động từ (40 câu / thang 10) cho tài khoản giáo viên.

Chạy từ thư mục backend:
  python scripts/seed_verb_tenses_assessment.py

In ra share_code và link dạng: https://<frontend>/lam-bai/<share_code>
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv

load_dotenv()

from app import create_app
from app.extensions import get_db
from app.models.collections import COLLECTIONS
from app.services.assessment_service import AssessmentService

QUESTIONS = [
    {"id": "vt01", "type": "mcq", "prompt": "1. My father usually ___ the shopping on Sundays.", "points": 0.25, "options": ["does", "is doing", "do", "did"], "correct_index": 0, "explanation": "usually → Present Simple; he/she/it → does."},
    {"id": "vt02", "type": "mcq", "prompt": "2. Look! The children ___ rubbish in the park.", "points": 0.25, "options": ["collects", "collect", "collected", "are collecting"], "correct_index": 3, "explanation": "Look! → Present Continuous."},
    {"id": "vt03", "type": "mcq", "prompt": "3. My sister ___ breakfast every morning.", "points": 0.25, "options": ["prepares", "prepare", "is prepare", "preparing"], "correct_index": 0, "explanation": "every morning → Present Simple."},
    {"id": "vt04", "type": "mcq", "prompt": "4. Listen! Someone ___ the piano upstairs.", "points": 0.25, "options": ["is playing", "plays", "played", "play"], "correct_index": 0, "explanation": "Listen! → Present Continuous."},
    {"id": "vt05", "type": "mcq", "prompt": "5. We ___ plastic bags when we go shopping. It is our habit.", "points": 0.25, "options": ["reuse", "are reusing", "reuses", "reused"], "correct_index": 0, "explanation": "habit → Present Simple."},
    {"id": "vt06", "type": "mcq", "prompt": "6. At the moment, our class ___ a music project.", "points": 0.25, "options": ["prepares", "is preparing", "prepare", "prepared"], "correct_index": 1, "explanation": "At the moment → Present Continuous."},
    {"id": "vt07", "type": "mcq", "prompt": "7. Water ___ at 100 degrees Celsius under standard pressure.", "points": 0.25, "options": ["boiled", "boil", "is boiling", "boils"], "correct_index": 3, "explanation": "Sự thật → Present Simple."},
    {"id": "vt08", "type": "mcq", "prompt": "8. Nam ___ his homework right now.", "points": 0.25, "options": ["did", "does every day", "do", "is doing"], "correct_index": 3, "explanation": "right now → Present Continuous."},
    {"id": "vt09", "type": "mcq", "prompt": "9. My mother ___ to work by bus every weekday.", "points": 0.25, "options": ["is go", "going", "go", "goes"], "correct_index": 3, "explanation": "every weekday → Present Simple."},
    {"id": "vt10", "type": "mcq", "prompt": "10. I cannot answer the phone because I ___ the dishes.", "points": 0.25, "options": ["am washing", "wash every day", "washes", "washed"], "correct_index": 0, "explanation": "Đang xảy ra → Present Continuous."},
    {"id": "vt11", "type": "mcq", "prompt": "11. I think robots ___ household chores in the future.", "points": 0.25, "options": ["will do", "did", "are done", "do yesterday"], "correct_index": 0, "explanation": "I think → will."},
    {"id": "vt12", "type": "mcq", "prompt": "12. Look at those dark clouds! It ___ rain.", "points": 0.25, "options": ["is going to", "has", "was", "does"], "correct_index": 0, "explanation": "Bằng chứng → be going to."},
    {"id": "vt13", "type": "mcq", "prompt": "13. A: I cannot carry this box. B: I ___ you.", "points": 0.25, "options": ["am helped", "have helped yesterday", "will help", "helped"], "correct_index": 2, "explanation": "Quyết định ngay → will."},
    {"id": "vt14", "type": "mcq", "prompt": "14. We have decided to volunteer. We ___ join the club next week.", "points": 0.25, "options": ["did", "was going to", "have", "are going to"], "correct_index": 3, "explanation": "Đã quyết định → be going to."},
    {"id": "vt15", "type": "mcq", "prompt": "15. I promise I ___ your secret.", "points": 0.25, "options": ["am kept", "keeping", "will keep", "kept"], "correct_index": 2, "explanation": "I promise → will."},
    {"id": "vt16", "type": "mcq", "prompt": "16. Watch out! That glass ___ fall off the table.", "points": 0.25, "options": ["does", "has to yesterday", "is going to", "was"], "correct_index": 2, "explanation": "Watch out! → be going to."},
    {"id": "vt17", "type": "mcq", "prompt": "17. I believe clean energy ___ more popular in the future.", "points": 0.25, "options": ["will become", "becoming", "became", "has become yesterday"], "correct_index": 0, "explanation": "I believe → will."},
    {"id": "vt18", "type": "mcq", "prompt": "18. They have bought tickets. They ___ attend the concert on Saturday.", "points": 0.25, "options": ["have attending", "was going to", "are going to", "attended yesterday"], "correct_index": 2, "explanation": "Đã mua vé → be going to."},
    {"id": "vt19", "type": "mcq", "prompt": "19. A: The phone is ringing. B: I ___ it.", "points": 0.25, "options": ["am answered", "will answer", "answered", "answering"], "correct_index": 1, "explanation": "Tình nguyện ngay → will."},
    {"id": "vt20", "type": "mcq", "prompt": "20. She has chosen a design. She ___ make a solar-powered model.", "points": 0.25, "options": ["were going to", "has make", "is going to", "made yesterday"], "correct_index": 2, "explanation": "Đã chọn → be going to."},
    {"id": "vt21", "type": "mcq", "prompt": "21. While we ___ the park, it started to rain.", "points": 0.25, "options": ["are cleaning", "have cleaned", "cleaned every day", "were cleaning"], "correct_index": 3, "explanation": "While → Past Continuous."},
    {"id": "vt22", "type": "mcq", "prompt": "22. I ___ a documentary when my friend called.", "points": 0.25, "options": ["was watching", "watch", "am watching", "have watched"], "correct_index": 0, "explanation": "when + cắt ngang → Past Continuous."},
    {"id": "vt23", "type": "mcq", "prompt": "23. Last Sunday, our club ___ warm clothes.", "points": 0.25, "options": ["is donating", "has donated", "donates", "donated"], "correct_index": 3, "explanation": "Last Sunday → Past Simple."},
    {"id": "vt24", "type": "mcq", "prompt": "24. When the lights went out, the band ___ on stage.", "points": 0.25, "options": ["was performing", "is performing", "performs", "has performed"], "correct_index": 0, "explanation": "Đang diễn ra → Past Continuous."},
    {"id": "vt25", "type": "mcq", "prompt": "25. At 8 p.m. yesterday, I ___ my homework.", "points": 0.25, "options": ["was doing", "do", "am doing", "have done"], "correct_index": 0, "explanation": "At … yesterday → Past Continuous."},
    {"id": "vt26", "type": "mcq", "prompt": "26. While Lan was cooking, her brother ___ the table at the same time.", "points": 0.25, "options": ["is setting", "has set", "sets", "was setting"], "correct_index": 3, "explanation": "Song song quá khứ → Past Continuous."},
    {"id": "vt27", "type": "mcq", "prompt": "27. The inventor ___ the first model two years ago.", "points": 0.25, "options": ["develops", "developed", "has developed", "is developing"], "correct_index": 1, "explanation": "ago → Past Simple."},
    {"id": "vt28", "type": "mcq", "prompt": "28. We were walking home when we ___ an injured bird.", "points": 0.25, "options": ["have seen", "saw", "are seeing", "see"], "correct_index": 1, "explanation": "when + hành động ngắn → Past Simple."},
    {"id": "vt29", "type": "mcq", "prompt": "29. What ___ you doing when the teacher arrived?", "points": 0.25, "options": ["have", "did", "were", "are"], "correct_index": 2, "explanation": "What were you doing…?"},
    {"id": "vt30", "type": "mcq", "prompt": "30. They ___ the concert yesterday because of the storm.", "points": 0.25, "options": ["cancelled", "cancel", "are cancelling", "have cancelled"], "correct_index": 0, "explanation": "yesterday → Past Simple."},
    {"id": "vt31", "type": "mcq", "prompt": "31. Our club ___ hundreds of books so far.", "points": 0.25, "options": ["has collected", "collects yesterday", "have collected", "is collect"], "correct_index": 0, "explanation": "so far → Present Perfect; club → has."},
    {"id": "vt32", "type": "mcq", "prompt": "32. I have lived here ___ 2022.", "points": 0.25, "options": ["for", "during", "ago", "since"], "correct_index": 3, "explanation": "since + mốc thời gian."},
    {"id": "vt33", "type": "mcq", "prompt": "33. They have volunteered ___ three years.", "points": 0.25, "options": ["since", "for", "ago", "at"], "correct_index": 1, "explanation": "for + khoảng thời gian."},
    {"id": "vt34", "type": "mcq", "prompt": "34. ___ you ever used a 3D printer?", "points": 0.25, "options": ["Did", "Have", "Has", "Are"], "correct_index": 1, "explanation": "Have you ever…?"},
    {"id": "vt35", "type": "mcq", "prompt": "35. She has not finished her project ___.", "points": 0.25, "options": ["last week", "ago", "yesterday", "yet"], "correct_index": 3, "explanation": "not … yet."},
    {"id": "vt36", "type": "mcq", "prompt": "36. My brother ___ just repaired the computer.", "points": 0.25, "options": ["does", "have", "is", "has"], "correct_index": 3, "explanation": "has just + V3."},
    {"id": "vt37", "type": "mcq", "prompt": "37. We ___ never seen such a modern device before.", "points": 0.25, "options": ["are", "were", "has", "have"], "correct_index": 3, "explanation": "have never + V3."},
    {"id": "vt38", "type": "mcq", "prompt": "38. The volunteers have already ___ the donations.", "points": 0.25, "options": ["delivered", "deliver", "delivers", "delivering"], "correct_index": 0, "explanation": "have already + V3."},
    {"id": "vt39", "type": "mcq", "prompt": "39. Since September, our class ___ five environmental campaigns.", "points": 0.25, "options": ["organise", "organised yesterday", "has organised", "have organising"], "correct_index": 2, "explanation": "Since… → Present Perfect."},
    {"id": "vt40", "type": "mcq", "prompt": "40. How long ___ your sister studied English?", "points": 0.25, "options": ["have", "is", "does", "has"], "correct_index": 3, "explanation": "How long has…?"},
]

TITLE = "Kiểm tra thì động từ (40 câu — thang 10)"
TEACHER_EMAIL = os.environ.get("SEED_TEACHER_EMAIL", "giaovien@gmail.com")
FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")


def main():
    app = create_app()
    with app.app_context():
        db = get_db()
        teacher = db[COLLECTIONS["users"]].find_one({"email": TEACHER_EMAIL.lower()})
        if not teacher:
            print(f"Không tìm thấy giáo viên: {TEACHER_EMAIL}")
            sys.exit(1)

        teacher_id = str(teacher["_id"])
        existing = db[COLLECTIONS["assessments"]].find_one(
            {"created_by": teacher_id, "title": TITLE, "status": {"$ne": "closed"}}
        )
        if existing:
            code = existing.get("share_code")
            print("Đề đã tồn tại.")
            print(f"share_code: {code}")
            print(f"link: {FRONTEND_ORIGIN.rstrip('/')}/lam-bai/{code}")
            return

        service = AssessmentService()
        result, status = service.create(
            teacher_id,
            {
                "title": TITLE,
                "description": (
                    "Choose the best answer A, B, C or D. "
                    "Present Simple/Continuous, Will / Be going to, Past Simple/Continuous, Present Perfect. "
                    "Mỗi câu 0,25 điểm — tổng 10 điểm."
                ),
                "time_limit_minutes": 40,
                "status": "published",
                "questions": QUESTIONS,
            },
        )
        if status >= 400:
            print("Lỗi tạo đề:", result)
            sys.exit(1)

        item = result.get("item") or {}
        code = item.get("share_code")
        print("Đã tạo đề thành công.")
        print(f"id: {item.get('id')}")
        print(f"share_code: {code}")
        print(f"link: {FRONTEND_ORIGIN.rstrip('/')}/lam-bai/{code}")
        print(f"created_at: {datetime.utcnow().isoformat()}Z")


if __name__ == "__main__":
    main()
