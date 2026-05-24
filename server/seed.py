#!/usr/bin/env python3

from datetime import date, timedelta

from app import app
from models import Exercise, Workout, WorkoutExercise, db


with app.app_context():
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()

    exercises = [
        Exercise(name="Push Up", category="strength", equipment_needed=False),
        Exercise(name="Kettlebell Swing", category="conditioning", equipment_needed=True),
        Exercise(name="Plank", category="core", equipment_needed=False),
        Exercise(name="Jump Rope", category="cardio", equipment_needed=True),
        Exercise(name="Hip Mobility Flow", category="mobility", equipment_needed=False),
    ]

    workouts = [
        Workout(
            date=date.today() - timedelta(days=3),
            duration_minutes=45,
            notes="Upper body strength with a short finisher.",
        ),
        Workout(
            date=date.today() - timedelta(days=1),
            duration_minutes=30,
            notes="Conditioning and core session.",
        ),
        Workout(
            date=date.today(),
            duration_minutes=20,
            notes="Recovery mobility work.",
        ),
    ]

    db.session.add_all(exercises + workouts)
    db.session.flush()

    workout_exercises = [
        WorkoutExercise(workout=workouts[0], exercise=exercises[0], reps=12, sets=4),
        WorkoutExercise(workout=workouts[0], exercise=exercises[1], reps=15, sets=3),
        WorkoutExercise(workout=workouts[1], exercise=exercises[3], duration_seconds=300),
        WorkoutExercise(workout=workouts[1], exercise=exercises[2], duration_seconds=180),
        WorkoutExercise(workout=workouts[2], exercise=exercises[4], duration_seconds=900),
    ]

    db.session.add_all(workout_exercises)
    db.session.commit()

    print("Seeded workout API database.")
