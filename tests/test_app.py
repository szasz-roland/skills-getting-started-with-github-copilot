from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    original_activities = deepcopy(activities)
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        activities.clear()
        activities.update(original_activities)


@pytest.fixture
def empty_activity(client):
    activity_name = "Test Activity"
    activities[activity_name] = {
        "description": "Activity for API tests",
        "schedule": "Mondays",
        "max_participants": 10,
        "participants": [],
    }
    return activity_name


def test_get_activities_returns_activity_details(client, empty_activity):
    # Arrange
    expected_activity = activities[empty_activity].copy()

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()[empty_activity] == expected_activity


def test_signup_adds_participant(client, empty_activity):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{empty_activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for {empty_activity}"
    }
    assert email in activities[empty_activity]["participants"]


def test_signup_rejects_duplicate_participant(client, empty_activity):
    # Arrange
    email = "student@mergington.edu"
    activities[empty_activity]["participants"].append(email)

    # Act
    response = client.post(
        f"/activities/{empty_activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert activities[empty_activity]["participants"] == [email]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"
    email = "student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404


def test_unregister_removes_participant(client, empty_activity):
    # Arrange
    email = "student@mergington.edu"
    activities[empty_activity]["participants"].append(email)

    # Act
    response = client.delete(
        f"/activities/{empty_activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {empty_activity}"
    }
    assert email not in activities[empty_activity]["participants"]


def test_unregister_rejects_absent_participant(client, empty_activity):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{empty_activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
