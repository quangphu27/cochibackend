"""Smoke-test assessment create / public take / attempts."""
from app import create_app
from app.services.assessment_service import AssessmentService

fail = 0


def check(name, cond, detail=""):
    global fail
    print(("PASS" if cond else "FAIL"), name, detail)
    if not cond:
        fail += 1


def main():
    app = create_app()
    with app.app_context():
        svc = AssessmentService()
        teacher_id = "smoke-teacher-assessment"
        created, st = svc.create(
            teacher_id,
            {
                "title": "Smoke MCQ + Essay",
                "description": "test",
                "status": "published",
                "questions": [
                    {
                        "type": "mcq",
                        "prompt": "2+2=?",
                        "options": ["3", "4", "5", "22"],
                        "correct_index": 1,
                        "points": 1,
                    },
                    {
                        "type": "essay",
                        "prompt": "Write 2 sentences about school.",
                        "points": 2,
                        "rubric": "grammar + ideas",
                    },
                ],
            },
        )
        item = (created or {}).get("item") or {}
        check("create", st == 201 and bool(item.get("share_code")), f"status={st}")
        code = item.get("share_code")
        pub, pst = svc.get_public(code)
        pub_item = (pub or {}).get("item") or {}
        qs = pub_item.get("questions") or []
        check("public_no_answers", pst == 200 and "correct_index" not in (qs[0] or {}), f"status={pst}")

        sub, sst = svc.submit_public(
            code,
            {
                "student_name": "Nguyen Van A",
                "class_name": "10A1",
                "answers": [
                    {"question_id": qs[0]["id"], "value": 1},
                    {"question_id": qs[1]["id"], "value": "I like my school. It is big."},
                ],
            },
        )
        attempt = (sub or {}).get("attempt") or {}
        check(
            "submit",
            sst == 201 and attempt.get("auto_score") == 1 and attempt.get("status") == "partial",
            f"status={sst} auto={attempt.get('auto_score')} st={attempt.get('status')}",
        )

        listed, lst = svc.list_attempts(teacher_id, item["id"])
        check("attempts_list", lst == 200 and (listed or {}).get("total", 0) >= 1, f"status={lst}")

        bad, bst = svc.submit_public(code, {"student_name": "A", "class_name": "", "answers": []})
        check("require_class", bst == 400, str(bad)[:80])

        if item.get("id"):
            svc.delete(teacher_id, item["id"])

    print(f"TOTAL fails={fail}")
    raise SystemExit(fail)


if __name__ == "__main__":
    main()
