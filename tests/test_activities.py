"""Tests for activity endpoints."""

import pytest
from fastapi.testclient import TestClient


def test_get_activities(client, reset_activities):
    """Test getting list of all activities."""
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    
    # Check that activities are returned
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "Basketball" in data
    assert "Soccer" in data


def test_get_activities_structure(client, reset_activities):
    """Test that activity structure is correct."""
    response = client.get("/activities")
    data = response.json()
    
    activity = data["Chess Club"]
    assert "description" in activity
    assert "schedule" in activity
    assert "max_participants" in activity
    assert "participants" in activity
    assert isinstance(activity["participants"], list)


def test_get_activities_participants(client, reset_activities):
    """Test that participants are correctly returned."""
    response = client.get("/activities")
    data = response.json()
    
    chess_participants = data["Chess Club"]["participants"]
    assert len(chess_participants) == 2
    assert "michael@mergington.edu" in chess_participants
    assert "daniel@mergington.edu" in chess_participants


def test_signup_new_participant(client, reset_activities):
    """Test signing up a new participant for an activity."""
    response = client.post(
        "/activities/Chess Club/signup?email=newemail@mergington.edu"
    )
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "Signed up" in data["message"]
    assert "newemail@mergington.edu" in data["message"]


def test_signup_creates_entry(client, reset_activities):
    """Test that signup actually adds the participant."""
    client.post(
        "/activities/Chess Club/signup?email=newstudent@mergington.edu"
    )
    
    response = client.get("/activities")
    data = response.json()
    
    participants = data["Chess Club"]["participants"]
    assert "newstudent@mergington.edu" in participants
    assert len(participants) == 3


def test_signup_duplicate_email(client, reset_activities):
    """Test that signing up with duplicate email fails."""
    response = client.post(
        "/activities/Chess Club/signup?email=michael@mergington.edu"
    )
    assert response.status_code == 400
    data = response.json()
    assert "already signed up" in data["detail"]


def test_signup_nonexistent_activity(client, reset_activities):
    """Test that signing up for nonexistent activity fails."""
    response = client.post(
        "/activities/Nonexistent Club/signup?email=student@mergington.edu"
    )
    assert response.status_code == 404
    data = response.json()
    assert "not found" in data["detail"]


def test_unregister_participant(client, reset_activities):
    """Test unregistering a participant from an activity."""
    response = client.delete(
        "/activities/Chess Club/unregister?email=michael@mergington.edu"
    )
    assert response.status_code == 200
    data = response.json()
    assert "Unregistered" in data["message"]


def test_unregister_removes_participant(client, reset_activities):
    """Test that unregister actually removes the participant."""
    client.delete(
        "/activities/Chess Club/unregister?email=michael@mergington.edu"
    )
    
    response = client.get("/activities")
    data = response.json()
    
    participants = data["Chess Club"]["participants"]
    assert "michael@mergington.edu" not in participants
    assert len(participants) == 1


def test_unregister_nonexistent_activity(client, reset_activities):
    """Test unregistering from nonexistent activity fails."""
    response = client.delete(
        "/activities/Nonexistent Club/unregister?email=student@mergington.edu"
    )
    assert response.status_code == 404


def test_unregister_nonexistent_participant(client, reset_activities):
    """Test unregistering a participant not in activity fails."""
    response = client.delete(
        "/activities/Chess Club/unregister?email=notinclass@mergington.edu"
    )
    assert response.status_code == 400
    data = response.json()
    assert "not found" in data["detail"]
