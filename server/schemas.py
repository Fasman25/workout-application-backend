from marshmallow import Schema, ValidationError, fields, validates_schema, validate
from datetime import date

try:
    from .models import VALID_CATEGORIES
except ImportError:
    from models import VALID_CATEGORIES


class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    category = fields.Str(required=True, validate=validate.OneOf(VALID_CATEGORIES))
    equipment_needed = fields.Bool(required=True)


class WorkoutBriefSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True, validate=validate.Range(min=1, max=720))
    notes = fields.Str(allow_none=True)

    @validates_schema
    def validate_date_not_future(self, data, **kwargs):

        workout_date = data.get("date")

        if workout_date and workout_date > date.today():
            raise ValidationError(
                "Workout date cannot be in the future.",
                field_name="date",
            )

# Exercise Brief Schema
class ExerciseBriefSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    category = fields.Str(dump_only=True)
    equipment_needed = fields.Bool(dump_only=True)

# Workout Exercise Schema
class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(allow_none=True, validate=validate.Range(min=1))
    sets = fields.Int(allow_none=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(allow_none=True, validate=validate.Range(min=1))
    exercise = fields.Nested(ExerciseBriefSchema, dump_only=True)
    
    # Schema Validation
    @validates_schema
    def validate_measurement(self, data, **kwargs):
        reps = data.get("reps")
        sets = data.get("sets")
        duration_seconds = data.get("duration_seconds")

        if duration_seconds is None and (reps is None or sets is None):
            raise ValidationError(
                "Provide duration_seconds, or provide both reps and sets.",
                field_name="measurement",
            )

        if (reps is None) != (sets is None):
            raise ValidationError(
                "Reps and sets must be provided together.",
                field_name="reps_sets",
            )

# Workout Schema
class WorkoutSchema(WorkoutBriefSchema):
    workout_exercises = fields.Nested(WorkoutExerciseSchema, many=True, dump_only=True)

# Exercise Detail Schema
class ExerciseDetailWorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(dump_only=True)
    sets = fields.Int(dump_only=True)
    duration_seconds = fields.Int(dump_only=True)
    workout = fields.Nested(WorkoutBriefSchema, dump_only=True)

# Exercise Detail Schema
class ExerciseDetailSchema(ExerciseSchema):
    workout_exercises = fields.Nested(
        ExerciseDetailWorkoutExerciseSchema,
        many=True,
        dump_only=True,
    )

exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)

exercise_detail_schema = ExerciseDetailSchema()

workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)

workout_exercise_schema = WorkoutExerciseSchema()
