"""create workout tables

Revision ID: 0001_create_workout_tables
Revises:
Create Date: 2026-05-22

"""
from alembic import op
import sqlalchemy as sa


revision = "0001_create_workout_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "exercises",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("category", sa.String(length=40), nullable=False),
        sa.Column("equipment_needed", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "category IN ('strength', 'cardio', 'mobility', 'core', 'balance', 'conditioning')",
            name="exercise_category_allowed",
        ),
        sa.CheckConstraint("length(name) >= 3", name="exercise_name_min_length"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_table(
        "workouts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.CheckConstraint("duration_minutes <= 720", name="workout_duration_max_12_hours"),
        sa.CheckConstraint("duration_minutes > 0", name="workout_duration_positive"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "workout_exercises",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("workout_id", sa.Integer(), nullable=False),
        sa.Column("exercise_id", sa.Integer(), nullable=False),
        sa.Column("reps", sa.Integer(), nullable=True),
        sa.Column("sets", sa.Integer(), nullable=True),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "(duration_seconds IS NOT NULL) OR (reps IS NOT NULL AND sets IS NOT NULL)",
            name="workout_exercise_has_measurement",
        ),
        sa.CheckConstraint(
            "duration_seconds IS NULL OR duration_seconds > 0",
            name="workout_exercise_duration_positive",
        ),
        sa.CheckConstraint("reps IS NULL OR reps > 0", name="workout_exercise_reps_positive"),
        sa.CheckConstraint("sets IS NULL OR sets > 0", name="workout_exercise_sets_positive"),
        sa.ForeignKeyConstraint(["exercise_id"], ["exercises.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["workout_id"], ["workouts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("workout_id", "exercise_id", name="unique_exercise_per_workout"),
    )


def downgrade():
    op.drop_table("workout_exercises")
    op.drop_table("workouts")
    op.drop_table("exercises")
