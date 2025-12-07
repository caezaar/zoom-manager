# Project Context

## Purpose
ZoomManagerV1.0 is a desktop application designed to manage Zoom sessions and integrate with Google services. It serves as a "Zoom Studio" for managing sessions, likely for educational or organizational purposes. It features a modern UI with Fluent Design, Google Sheets integration for data management, and automated workflows.

## Tech Stack
- **Language**: Python 3.x
- **GUI Framework**: PyQt5, PyQt-Fluent-Widgets, qt-material, SuperQt, pyqtgraph
- **Database**: SQLAlchemy, SQLAlchemy-Utils, SQLite (studio.db, zoom_manager.db)
- **Google Integration**: google-api-python-client, google-auth-oauthlib, google-auth-httplib2, gspread, oauth2client
- **Data Processing**: pandas, openpyxl
- **AI/LLM**: langchain, chromadb
- **Testing**: pytest, Faker
- **Code Quality**: ruff, black
- **Security**: bcrypt

## Project Conventions

### Code Style
- **Formatter**: `black` for code formatting.
- **Linter**: `ruff` for linting.
- **Naming**: Standard Python snake_case for functions/variables, PascalCase for classes.
- **Type Hinting**: Encouraged for new code.

### Architecture Patterns
- **Modular Structure**:
    - `ui/`: Contains all user interface code, organized by components, pages, and dialogs.
    - `services/`: Business logic and service layer.
    - `database/`: Database models and connection logic.
    - `utils/`: Helper functions and utilities.
- **UI Design**:
    - Uses `PyQt-Fluent-Widgets` for a modern Windows 11-style look.
    - Supports Right-To-Left (RTL) layout (configured in `main.py`).
    - Custom styling in `ui/styles.py`.
- **Database**: SQLAlchemy ORM for database interactions.

### Testing Strategy
- **Framework**: `pytest` is used for testing.
- **Integration Tests**: Scripts like `run_integration_test.py` exist for integration testing.
- **Reproduction Scripts**: `reproduce_*.py` scripts are used for isolating and debugging specific issues.

### Git Workflow
- Standard feature branch workflow is implied.
- Commit messages should be descriptive.

## Domain Context
- **Zoom Management**: Managing Zoom links, sessions, and potentially attendance.
- **Google Ecosystem**: Heavy integration with Google Sheets for data storage or reporting.
- **"Zoom Studio"**: The application branding.

## Important Constraints
- **OS**: Windows (implied by `ctypes.windll` usage in `main.py`).
- **UI**: Must support RTL layout.
- **Dependencies**: Must handle missing `qfluentwidgets` gracefully (as seen in `main.py`).

## External Dependencies
- **Google Cloud Platform**: Requires `credentials.json` and `client_secret.json` for API access.
- **Zoom**: Implied integration for session management.
