"""Shared pytest fixtures."""

import pytest
from django.contrib.auth.models import User

from courses.models import Course


@pytest.fixture
def teacher(django_user_model: type[User]) -> User:
    """Returns a saved user who creates courses."""
    user = django_user_model.objects.create_user(username="teacher", password="testpass123")
    return user


@pytest.fixture
def my_course(teacher: User) -> Course:
    """Returns a saved course with the slug "my-course"."""
    return Course.objects.create(
        title="My Course",
        slug="my-course",
        overview="Overview.",
        cheatsheet="Cheatsheet.",
        created_by=teacher,
    )
