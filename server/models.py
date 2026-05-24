from datetime import date

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import validates


db = SQLAlchemy()

# Exercise Categories 
VALID_CATEGORIES = (
    "strength",
    "cardio",
    "mobility",
    "core",
    "balance",
    "conditioning",
)

# Exercise Model
class Exercise(db.Model):
    __tablename__ = "exercises"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    category = db.Column(db.String(40), nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)
    
    # Relationships
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )
    workouts = association_proxy("workout_exercises", "workout")
    
    # Table Constraints
    __table_args__ = (
        CheckConstraint("length(name) >= 3", name="exercise_name_min_length"),
        CheckConstraint(
            "category IN ('strength', 'cardio', 'mobility', 'core', 'balance', 'conditioning')",
            name="exercise_category_allowed",
        ),
    )
    
    # Model Validation
    @validates("name")
    def validate_name(self, key, value):
        if not isinstance(value, str) or len(value.strip()) < 3:
            raise ValueError("Exercise name must be at least 3 characters.")
        return value.strip()

    @validates("category")
    def validate_category(self, key, value):
        if not isinstance(value, str) or value.strip().lower() not in VALID_CATEGORIES:
            raise ValueError(
                f"Exercise category must be one of: {', '.join(VALID_CATEGORIES)}."
            )
        return value.strip().lower()

    def __repr__(self):
        return f"<Exercise {self.id}: {self.name}>"

# Workout Model
class Workout(db.Model):
    __tablename__ = "workouts"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)
    
    # Relationships
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )
    exercises = association_proxy("workout_exercises", "exercise")
    
    # Table Constraints
    __table_args__ = (
        CheckConstraint("duration_minutes > 0", name="workout_duration_positive"),
        CheckConstraint("duration_minutes <= 720", name="workout_duration_max_12_hours"),
    )
    
    # Model Validation
    @validates("date")
    def validate_date(self, key, value):
        if not isinstance(value, date):
            raise ValueError("Workout date must be a valid date.")
        if value > date.today():
            raise ValueError("Workout date cannot be in the future.")
        return value

    @validates("duration_minutes")
    def validate_duration_minutes(self, key, value):
        if not isinstance(value, int) or value <= 0 or value > 720:
            raise ValueError("Workout duration must be between 1 and 720 minutes.")
        return value

    def __repr__(self):
        return f"<Workout {self.id}: {self.date}>"

# Workout Exercise Model
class WorkoutExercise(db.Model):
    __tablename__ = "workout_exercises"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(
        db.Integer,
        db.ForeignKey("workouts.id", ondelete="CASCADE"),
        nullable=False,
    )
    exercise_id = db.Column(
        db.Integer,
        db.ForeignKey("exercises.id", ondelete="CASCADE"),
        nullable=False,
    )
    reps = db.Column(db.Integer)
    sets = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)
    
    # Relationships
    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")
    
    # Table Constraints
    __table_args__ = (
        UniqueConstraint(
            "workout_id",
            "exercise_id",
            name="unique_exercise_per_workout",
        ),
        CheckConstraint("reps IS NULL OR reps > 0", name="workout_exercise_reps_positive"),
        CheckConstraint("sets IS NULL OR sets > 0", name="workout_exercise_sets_positive"),
        CheckConstraint(
            "duration_seconds IS NULL OR duration_seconds > 0",
            name="workout_exercise_duration_positive",
        ),
        CheckConstraint(
            "(duration_seconds IS NOT NULL) OR (reps IS NOT NULL AND sets IS NOT NULL)",
            name="workout_exercise_has_measurement",
        ),
    )
    
    # Model Validation
    @validates("reps", "sets", "duration_seconds")
    def validate_positive_optional_integer(self, key, value):
        if value is not None and (not isinstance(value, int) or value <= 0):
            label = key.replace("_", " ")
            raise ValueError(f"{label.capitalize()} must be a positive integer.")
        return value

    def __repr__(self):
        return (
            f"<WorkoutExercise {self.id}: workout={self.workout_id} "
            f"exercise={self.exercise_id}>"
        )
