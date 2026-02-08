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

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and configure settings
5. Run the application:
   ```bash
   python main.py
   ```

## Project Structure

See `VISUAL_STRUCTURE.txt` for detailed project organization.

## Development

### Running Tests
```bash
pytest tests/
```

### Code Style
Follow PEP 8 guidelines for Python code.

## License

Proprietary - All rights reserved
