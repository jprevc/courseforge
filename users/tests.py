"""Tests for register and login flows."""

from urllib.parse import urlparse

import pytest
from django.contrib.auth.models import User
from django.test import Client
from django.urls import reverse
from pytest_django.asserts import assertContains, assertRedirects, assertTemplateUsed


@pytest.fixture
def login_user(django_user_model: type[User]) -> User:
    """Returns a saved user "testuser" who can log in."""
    user = django_user_model.objects.create_user(username="testuser", password="testpass123")
    return user


@pytest.mark.django_db
def test_register_get_returns_200(client: Client) -> None:
    """GET register page returns 200."""
    response = client.get(reverse("register"))
    assert response.status_code == 200
    assertTemplateUsed(response, "users/register.html")


@pytest.mark.django_db
def test_register_post_creates_user_and_redirects(client: Client, django_user_model: type[User]) -> None:
    """POST with valid data creates user, logs in, and redirects to dashboard."""
    response = client.post(
        reverse("register"),
        {
            "username": "newuser",
            "password1": "ComplexPass123!",
            "password2": "ComplexPass123!",
        },
    )
    assertRedirects(response, reverse("dashboard"))
    user = django_user_model.objects.get(username="newuser")
    assert user.check_password("ComplexPass123!")
    # Session should have user logged in; dashboard should be accessible
    dashboard_response = client.get(reverse("dashboard"))
    assert dashboard_response.status_code == 200


@pytest.mark.django_db
def test_register_post_invalid_data_returns_form_errors(client: Client, django_user_model: type[User]) -> None:
    """POST with invalid data (e.g. password mismatch) re-renders form with errors."""
    response = client.post(
        reverse("register"),
        {
            "username": "newuser",
            "password1": "ComplexPass123!",
            "password2": "DifferentPass123!",
        },
    )
    assert response.status_code == 200
    assert not django_user_model.objects.filter(username="newuser").exists()
    assertContains(response, "password", status_code=200)


@pytest.mark.django_db
def test_login_get_returns_200(client: Client) -> None:
    """GET login page returns 200."""
    response = client.get(reverse("login"))
    assert response.status_code == 200
    assertTemplateUsed(response, "users/login.html")


@pytest.mark.django_db
@pytest.mark.usefixtures("login_user")
def test_login_post_valid_credentials_redirects(client: Client) -> None:
    """POST with valid credentials logs in and redirects."""
    response = client.post(
        reverse("login"),
        {"username": "testuser", "password": "testpass123"},
    )
    assert response.status_code == 302
    # Session should have user logged in
    dashboard_response = client.get(reverse("dashboard"))
    assert dashboard_response.status_code == 200
    assert dashboard_response.wsgi_request.user.username == "testuser"


@pytest.mark.django_db
@pytest.mark.usefixtures("login_user")
def test_login_post_invalid_credentials_returns_form_errors(client: Client) -> None:
    """POST with wrong password re-renders login form; user is not logged in."""
    response = client.post(
        reverse("login"),
        {"username": "testuser", "password": "wrongpassword"},
    )
    assert response.status_code == 200
    # Still on login page (not redirected); unauthenticated user cannot access dashboard
    dashboard_response = client.get(reverse("dashboard"))
    assert dashboard_response.status_code == 302
    location = dashboard_response.get("Location", "")
    assert urlparse(location).path == reverse("login")


@pytest.mark.django_db
def test_login_redirect_authenticated_user(client: Client, login_user: User) -> None:
    """Authenticated user visiting login is redirected (redirect_authenticated_user)."""
    client.force_login(login_user)
    response = client.get(reverse("login"))
    assert response.status_code == 302
