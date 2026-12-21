"""Tạo audio Listening cho ĐỀ ÔN THI HK1 – Tiếng Anh 10 (Global Success) bằng gTTS.

Run from backend/:
  .\\.venv\\Scripts\\python.exe scripts\\gen_hk1_lop10_gs_audio.py

Output: frontend/public/amthanh/hk1-lop10-gs/part1.mp3, part2.mp3 (mỗi bài đọc 2 lần).
"""
import io
import os

from gtts import gTTS

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "frontend", "public", "amthanh", "hk1-lop10-gs")

PART1_INTRO = (
    "Part 1. Listen to a talk about sharing household chores in a family "
    "and decide whether the statements are True or False. You will listen twice."
)
PART1 = [
    "Good morning, everyone. Today I'd like to talk about why sharing household chores is important for every family.",
    "First of all, when all family members take part in housework, they understand and support one another better. "
    "Nobody feels tired or left out, and everyone learns to respect each other's efforts.",
    "In many families, teenagers do the lighter tasks, such as washing the dishes, tidying their own rooms and taking out the rubbish after school. "
    "The heavy yard work, like cutting the grass or moving garden tools, is usually done by the whole family on Sunday afternoons, "
    "not by teenagers in the morning before school.",
    "Another good idea is to prepare simple dinners together. While parents and children are chopping vegetables or setting the table, "
    "they have extra time to talk about their day.",
    "To make things clearer, families can use a weekly chore chart. It shows who is responsible for each task and when it should be done, "
    "so family members know exactly what to do and can avoid arguments.",
    "Finally, during exam weeks, parents can reduce the number of chores, but they shouldn't do everything for their children. "
    "Small tasks, such as making the bed or helping to set the table for about fifteen minutes a day, are still useful. "
    "They help teenagers relax and stay responsible at the same time.",
    "Thank you for listening.",
]

PART2_INTRO = (
    "Part 2. Listen to a conversation between Minh and Hoa about a school music festival "
    "and decide whether the statements are True or False. You will listen twice."
)
# (speaker, text) — Minh: UK voice, Hoa: US voice
PART2 = [
    ("minh", "Hi, Hoa. Are you ready for the school music festival?"),
    ("hoa", "Almost, Minh! I'm so excited. It will be held in the main hall next Friday afternoon, starting at two o'clock."),
    ("minh", "Great. What is your class going to perform?"),
    ("hoa", "We're going to sing a traditional folk song and then do a group dance. Our teacher says it will show our national culture."),
    ("minh", "That sounds wonderful. I'm going to sing a solo song, but I'm a little worried. "
             "I'm still practising, and the high notes in the chorus are really difficult for me."),
    ("hoa", "Don't worry. You have a lovely voice. Practise a little every evening and you'll be fine."),
    ("minh", "Thanks. By the way, do you know if the equipment is ready?"),
    ("hoa", "Yes. The tech team checked the sound system in the hall yesterday, and everything works well."),
    ("minh", "That's a relief. Oh, there is a rehearsal tomorrow morning, isn't there?"),
    ("hoa", "Yes, at nine o'clock, but only for the performers. "
            "I think we should invite our parents and alumni to the festival itself, so they can enjoy the show on Friday."),
    ("minh", "Good idea. Let's ask our teacher about it."),
]

VOICES = {
    "narrator": ("en", "com"),
    "minh": ("en", "co.uk"),
    "hoa": ("en", "com"),
}


def tts(text, voice="narrator", slow=False):
    lang, tld = VOICES[voice]
    buf = io.BytesIO()
    gTTS(text=text, lang=lang, tld=tld, slow=slow).write_to_fp(buf)
    return buf.getvalue()


def build(intro, segments):
    one = tts(intro)
    body = b"".join(tts(t, v) for v, t in segments)
    # Đọc 2 lần: intro + bài + (nhắc lại) + bài
    again = tts("Now listen again.")
    return one + body + again + body + tts("That is the end of the listening part.")


def main():
    os.makedirs(OUT, exist_ok=True)
    p1 = build(PART1_INTRO, [("narrator", t) for t in PART1])
    with open(os.path.join(OUT, "part1.mp3"), "wb") as f:
        f.write(p1)
    print("part1.mp3", len(p1))
    p2 = build(PART2_INTRO, PART2)
    with open(os.path.join(OUT, "part2.mp3"), "wb") as f:
        f.write(p2)
    print("part2.mp3", len(p2))


if __name__ == "__main__":
    main()
