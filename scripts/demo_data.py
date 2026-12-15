"""Seeds synthetic demo courses (run through `manage.py shell`); never real data and never an LLM call."""

from courses.models import Course, Exercise, Flashcard

COURSES = [
    ("Intro to Astronomy", "Stars, planets and how we study them.", "Light-years measure distance."),
    ("Basics of Sourdough", "Flour, water, salt and patience.", "Hydration is water over flour."),
    ("Chess Openings", "Control the centre and develop your pieces.", "Castle early."),
]

for title, overview, cheatsheet in COURSES:
    course, _ = Course.objects.get_or_create(
        slug=title.lower().replace(" ", "-"),
        defaults={
            "title": title,
            "overview": f"## {title}\n\n{overview}",
            "cheatsheet": f"- {cheatsheet}",
            "has_flashcards": True,
            "generation_model": "demo",
        },
    )
    Exercise.objects.get_or_create(
        course=course,
        order_index=0,
        defaults={
            "exercise_type": Exercise.ExerciseType.MULTIPLE_CHOICE,
            "question": f"Which statement fits {title}?",
            "payload": {"options": ["The first", "The second", "The third"], "correct_index": 1},
        },
    )
    Flashcard.objects.get_or_create(course=course, order_index=0, defaults={"front": "Key idea", "back": overview})
