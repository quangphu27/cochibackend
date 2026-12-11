"""MongoDB collection names and indexes."""
COLLECTIONS = {
    "users": "users",
    "roles": "roles",
    "classes": "classes",
    "courses": "courses",
    "lessons": "lessons",
    "assignments": "assignments",
    "submissions": "submissions",
    "questions": "questions",
    "question_sets": "question_sets",
    "exams": "exams",
    "results": "results",
    "resources": "resources",
    "documents": "documents",
    "posts": "posts",
    "comments": "comments",
    "notifications": "notifications",
    "media": "media",
    "albums": "albums",
    "ai_history": "ai_history",
    "teacher_feedback": "teacher_feedback",
    "speaking_records": "speaking_records",
    "writing_evaluations": "writing_evaluations",
    "attendance": "attendance",
    "announcements": "announcements",
    "bookmarks": "bookmarks",
    "likes": "likes",
    "events": "events",
    "entertainment": "entertainment",
    "learning_tools": "learning_tools",
    "lesson_progress": "lesson_progress",
    "thpt_mock_papers": "thpt_mock_papers",
    "thpt_mock_attempts": "thpt_mock_attempts",
    "tts_history": "tts_history",
    "game_sets": "game_sets",
    "assessments": "assessments",
    "assessment_attempts": "assessment_attempts",
}


def create_indexes(db):
    """Create database indexes for performance."""
    db[COLLECTIONS["users"]].create_index("email", unique=True)
    db[COLLECTIONS["users"]].create_index("role")
    db[COLLECTIONS["users"]].create_index("created_at")
    db[COLLECTIONS["classes"]].create_index("class_code", unique=True)
    db[COLLECTIONS["classes"]].create_index("teacher_id")
    db[COLLECTIONS["classes"]].create_index("created_at")
    db[COLLECTIONS["questions"]].create_index([("category", 1), ("difficulty", 1)])
    db[COLLECTIONS["questions"]].create_index("tags")
    db[COLLECTIONS["question_sets"]].create_index("created_by")
    db[COLLECTIONS["posts"]].create_index("created_at")
    db[COLLECTIONS["notifications"]].create_index([("user_id", 1), ("read", 1)])
    db[COLLECTIONS["resources"]].create_index([("grade", 1), ("skill", 1)])
    db[COLLECTIONS["exams"]].create_index("class_id")
    db[COLLECTIONS["exams"]].create_index("created_at")
    db[COLLECTIONS["assignments"]].create_index("class_id")
    db[COLLECTIONS["assignments"]].create_index("created_at")
    db[COLLECTIONS["results"]].create_index([("student_id", 1), ("exam_id", 1)])
    db[COLLECTIONS["results"]].create_index("submitted_at")
    db[COLLECTIONS["lessons"]].create_index("created_by")
    db[COLLECTIONS["lessons"]].create_index([("grade", 1), ("skill", 1)])
    db[COLLECTIONS["lessons"]].create_index("status")
    db[COLLECTIONS["lesson_progress"]].create_index([("lesson_id", 1), ("student_id", 1)], unique=True)
    db[COLLECTIONS["thpt_mock_papers"]].create_index("share_code", unique=True)
    db[COLLECTIONS["thpt_mock_papers"]].create_index("created_by")
    db[COLLECTIONS["thpt_mock_attempts"]].create_index([("paper_id", 1), ("student_id", 1)], unique=True)
    db[COLLECTIONS["thpt_mock_attempts"]].create_index("share_code")
    db[COLLECTIONS["tts_history"]].create_index([("user_id", 1), ("created_at", -1)])
    db[COLLECTIONS["game_sets"]].create_index([("user_id", 1), ("updated_at", -1)])
    db[COLLECTIONS["game_sets"]].create_index([("user_id", 1), ("type", 1), ("updated_at", -1)])
    db[COLLECTIONS["assessments"]].create_index("share_code", unique=True)
    db[COLLECTIONS["assessments"]].create_index([("created_by", 1), ("updated_at", -1)])
    db[COLLECTIONS["assessment_attempts"]].create_index([("assessment_id", 1), ("submitted_at", -1)])
    db[COLLECTIONS["assessment_attempts"]].create_index("share_code")
