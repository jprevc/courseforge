"""Tests for Course model and course list/detail views."""

import pytest
from django.contrib.auth.models import User
from django.test import Client
from django.urls import reverse
from pytest_django.asserts import assertTemplateUsed

from .models import Course, Exercise


@pytest.mark.django_db
def test_course_creation(teacher: User) -> None:
    """Creating a course with required fields persists correctly."""
    course = Course.objects.create(
        title="Introduction to Python",
        slug="intro-python",
        overview="Learn Python basics.",
        cheatsheet="print('hello')",
        created_by=teacher,
    )
    course.refresh_from_db()
    assert course.title == "Introduction to Python"
    assert course.slug == "intro-python"
    assert course.overview == "Learn Python basics."
    assert course.cheatsheet == "print('hello')"
    assert course.created_by == teacher
    assert course.has_questions
    assert not course.has_flashcards


@pytest.mark.django_db
def test_course_list_returns_200(client: Client) -> None:
    """Anonymous user can view course list."""
    response = client.get(reverse("courses:list"))
    assert response.status_code == 200


@pytest.mark.django_db
def test_course_list_uses_template(client: Client) -> None:
    """Course list renders the correct template."""
    response = client.get(reverse("courses:list"))
    assertTemplateUsed(response, "courses/course_list.html")


@pytest.mark.django_db
def test_course_list_shows_courses_in_context(client: Client, teacher: User) -> None:
    """Course list context contains courses ordered by created_at."""
    Course.objects.create(title="Course A", slug="course-a", overview="A", cheatsheet="a", created_by=teacher)
    Course.objects.create(title="Course B", slug="course-b", overview="B", cheatsheet="b", created_by=teacher)
    response = client.get(reverse("courses:list"))
    assert response.status_code == 200
    courses = list(response.context["courses"])
    assert len(courses) == 2
    # Newest first
    assert courses[0].slug == "course-b"
    assert courses[1].slug == "course-a"


@pytest.mark.django_db
def test_course_detail_returns_200_for_valid_slug(client: Client, my_course: Course) -> None:
    """Course detail returns 200 when slug exists."""
    response = client.get(reverse("courses:detail", kwargs={"slug": my_course.slug}))
    assert response.status_code == 200
    assert response.context["course"].slug == "my-course"


@pytest.mark.django_db
def test_course_detail_returns_404_for_invalid_slug(client: Client) -> None:
    """Course detail returns 404 when slug does not exist."""
    response = client.get(reverse("courses:detail", kwargs={"slug": "nonexistent-slug"}))
    assert response.status_code == 404


@pytest.mark.django_db
def test_course_detail_uses_template(client: Client, my_course: Course) -> None:
    """Course detail renders the correct template."""
    response = client.get(reverse("courses:detail", kwargs={"slug": my_course.slug}))
    assertTemplateUsed(response, "courses/course_detail.html")


@pytest.mark.django_db
def test_exercise_post_non_numeric_answer_is_incorrect_not_500(
    client: Client, my_course: Course, teacher: User
) -> None:
    """A non-numeric multiple-choice answer is graded incorrect with nothing selected."""
    Exercise.objects.create(
        course=my_course,
        order_index=0,
        exercise_type=Exercise.ExerciseType.MULTIPLE_CHOICE,
        question="Q?",
        payload={"options": ["a", "b"], "correct_index": 0},
    )
    client.force_login(teacher)
    response = client.post(reverse("courses:exercise", kwargs={"slug": my_course.slug, "index": 0}), {"answer": "abc"})
    assert response.status_code == 200
    assert response.context["correct"] is False
    assert response.context["selected_answer"] is None
