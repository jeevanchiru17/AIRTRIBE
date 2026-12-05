# DevTrack

A minimal Django backend for tracking engineering issues, like a stripped-down GitHub Issues. Reporters file Issues with a status and priority. Data is stored in two JSON files: `reporters.json` and `issues.json`.

## How to run

```bash
git clone https://github.com/jeevanchiru17/AIRTRIBE.git
cd AIRTRIBE/code/assignment/devtrack
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000/api/`. For POST requests in Postman, use **Body → raw → JSON**.

## Project structure

```
devtrack/
├── manage.py
├── reporters.json        # reporter data
├── issues.json           # issue data
├── devtrack/
│   ├── settings.py       # 'issues' registered in INSTALLED_APPS
│   └── urls.py           # includes issues.urls under /api/
└── issues/
    ├── models.py         # OOP classes: BaseEntity, Reporter, Issue, CriticalIssue, LowPriorityIssue
    ├── views.py          # endpoint logic
    └── urls.py
```

## Endpoints

### Reporters

| Method | URL | What it does |
|---|---|---|
| POST | `/api/reporters/` | Create a new reporter |
| GET | `/api/reporters/` | Get all reporters |
| GET | `/api/reporters/?id=1` | Get one reporter by ID (404 if not found) |

Example POST body:

```json
{ "id": 1, "name": "Jeevan", "email": "jeevan@example.com", "team": "backend" }
```

### Issues

| Method | URL | What it does |
|---|---|---|
| POST | `/api/issues/` | Create a new issue (reporter must exist) |
| GET | `/api/issues/` | Get all issues |
| GET | `/api/issues/?id=1` | Get one issue by ID (404 if not found) |
| GET | `/api/issues/?status=open` | Get all issues with that status |

Example POST body:

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

Response (201 Created):

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1,
  "message": "[URGENT] Login button not working on mobile — needs immediate attention"
}
```

Allowed values:
- `status`: `open`, `in_progress`, `resolved`, `closed`
- `priority`: `low`, `medium`, `high`, `critical`

### Error responses

| Code | When | Example |
|---|---|---|
| 400 | Validation fails | `{"error": "Title cannot be empty"}` |
| 404 | Record not found | `{"error": "Issue not found"}` |

## OOP design

- **`BaseEntity`** (abstract) defines an abstract `validate()` and a shared `to_dict()`.
- **`Reporter`** and **`Issue`** inherit from `BaseEntity` and implement their own `validate()`.
- **`CriticalIssue`** and **`LowPriorityIssue`** inherit from `Issue` and override `describe()`.
- The POST `/api/issues/` view picks the subclass based on priority, calls `validate()`, saves `to_dict()`, and adds `describe()` to the response as `message`.

## Design decision

**The API checks that the reporter exists before creating an issue.** An Issue stores a `reporter_id` (a one-to-many relationship). Saving an issue whose `reporter_id` matches no reporter would leave an orphan record pointing at nobody. So `POST /api/issues/` looks up `reporter_id` in `reporters.json` and returns `404 Reporter not found` if it's missing. This keeps the two JSON files consistent, the same job a foreign key does in a real database.

## Postman screenshots

### Success: POST /api/issues/ (201 Created)

![Success](screenshots/success.png)

### Failure: POST /api/issues/ with empty title (400 Bad Request)

![Failure](screenshots/failure.png)
