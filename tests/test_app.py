import copy
import urllib.parse
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

import app

client = TestClient(app.app)
original_activities = copy.deepcopy(app.activities)


def setup_function():
    app.activities = copy.deepcopy(original_activities)


def test_get_activities_returns_activity_data():
    # Arrange
    expected_status = 200

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == expected_status
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert data["Chess Club"]["description"] == "Learn strategies and compete in chess tournaments"
    assert isinstance(data["Chess Club"]["participants"], list)


def test_signup_for_activity_adds_participant():
    # Arrange
    activity_name = "Chess Club"
    email = "newstudent@mergington.edu"
    url = f"/activities/{urllib.parse.quote(activity_name)}/signup?email={urllib.parse.quote(email)}"
    expected_status = 200

    # Act
    response = client.post(url)

    # Assert
    assert response.status_code == expected_status
    assert response.json()["message"] == f"Signed up {email} for {activity_name}"
    assert email in app.activities[activity_name]["participants"]


def test_signup_for_activity_duplicate_returns_400():
    # Arrange
    activity_name = "Chess Club"
    email = "michael@mergington.edu"
    url = f"/activities/{urllib.parse.quote(activity_name)}/signup?email={urllib.parse.quote(email)}"
    expected_status = 400

    # Act
    response = client.post(url)

    # Assert
    assert response.status_code == expected_status
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_remove_participant_success():
    # Arrange
    activity_name = "Chess Club"
    email = "daniel@mergington.edu"
    url = f"/activities/{urllib.parse.quote(activity_name)}/participants/{urllib.parse.quote(email)}"
    expected_status = 200

    # Act
    response = client.delete(url)

    # Assert
    assert response.status_code == expected_status
    assert response.json()["message"] == f"Removed {email} from {activity_name}"
    assert email not in app.activities[activity_name]["participants"]


def test_remove_participant_not_found_returns_404():
    # Arrange
    activity_name = "Chess Club"
    email = "missing@mergington.edu"
    url = f"/activities/{urllib.parse.quote(activity_name)}/participants/{urllib.parse.quote(email)}"
    expected_status = 404

    # Act
    response = client.delete(url)

    # Assert
    assert response.status_code == expected_status
    assert response.json()["detail"] == "Participant not found"


def test_signup_nonexistent_activity_returns_404():
    # Arrange
    activity_name = "Nonexistent Club"
    email = "any@student.edu"
    url = f"/activities/{urllib.parse.quote(activity_name)}/signup?email={urllib.parse.quote(email)}"
    expected_status = 404

    # Act
    response = client.post(url)

    # Assert
    assert response.status_code == expected_status
    assert response.json()["detail"] == "Activity not found"
