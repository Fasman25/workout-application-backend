import os

from flask import Flask, jsonify, make_response, request
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

try:
    from .models import Exercise, Workout, WorkoutExercise, db
    from .schemas import (
        ExerciseDetailSchema,
        ExerciseSchema,
        WorkoutExerciseSchema,
        WorkoutSchema,
    )
except ImportError:
    from models import Exercise, Workout, WorkoutExercise, db
    from schemas import (
        ExerciseDetailSchema,
        ExerciseSchema,
        WorkoutExerciseSchema,
        WorkoutSchema,
    )

basedir = os.path.abspath(os.path.dirname(__file__))

migrate = Migrate()

exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
exercise_detail_schema = ExerciseDetailSchema()
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)
workout_exercise_schema = WorkoutExerciseSchema()


def error_response(message, status_code):
    return make_response(jsonify({"error": message}), status_code)


def create_app(config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(basedir, 'app.db')}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.json.compact = False

    if config:
        app.config.update(config)

    db.init_app(app)
    migrate.init_app(app, db)

    register_routes(app)
    return app


def register_routes(app):
    app.register_error_handler(ValidationError, handle_validation_error)
    app.register_error_handler(ValueError, handle_value_error)
    app.register_error_handler(IntegrityError, handle_integrity_error)

    app.add_url_rule("/", view_func=index)
    app.add_url_rule("/workouts", view_func=get_workouts, methods=["GET"])
    app.add_url_rule("/workouts/<int:id>", view_func=get_workout, methods=["GET"])
    app.add_url_rule("/workouts", view_func=create_workout, methods=["POST"])
    app.add_url_rule("/workouts/<int:id>", view_func=delete_workout, methods=["DELETE"])
    app.add_url_rule("/exercises", view_func=get_exercises, methods=["GET"])
    app.add_url_rule("/exercises/<int:id>", view_func=get_exercise, methods=["GET"])
    app.add_url_rule("/exercises", view_func=create_exercise, methods=["POST"])
    app.add_url_rule("/exercises/<int:id>", view_func=delete_exercise, methods=["DELETE"])
    app.add_url_rule(
        "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
        view_func=add_exercise_to_workout,
        methods=["POST"],
    )


def handle_validation_error(error):
    return error_response(error.messages, 400)


def handle_value_error(error):
    return error_response(str(error), 400)


def handle_integrity_error(error):
    db.session.rollback()

    original_error = str(error.orig)

    if "unique_exercise_per_workout" in original_error:
        return error_response(
            "This exercise has already been added to the workout.",
            400,
        )

    if "UNIQUE constraint failed: exercises.name" in original_error:
        return error_response(
            "Exercise name must be unique. An exercise with this name already exists.",
            400,
        )  

    return error_response(
        "Request violates a database constraint.",
         400,
        )


def index():
    return {
        "message": "Workout API",
        "endpoints": [
            "/workouts",
            "/workouts/<id>",
            "/exercises",
            "/exercises/<id>",
            "/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises",
        ],
    }

# Workout Routes
def get_workouts():
    workouts = Workout.query.order_by(Workout.date.desc(), Workout.id.desc()).all()
    return make_response(jsonify(workouts_schema.dump(workouts)), 200)


def get_workout(id):
    workout = Workout.query.get(id)
    if workout is None:
        return error_response("Workout not found.", 404)
    return make_response(jsonify(workout_schema.dump(workout)), 200)


def create_workout():
    data = workout_schema.load(request.get_json() or {})
    workout = Workout(**data)
    db.session.add(workout)
    db.session.commit()
    return make_response(jsonify(workout_schema.dump(workout)), 201)


def delete_workout(id):
    workout = Workout.query.get(id)
    if workout is None:
        return error_response("Workout not found.", 404)

    db.session.delete(workout)
    db.session.commit()
    return make_response("", 204)

# Exercise Routes
def get_exercises():
    exercises = Exercise.query.order_by(Exercise.name.asc()).all()
    return make_response(jsonify(exercises_schema.dump(exercises)), 200)


def get_exercise(id):
    exercise = Exercise.query.get(id)
    if exercise is None:
        return error_response("Exercise not found.", 404)
    return make_response(jsonify(exercise_detail_schema.dump(exercise)), 200)


def create_exercise():
    data = exercise_schema.load(request.get_json() or {})
    exercise = Exercise(**data)
    db.session.add(exercise)
    db.session.commit()
    return make_response(jsonify(exercise_schema.dump(exercise)), 201)


def delete_exercise(id):
    exercise = Exercise.query.get(id)
    if exercise is None:
        return error_response("Exercise not found.", 404)

    db.session.delete(exercise)
    db.session.commit()
    return make_response("", 204)

# Workout Exercise Routes
def add_exercise_to_workout(workout_id, exercise_id):
    workout = Workout.query.get(workout_id)
    if workout is None:
        return error_response("Workout not found.", 404)

    exercise = Exercise.query.get(exercise_id)
    if exercise is None:
        return error_response("Exercise not found.", 404)

    data = workout_exercise_schema.load(request.get_json() or {})
    workout_exercise = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        **data,
    )
    db.session.add(workout_exercise)
    db.session.commit()
    return make_response(jsonify(workout_exercise_schema.dump(workout_exercise)), 201)


app = create_app()


if __name__ == "__main__":
    app.run(port=5555, debug=True)
