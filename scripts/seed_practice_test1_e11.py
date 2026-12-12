"""Seed PRACTICE TEST 1 (e11) for teacher account.

Run from backend/:
  .\\.venv\\Scripts\\python.exe scripts\\seed_practice_test1_e11.py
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

TITLE = "PRACTICE TEST 1 (e11)"
TEACHER_EMAIL = os.environ.get("SEED_TEACHER_EMAIL", "giaovien@gmail.com")
FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")

PASSAGES = [
    {
        "id": "ad1",
        "kind": "advertisement",
        "title": "Advertisement 1 — Green Youth Campaign 2026",
        "content": (
            "★ JOIN THE GREEN YOUTH CAMPAIGN 2026! ★\n"
            "Are you (1) _____ practical solutions to reduce your carbon footprint and protect our environment? "
            "The Green Youth Club invites students to participate in our workshop:\n"
            "• Eco-friendly Habits: Learn how daily changes offer (2) _____ wonderful opportunity to keep our atmosphere clean.\n"
            "• Clean Energy: Discover how replacing fossil fuels with (3) _____ energy like wind and solar helps restore balance.\n"
            "• Cut Greenhouse Gases: Take action to reduce toxic greenhouse gas (4) _____ caused by fossil fuel consumption.\n"
            "Last summer, our volunteers (5) _____ an inspiring tree-planting campaign that restored local forests.\n"
            "• Time: 8:00 AM – 11:30 AM, December 20th\n"
            "• Registration: Register online before December 10th."
        ),
    },
    {
        "id": "ad2",
        "kind": "advertisement",
        "title": "Advertisement 2 — Vietnam Traditional Games Festival",
        "content": (
            "DISCOVER THE VIETNAM TRADITIONAL GAMES FESTIVAL!\n"
            "Are you ready to explore vibrant cultural heritage? The Youth Cultural House warmly encourages all students to (1) _______ for our upcoming festival:\n"
            "• Exciting Folk Games: Immerse yourself in energetic activities like tug of war, bamboo dancing, and sack racing.\n"
            "• Cultural Values: This festive occasion offers (2) _______ unique opportunity to connect with local traditions and make new friends.\n"
            "• Creative Workshops: Master artisans will guide you to make folk toys, helping you appreciate the true (3) _______ of Vietnamese culture.\n"
            "These time-honored games not only bring joyful laughter but also (4) _______ strong team spirit and community bonds among teenagers. "
            "Last spring, our youth team (5) _______ an unforgettable folk celebration that attracted over five hundred participants.\n"
            "• Time: 8:00 AM – 5:00 PM, March 26th   Venue: Youth Cultural Center   Admission: Free entry!"
        ),
    },
    {
        "id": "r1",
        "kind": "reading",
        "title": "Reading 1 — An Asian School Tour Programme",
        "content": (
            "AN ASIAN SCHOOL TOUR PROGRAMME\n"
            "Our school is launching an Asian School Tour Programme to explore the region. The five-day tour will visit Singapore, Malaysia and Thailand. "
            "Participants will explore cultural sites, markets and schools. They will meet local students, exchange ideas and discover how traditions contribute to each community's (1) ______.\n"
            "The programme is designed for learners interested in cultural diversity and regional cooperation. Participants will complete tasks, interview local guides and keep a learning journal. "
            "These activities will help them gain a deeper (2) ______ of how traditions shape life.\n"
            "The tour includes visits to schools (3) ______ offer exchange activities and group projects. Students will practise communication skills, ask questions and work with classmates. "
            "They will compare educational systems and share experiences.\n"
            "The organisers have selected safe locations and arranged accommodation with staff. Before departure, participants will attend a briefing on travel rules, cultural sensitivity and responsibility. "
            "The programme includes (4) ______ activities introducing students to local communities, while free time will allow interaction with residents. "
            "(5) ______ the schedule is busy, students will have opportunities to reflect on what they learn. "
            "The experience will encourage them to become responsible global citizens who respect cultural differences and contribute to communities."
        ),
    },
    {
        "id": "r2",
        "kind": "reading",
        "title": "Reading 2 — Southeast Asia environment",
        "content": (
            "Southeast Asia is currently facing severe environmental challenges due to rapid economic growth, urbanization, and expanding industrial activities. "
            "For decades, many developing countries in the region have relied heavily on fossil fuels, particularly coal, oil, and natural gas, to meet their growing energy demands. "
            "However, the continuous burning of these non-renewable resources releases enormous quantities of greenhouse gases into the atmosphere, accelerating global warming. "
            "Consequently, the region has witnessed increasingly unpredictable weather patterns, rising sea levels, and devastating natural disasters such as severe droughts, destructive typhoons, and widespread flooding.\n\n"
            "To combat these grave ecological threats, governments and environmental organizations across the ASEAN community are actively investing in sustainable energy alternatives. "
            "Solar power and wind energy have emerged as two of the most viable solutions because they generate clean electricity without producing harmful emissions. "
            "In several member states, large-scale solar farms and wind turbines are being constructed, while rooftop solar panels are increasingly installed on public school buildings and residential rooftops. "
            "These ongoing green initiatives not only help reduce electricity costs for local communities but also significantly lower overall carbon emissions.\n\n"
            "Education and community involvement also play a fundamental role in driving long-term environmental sustainability. "
            "When high schools incorporate climate change awareness and resource conservation into their curricula, students gain a deeper understanding of ecological issues. "
            "As a result, teenagers become more responsible global citizens who actively participate in recycling campaigns, tree-planting drives, and energy-saving habits. "
            "By equipping the younger generation with environmental knowledge and leadership skills, ASEAN member nations can build a greener, cleaner, and more resilient future."
        ),
    },
    {
        "id": "listen",
        "kind": "listening",
        "title": "Listening Gap-Fill (based on Reading 2)",
        "content": (
            "Listen / read and fill in each blank based on the Southeast Asia environment passage.\n"
            "1. Burning non-renewable resources like coal, oil, and natural gas releases large amounts of __________ into the atmosphere.\n"
            "2. Unpredictable weather patterns, rising sea levels, and natural disasters such as severe droughts and __________ typhoons have affected the region.\n"
            "3. Solar power and wind energy produce clean electricity without creating __________.\n"
            "4. Rooftop solar panels are being installed on residential rooftops and __________.\n"
            "5. High schools include resource conservation and __________ in their curricula to help students understand ecological issues better."
        ),
    },
    {
        "id": "listen2",
        "kind": "listening",
        "title": "Listening Gap-Fill — Smart home technology",
        "audio_url": "/amthanh/sample-test-10-1.mp3",
        "content": "Listen to the recording and fill in each blank below.",
    },
]

QUESTIONS = [
    # Advertisement 1
    {
        "id": "a1q1",
        "type": "mcq",
        "passage_id": "ad1",
        "section": "Advertisement 1",
        "prompt": "Question 1. Are you (1) _____ practical solutions…?",
        "options": ["looking into", "looking for", "looking after", "looking up"],
        "correct_index": 1,
        "explanation": "looking for = tìm kiếm (giải pháp).",
    },
    {
        "id": "a1q2",
        "type": "mcq",
        "passage_id": "ad1",
        "section": "Advertisement 1",
        "prompt": "Question 2. … offer (2) _____ wonderful opportunity…",
        "options": ["a", "an", "the", "Ø (no article)"],
        "correct_index": 0,
        "explanation": "wonderful bắt đầu bằng phụ âm /w/ → a wonderful opportunity.",
    },
    {
        "id": "a1q3",
        "type": "mcq",
        "passage_id": "ad1",
        "section": "Advertisement 1",
        "prompt": "Question 3. … with (3) _____ energy like wind and solar…",
        "options": ["renewably", "renewal", "renewable", "renew"],
        "correct_index": 2,
        "explanation": "Trước danh từ energy cần tính từ → renewable energy.",
    },
    {
        "id": "a1q4",
        "type": "mcq",
        "passage_id": "ad1",
        "section": "Advertisement 1",
        "prompt": "Question 4. … greenhouse gas (4) _____ caused by fossil fuel…",
        "options": ["nutrients", "temperatures", "atmospheres", "emissions"],
        "correct_index": 3,
        "explanation": "greenhouse gas emissions = khí thải nhà kính.",
    },
    {
        "id": "a1q5",
        "type": "mcq",
        "passage_id": "ad1",
        "section": "Advertisement 1",
        "prompt": "Question 5. Last summer, our volunteers (5) _____ an inspiring tree-planting campaign…",
        "options": ["organize", "organized", "have organized", "will organize"],
        "correct_index": 1,
        "explanation": "Last summer → quá khứ đơn → organized.",
    },
    # Advertisement 2
    {
        "id": "a2q1",
        "type": "mcq",
        "passage_id": "ad2",
        "section": "Advertisement 2",
        "prompt": "Question 1. … encourages all students to (1) _______ for our upcoming festival:",
        "options": ["sign up", "give up", "take off", "look after"],
        "correct_index": 0,
        "explanation": "sign up for = đăng ký tham gia.",
    },
    {
        "id": "a2q2",
        "type": "mcq",
        "passage_id": "ad2",
        "section": "Advertisement 2",
        "prompt": "Question 2. … offers (2) _______ unique opportunity…",
        "options": ["an", "the", "a", "Ø (no article)"],
        "correct_index": 2,
        "explanation": "unique phát âm /juː/ → a unique opportunity.",
    },
    {
        "id": "a2q3",
        "type": "mcq",
        "passage_id": "ad2",
        "section": "Advertisement 2",
        "prompt": "Question 3. … the true (3) _______ of Vietnamese culture.",
        "options": ["beauty", "beautiful", "beautifully", "beautify"],
        "correct_index": 0,
        "explanation": "the true + danh từ → beauty.",
    },
    {
        "id": "a2q4",
        "type": "mcq",
        "passage_id": "ad2",
        "section": "Advertisement 2",
        "prompt": "Question 4. … but also (4) _______ strong team spirit…",
        "options": ["damage", "foster", "ignore", "waste"],
        "correct_index": 1,
        "explanation": "foster = nuôi dưỡng / thúc đẩy tinh thần đồng đội.",
    },
    {
        "id": "a2q5",
        "type": "mcq",
        "passage_id": "ad2",
        "section": "Advertisement 2",
        "prompt": "Question 5. Last spring, our youth team (5) _______ an unforgettable folk celebration…",
        "options": ["hosts", "is hosting", "hosted", "will host"],
        "correct_index": 2,
        "explanation": "Last spring → quá khứ đơn → hosted.",
    },
    # Reading 1
    {
        "id": "r1q1",
        "type": "mcq",
        "passage_id": "r1",
        "section": "Reading 1",
        "prompt": "Question 1. … each community's (1) ______.",
        "options": ["identity", "independence", "equality", "responsibility"],
        "correct_index": 0,
        "explanation": "cultural identity = bản sắc văn hóa của cộng đồng.",
    },
    {
        "id": "r1q2",
        "type": "mcq",
        "passage_id": "r1",
        "section": "Reading 1",
        "prompt": "Question 2. … gain a deeper (2) ______ of how traditions shape life.",
        "options": ["recognition", "consideration", "explanation", "understanding"],
        "correct_index": 3,
        "explanation": "a deeper understanding of = hiểu sâu hơn về…",
    },
    {
        "id": "r1q3",
        "type": "mcq",
        "passage_id": "r1",
        "section": "Reading 1",
        "prompt": "Question 3. … schools (3) ______ offer exchange activities…",
        "options": ["which", "where", "whose", "who"],
        "correct_index": 0,
        "explanation": "schools (vật) + which + động từ offer.",
    },
    {
        "id": "r1q4",
        "type": "mcq",
        "passage_id": "r1",
        "section": "Reading 1",
        "prompt": "Question 4. The programme includes (4) ______ activities…",
        "options": ["another", "others", "many", "little"],
        "correct_index": 2,
        "explanation": "many + danh từ số nhiều đếm được → many activities.",
    },
    {
        "id": "r1q5",
        "type": "mcq",
        "passage_id": "r1",
        "section": "Reading 1",
        "prompt": "Question 5. (5) ______ the schedule is busy, students will have opportunities…",
        "options": ["Because", "Although", "Therefore", "Unless"],
        "correct_index": 1,
        "explanation": "Although = mặc dù (nhượng bộ).",
    },
    # Reading 2
    {
        "id": "r2q1",
        "type": "mcq",
        "passage_id": "r2",
        "section": "Reading 2",
        "prompt": "Question 1. What is the main idea of the passage?",
        "options": [
            "The history of fossil fuel production in Southeast Asia.",
            "Environmental challenges and renewable energy solutions in Southeast Asia.",
            "The financial costs of installing solar panels in ASEAN schools.",
            "How extreme weather events affect high school students.",
        ],
        "correct_index": 1,
        "explanation": "Bài nói về thách thức môi trường và giải pháp năng lượng tái tạo ở Đông Nam Á.",
    },
    {
        "id": "r2q2",
        "type": "mcq",
        "passage_id": "r2",
        "section": "Reading 2",
        "prompt": "Question 2. According to paragraph 1, burning fossil fuels leads to ______.",
        "options": [
            "a reduction in tropical storms and floods",
            "an increase in clean energy production",
            "the release of greenhouse gases accelerating global warming",
            "the complete elimination of natural gas reserves",
        ],
        "correct_index": 2,
        "explanation": "Đốt nhiên liệu hóa thạch thải khí nhà kính → làm tăng nóng toàn cầu.",
    },
    {
        "id": "r2q3",
        "type": "mcq",
        "passage_id": "r2",
        "section": "Reading 2",
        "prompt": 'Question 3. The word "viable" in paragraph 2 is closest in meaning to ______.',
        "options": ["practical", "expensive", "dangerous", "traditional"],
        "correct_index": 0,
        "explanation": "viable ≈ practical / khả thi.",
    },
    {
        "id": "r2q4",
        "type": "mcq",
        "passage_id": "r2",
        "section": "Reading 2",
        "prompt": 'Question 4. The word "they" in paragraph 2 refers to ______.',
        "options": [
            "ecological threats",
            "environmental organizations",
            "member states",
            "Solar power and wind energy",
        ],
        "correct_index": 3,
        "explanation": "they = Solar power and wind energy.",
    },
    {
        "id": "r2q5",
        "type": "mcq",
        "passage_id": "r2",
        "section": "Reading 2",
        "prompt": "Question 5. Which of the following is NOT TRUE according to the passage?",
        "options": [
            "Solar and wind energy are examples of clean energy sources.",
            "Burning coal and oil helps reduce greenhouse gas emissions.",
            "Installing solar panels can help lower electricity bills for local communities.",
            "Education helps students become more environmentally-conscious citizens.",
        ],
        "correct_index": 1,
        "explanation": "NOT TRUE: đốt than/dầu làm tăng (không giảm) khí thải nhà kính.",
    },
    # Listening gap-fill
    {
        "id": "lgq1",
        "type": "gap_fill",
        "passage_id": "listen",
        "section": "Listening Gap-Fill",
        "prompt": "1. Burning non-renewable resources… releases large amounts of __________ into the atmosphere.",
        "correct_answers": ["greenhouse gases", "greenhouse gas"],
        "explanation": "Theo bài: greenhouse gases.",
    },
    {
        "id": "lgq2",
        "type": "gap_fill",
        "passage_id": "listen",
        "section": "Listening Gap-Fill",
        "prompt": "2. … severe droughts and __________ typhoons…",
        "correct_answers": ["destructive"],
        "explanation": "Theo bài: destructive typhoons.",
    },
    {
        "id": "lgq3",
        "type": "gap_fill",
        "passage_id": "listen",
        "section": "Listening Gap-Fill",
        "prompt": "3. Solar power and wind energy produce clean electricity without creating __________.",
        "correct_answers": ["harmful emissions", "emissions", "harmful emission"],
        "explanation": "Theo bài: without producing harmful emissions.",
    },
    {
        "id": "lgq4",
        "type": "gap_fill",
        "passage_id": "listen",
        "section": "Listening Gap-Fill",
        "prompt": "4. Rooftop solar panels are being installed on residential rooftops and __________.",
        "correct_answers": [
            "public school buildings",
            "public schools",
            "school buildings",
        ],
        "explanation": "Theo bài: public school buildings and residential rooftops.",
    },
    {
        "id": "lgq5",
        "type": "gap_fill",
        "passage_id": "listen",
        "section": "Listening Gap-Fill",
        "prompt": "5. High schools include resource conservation and __________ in their curricula…",
        "correct_answers": ["climate change awareness", "climate-change awareness"],
        "explanation": "Theo bài: climate change awareness and resource conservation.",
    },
    # Letter ordering (câu 26–30)
    {
        "id": "let1",
        "type": "ordering",
        "section": "Letter arrangement",
        "prompt": "Question 1 — Dear Jane,\nWarm regards, Nam\nSắp xếp các câu theo thứ tự đúng:",
        "options": [
            "a. Therefore, switching to clean renewable energy and stopping open waste burning are essential actions to reduce dangerous emissions effectively.",
            "b. I am writing to tell you about our school campaign to raise awareness of global warming and serious climate change.",
            "c. If we encourage all students to participate in green activities this week, we will certainly make a significant contribution to protecting our planet.",
            "d. To begin with, burning fossil fuels and cutting down forests release huge amounts of greenhouse gases that trap heat in the atmosphere.",
        ],
        "correct_order": [1, 3, 0, 2],  # b - d - a - c
        "explanation": "Thứ tự: mở đầu (b) → nguyên nhân (d) → giải pháp (a) → kêu gọi (c).",
    },
    {
        "id": "let3",
        "type": "ordering",
        "section": "Letter arrangement",
        "prompt": "Question 3 — Dear Madam,\nYours faithfully,\nSắp xếp các câu theo thứ tự đúng:",
        "options": [
            "a. Furthermore, I have participated in several local environmental projects, so I am familiar with waste sorting and recycling.",
            'b. I am writing to express my interest in joining the "Green City Clean-up" event as a volunteer this weekend.',
            "c. I look forward to hearing from you soon and hope to have the chance to contribute to our community.",
            "d. I am very passionate about protecting the environment and want to help make our city a better place to live.",
            "e. I believe that my teamwork skills and hardworking nature make me a suitable candidate for this role.",
        ],
        "correct_order": [1, 3, 0, 4, 2],  # b-d-a-e-c
        "explanation": "Thư xin tình nguyện: mục đích (b) → đam mê (d) → kinh nghiệm (a) → phù hợp (e) → kết (c).",
    },
    {
        "id": "let5",
        "type": "ordering",
        "section": "Letter arrangement",
        "prompt": "Question 5 — Dear Minh,\nBest wishes, An\nSắp xếp các câu theo thứ tự đúng:",
        "options": [
            "a. As ASEAN members are facing increasingly severe environmental challenges, this conference focuses on finding practical solutions to combat global warming.",
            "b. I am writing this letter to invite you to attend an eye-opening youth forum on regional climate action in Hanoi next Sunday.",
            "c. Besides listening to inspiring speeches, we will participate in interactive workshops to discuss reducing greenhouse gas emissions and deforestation across Southeast Asia.",
            "d. Because you are very interested in ASEAN community projects, your valuable contribution will certainly help make our discussion much more successful.",
        ],
        "correct_order": [1, 0, 2, 3],  # b - a - c - d
        "explanation": "Thư mời: lời mời (b) → chủ đề (a) → hoạt động (c) → lý do mời bạn (d).",
    },
    {
        "id": "let7",
        "type": "ordering",
        "section": "Letter arrangement",
        "prompt": "Question 7 — Dear Phong,\nBest regards, Mai\nSắp xếp các câu theo thứ tự đúng:",
        "options": [
            "a. First, hosting this special festival will give us a fantastic opportunity to introduce Vietnamese traditional games and break the ice with our international guests.",
            "b. Please let me know if you are interested in volunteering so that we can sign up together before the deadline.",
            "c. I am writing to share some exciting news about the cultural exchange event our school is organising for ASEAN students next month.",
            "d. Moreover, taking part in group discussions about current regional issues will definitely improve our teamwork and leadership skills.",
        ],
        "correct_order": [2, 0, 3, 1],  # c - a - d - b
        "explanation": "Thư chia sẻ: mở đầu (c) → lợi ích 1 (a) → lợi ích 2 (d) → lời mời (b).",
    },
    {
        "id": "let8",
        "type": "ordering",
        "section": "Letter arrangement",
        "prompt": "Question 8 — Dear Minh,\nWrite back soon, Lan\nSắp xếp các câu theo thứ tự đúng:",
        "options": [
            "a. Moreover, interacting with youth delegates from other Southeast Asian countries broadened my perspectives on regional cultural diversity.",
            "b. Thank you so much for encouraging me to apply for the ASEAN–Vietnam Youth Camp in Da Nang last week.",
            "c. Why don’t we organize a small presentation at our school next month to share what we learned with our classmates? What do you think?",
            "d. I was also deeply impressed by your speech on how Vietnam has actively contributed to building a greener ASEAN community.",
            "e. It was genuinely an eye-opening experience to take part in the workshop sessions, even though the schedule was quite packed.",
        ],
        "correct_order": [1, 4, 0, 3, 2],  # b – e – a – d – c
        "explanation": "Thư cảm ơn: cảm ơn (b) → trải nghiệm (e) → thêm ý (a) → khen bài nói (d) → đề xuất (c).",
    },
    # Listening gap-fill 2 (audio) — câu 31–35
    {
        "id": "lg2q1",
        "type": "gap_fill",
        "passage_id": "listen2",
        "section": "Listening Gap-Fill 2",
        "prompt": "31. Smart home devices can be controlled through __________.",
        "correct_answers": [
            "smartphones",
            "a smartphone",
            "smartphone",
            "apps",
            "an app",
            "mobile apps",
            "their smartphones",
        ],
        "explanation": "Smart home devices are typically controlled through smartphones / apps.",
    },
    {
        "id": "lg2q2",
        "type": "gap_fill",
        "passage_id": "listen2",
        "section": "Listening Gap-Fill 2",
        "prompt": "32. Robotic vacuum cleaners sweep and mop floors automatically while __________ are at work.",
        "correct_answers": ["owners", "people", "residents", "homeowners", "their owners"],
        "explanation": "Robots clean while owners / people are at work.",
    },
    {
        "id": "lg2q3",
        "type": "gap_fill",
        "passage_id": "listen2",
        "section": "Listening Gap-Fill 2",
        "prompt": "33. Smart appliances often use less water and electricity, which helps __________ and protect the environment.",
        "correct_answers": [
            "save energy",
            "save money",
            "conserve energy",
            "cut costs",
            "reduce costs",
        ],
        "explanation": "Using less water/electricity helps save energy (and protect the environment).",
    },
    {
        "id": "lg2q4",
        "type": "gap_fill",
        "passage_id": "listen2",
        "section": "Listening Gap-Fill 2",
        "prompt": "34. Family communication at home may become weaker if people spend too much time looking at __________.",
        "correct_answers": ["screens", "their screens", "phones", "smartphones", "their phones"],
        "explanation": "Too much screen time weakens family communication.",
    },
    {
        "id": "lg2q5",
        "type": "gap_fill",
        "passage_id": "listen2",
        "section": "Listening Gap-Fill 2",
        "prompt": "35. Technology experts suggest turning off screens during dinner or sharing simple tasks such as __________ and cooking together.",
        "correct_answers": [
            "cleaning",
            "washing",
            "washing dishes",
            "doing housework",
            "housework",
            "gardening",
        ],
        "explanation": "Share simple tasks such as cleaning and cooking together.",
    },
]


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
            print("Đề đã tồn tại — cập nhật nội dung mới.")
            service = AssessmentService()
            result, status = service.update(
                teacher_id,
                str(existing["_id"]),
                {
                    "title": TITLE,
                    "description": (
                        "PRACTICE TEST 1 (e11)\n"
                        "Thang điểm 10: điểm = (số câu đúng ÷ tổng số câu) × 10.\n"
                        "Gồm Advertisement, Reading, Listening gap-fill (có audio) và sắp xếp thư."
                    ),
                    "time_limit_minutes": 45,
                    "status": "published",
                    "score_scale": 10,
                    "passages": PASSAGES,
                    "questions": QUESTIONS,
                },
            )
            if status >= 400:
                print("Lỗi cập nhật:", result)
                sys.exit(1)
            item = result.get("item") or {}
            code = item.get("share_code") or code
            print("Đã cập nhật đề.")
            print(f"id: {item.get('id') or existing.get('_id')}")
            print(f"share_code: {code}")
            print(f"questions: {item.get('question_count') or len(QUESTIONS)}")
            print(f"link: {FRONTEND_ORIGIN.rstrip('/')}/lam-bai/{code}")
            return

        service = AssessmentService()
        result, status = service.create(
            teacher_id,
            {
                "title": TITLE,
                "description": (
                    "PRACTICE TEST 1 (e11)\n"
                    "Thang điểm 10: điểm = (số câu đúng ÷ tổng số câu) × 10.\n"
                    "Gồm Advertisement, Reading, Listening gap-fill (có audio) và sắp xếp thư."
                ),
                "time_limit_minutes": 45,
                "status": "published",
                "score_scale": 10,
                "passages": PASSAGES,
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
        print(f"questions: {item.get('question_count')}")
        print(f"link: {FRONTEND_ORIGIN.rstrip('/')}/lam-bai/{code}")
        print(f"created_at: {datetime.utcnow().isoformat()}Z")


if __name__ == "__main__":
    main()
