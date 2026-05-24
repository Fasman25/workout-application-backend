# Workout Tracker API

A Flask backend API for personal trainers to manage reusable exercises, workouts, and the exercise prescriptions attached to each workout. The app uses SQLAlchemy models, relational constraints, model-level validations, Marshmallow serialization/deserialization, and a repeatable seed file.

## Tech Stack

- Python 3.8+
- Flask 2.2.2
- Flask-SQLAlchemy 3.0.3
- Flask-Migrate 3.1.0
- Marshmallow 3.20.1
- SQLite

## Project Structure

```txt
workout-application-backend/
├── migrations/
├── server/
│   ├── app.py
│   ├── models.py
│   ├── schemas.py
│   └── seed.py
├── tests/
├── Pipfile
├── Pipfile.lock
└── README.md
```

## Installation

```bash
pipenv install
pipenv shell
```

Initialize and migrate the database:

### Linux/macOS

```bash
export FLASK_APP=server.app

flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### Windows PowerShell:

```powershell
$env:FLASK_APP = "server.app"

flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

Seed the database:

```bash
python server/seed.py
```

The seed file clears existing workout, exercise, and join-table rows before adding starter data, so it can be run repeatedly without duplicating records.

## Running the API

### Linux/macOS

```bash
export FLASK_APP=server.app
flask run --port 5555
```

### Windows PowerShell

```powershell
$env:FLASK_APP = "server.app"
flask run --port 5555
```

The API will be available at `http://127.0.0.1:5555`.

## Models

### Exercise

- `id`: integer primary key
- `name`: required, unique string with at least 3 characters
- `category`: required string, limited to supported categories
- `equipment_needed`: required boolean

### Workout

- `id`: integer primary key
- `date`: required date, cannot be in the future
- `duration_minutes`: required positive integer up to 720
- `notes`: optional text

### WorkoutExercise

- `id`: integer primary key
- `workout_id`: required foreign key
- `exercise_id`: required foreign key
- `reps`: optional positive integer
- `sets`: optional positive integer
- `duration_seconds`: optional positive integer

Each workout exercise must include either `duration_seconds` or both `reps` and `sets`.

## Relations
- A Workout has many WorkoutExercises
- An Exercise has many WorkoutExercises
- A Workout has many Exercises through WorkoutExercises
- An Exercise has many Workouts through WorkoutExercises
- A WorkoutExercise belongs to a Workout
- A WorkoutExercise belongs to an Exercise

Cascade delete behaviour automatically removes related 'WorkoutExercise' rows when a 'Workout' or 'Exercise' is deleted.

## Endpoints

### Workouts

`GET /workouts`

Returns all workouts with their attached exercise prescriptions.

`GET /workouts/<id>`

Returns a single workout with associated exercises and reps, sets, or duration data.

`POST /workouts`

Creates a workout.

Example body:

```json
{
  "date": "2026-05-22",
  "duration_minutes": 45,
  "notes": "Strength and conditioning session"
}
```

`DELETE /workouts/<id>`

Deletes a workout and its associated `WorkoutExercise` rows.

### Exercises

`GET /exercises`

Returns all reusable exercises.

`GET /exercises/<id>`

Returns a single exercise with workouts where it appears.

`POST /exercises`

Creates an exercise.

Example body:

```json
{
  "name": "Goblet Squat",
  "category": "strength",
  "equipment_needed": true
}
```

`DELETE /exercises/<id>`

Deletes an exercise and its associated `WorkoutExercise` rows.

### Workout Exercises

`POST /workouts/<workout_id>/exercises/<exercise_id>/workout_exercises`

Adds an exercise to a workout with reps/sets or duration.

Example reps/sets body:

```json
{
  "reps": 10,
  "sets": 3
}
```

Example duration body:

```json
{
  "duration_seconds": 300
}
```

## Validations and Constraints

The project includes multiple layers of protection:

- Table constraints: required columns, unique exercise names, allowed exercise categories, positive workout duration, positive reps/sets/duration, unique exercise per workout, required measurement data.
- Model validations: exercise name/category, workout date/duration, positive workout exercise metrics.
- Schema validations: field length/range/category checks and cross-field validation for reps/sets/duration.
- Cascade delete behavior automatically removes related WorkoutExercise rows when a Workout or Exercise is deleted.

## Optional Testing

If `pytest` is installed, run:

```bash
pytest
```
