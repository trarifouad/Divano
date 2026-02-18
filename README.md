# Costume Rental System

A comprehensive costume rental management system built with Python and PyQt6.

## Features

- **Client Management**: Track customer information and rental history
- **Inventory Management**: Organize costumes by series and individual pieces
- **Reservation System**: Handle bookings with date conflict detection
- **Payment Tracking**: Record payments and manage refunds
- **Cleaning Queue**: Track costume cleaning status
- **Reports**: Generate revenue, inventory, and client reports
- **Backup System**: Automatic database backups

## Architecture

The application follows a clean architecture pattern with clear separation of concerns:

- **UI Layer** (PyQt6): User interface components
- **Business Layer**: Business logic and workflow orchestration
- **Data Layer**: Database access through repositories
- **Database**: SQLite with SQLAlchemy ORM

## Installation

### Quick Setup (Recommended)

Use the setup script to automatically configure your development environment:

**On Linux/Mac:**
```bash
./setup_dev.sh
```

**On Windows:**
```bash
setup_dev.bat
```

### Manual Setup

1. Clone the repository
2. Configure git to handle divergent branches (prevents pull errors):
   ```bash
   git config pull.rebase false
   ```
3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and configure settings
6. Run the application:
   ```bash
   python main.py
   ```

## Project Structure

See `VISUAL_STRUCTURE.txt` for detailed project organization.

## Development

### Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on contributing to the project.

### Running Tests
```bash
pytest tests/
```

### Code Style
Follow PEP 8 guidelines for Python code.

## License

Proprietary - All rights reserved
