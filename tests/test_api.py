from datetime import date

import pytest

from server.app import create_app
from server.models import Exercise, Workout, db


@pytest.fixture
def client():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        }
    )

    with app.app_context():
        db.create_all()
        exercise = Exercise(
            name="Push Up",
            category="strength",
            equipment_needed=False,
        )
        workout = Workout(
            date=date.today(),
            duration_minutes=30,
            notes="Test workout",
        )
        db.session.add_all([exercise, workout])
        db.session.commit()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


def test_get_workouts(client):
    response = client.get("/workouts")

    assert response.status_code == 200
    assert response.get_json()[0]["duration_minutes"] == 30


def test_create_exercise_validation(client):
    response = client.post(
        "/exercises",
        json={
            "name": "No",
            "category": "strength",
            "equipment_needed": False,
        },
    )

    assert response.status_code == 400


def test_add_exercise_to_workout(client):
    response = client.post(
        "/workouts/1/exercises/1/workout_exercises",
        json={"reps": 10, "sets": 3},
    )

    assert response.status_code == 201
    assert response.get_json()["reps"] == 10
