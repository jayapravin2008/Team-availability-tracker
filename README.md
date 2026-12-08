# Team Availability Tracker

A full-stack dashboard for tracking team members' availability with persistent SQLite storage, confirmed server-first UI updates, automatic toggle rollback on failure, and a responsive layout for desktop and mobile screens.

## Features

- **SQLite Persistence**: Creates a `members` table (`id`, `name`, `role`, `available`) and seeds 7 sample team members on first run.
- **REST API**:
  - `GET /members` returns all team members ordered by `id`.
  - `PATCH /members/<id>` validates `{"available": true | false}`, updates SQLite, and returns the confirmed member record.
- **Server-Confirmed Card Updates**:
  - Available members render as **green** cards; unavailable members render as **grey** cards.
  - Card styling and the top availability counter only update after the server confirms the `PATCH` request.
  - If a request fails (network offline or non-2xx server response), the toggle switches back to its previous confirmed state and an error banner is displayed.
- **Live Availability Counter**: Displays how many members are currently available at the top of the page, always matching the confirmed card states.
- **Responsive Design**: Multi-column grid on desktop and single-column touch-friendly layout on phone screens.

## Tech Stack

- **Backend**: Python, Flask, SQLite (`sqlite3`)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (`fetch`)
- **Tests**: `pytest`

## Project Structure

```text
.
├── app.py                # Flask app and API routes (/, /members, /members/<id>)
├── db.py                 # SQLite schema initialization, seeding, and queries
├── requirements.txt      # Python dependencies
├── static/
│   ├── app.js            # Frontend state management, API calls, rollback logic
│   └── styles.css        # Responsive styles for desktop and mobile
├── templates/
│   └── index.html        # Dashboard HTML template
├── tests/
│   └── test_app.py       # API and persistence tests
└── screenshots/
    ├── desktop.png       # Desktop view (1280x850)
    └── phone.png         # Phone view (390x844)
```

## Setup & Run Steps

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd <repo-folder>
   ```

2. **Create and activate a virtual environment** (recommended)
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```
   Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.  
   *(Optional: set `PORT=5050` if port `5000` is already in use on your machine.)*

5. **Run tests**
   ```bash
   python -m pytest -v
   ```

## API Reference

### `GET /members`
Returns the list of team members:
```json
[
  {
    "id": 1,
    "name": "Aarav Sharma",
    "role": "Frontend Developer",
    "available": true
  }
]
```

### `PATCH /members/<id>`
Updates a member's availability:
```json
{
  "available": false
}
```
- **200 OK**: Returns the updated member object.
- **400 Bad Request**: Returned if `available` is missing or not a boolean.
- **404 Not Found**: Returned if no member exists with the given `id`.

## Verification Checklist

- **Persistence**: Toggling a member updates `team.db` and refreshing the page preserves the saved state.
- **Failure Handling**: Blocking `PATCH /members/<id>` or stopping the server reverts the toggle back to its prior state, leaves card colors and count unchanged, and shows an error banner.
- **Count Accuracy**: The top summary (`X of Y members available`) is computed directly from confirmed member states so it always matches the cards.

## Screenshots

### Desktop (`1280x850`)
![Team Availability Tracker on Desktop](screenshots/desktop.png)

### Phone (`390x844`)
![Team Availability Tracker on Phone](screenshots/phone.png)
