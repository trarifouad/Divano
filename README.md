<h1 align="center">👔 Divano - Costume Rental Management System</h1>

<p align="center">
  <strong>A comprehensive, modern desktop application and RESTful API backend for managing a costume and formal wear rental business.</strong>
</p>

## 📖 About The Project

**Divano** is a full-featured costume rental management system designed to streamline the daily operations of a rental shop. Instead of relying on manual ledgers or generic tools, Divano provides a tailored experience covering the entire lifecycle of a rented item.

From the moment an item is added to the **inventory**, to being booked in a **reservation** by a **client**, tracked for **payment**, and automatically placed in a **cleaning queue** upon return — Divano handles it all. 

It is built with a modern architecture featuring a highly responsive **PyQt6 desktop interface** (frontend) that communicates perfectly with a robust **FastAPI backend** running on a **PostgreSQL** (or SQLite) database.

---

## ✨ Core Features

*   👥 **Client Management:** Track customer profiles, contact info (with local validation), full rental history, and outstanding balances.
*   📦 **Advanced Inventory System:** Organize stock hierarchically by `Series` (e.g., "Classic Navy Blue Suit") down to individual physical `Pieces` (e.g., "Pants, Size 48, 95cm length"). Track condition (New, Good, Damaged) per piece.
*   📅 **Smart Reservations:** A multi-step wizard to book pieces, calculate rental durations, prevent date conflicts, and log initial payments.
*   💳 **Financial Tracking:** Track whether a reservation is unpaid, partially paid (advance deposits), or fully paid. Supports different payment methods.
*   🧼 **Lifecycle & Cleaning Queue:** Automated tracking of returned items directly into a cleaning queue before they become listed as "Available" again.
*   🔔 **Notifications & Alerts:** Stay on top of operations with automated alerts for late costume returns, overdue payments, and items stuck too long in cleaning.

---

## 🛠️ Built With

*   **Frontend:** Python, PyQt6, Custom QSS Design System
*   **Backend:** Python, FastAPI, Uvicorn
*   **Database:** PostgreSQL / SQLite, SQLAlchemy ORM
*   **Architecture:** REST API, Client-Server Separation

---

## 🚀 Getting Started

### Prerequisites

*   Python 3.8+
*   PostgreSQL (Optional, SQLite is supported out of the box for local environments)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/ay-boutera/Divano.git
   cd Divano/Code
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**
   Set up your `.env` file to configure your database connection and secrets:
   ```env
   # Example .env configuration
   DATABASE_URL=postgresql://user:password@localhost:5432/divano_db
   # DATABASE_URL=sqlite:///data/database/costume_rental.db
   SECRET_KEY=your-secure-key
   ```

4. **Start the FastAPI Backend Server**
   ```bash
   python server/main.py
   # OR: uvicorn server.main:app --reload
   ```

5. **Start the Desktop Application (Frontend)**
   Open a new terminal, activate your virtual environment, and run:
   ```bash
   python main.py
   ```

---

## 🏗️ Technical Architecture

The application strictly separates backend API logic from desktop UI rendering.

```text
Code/
├── server/             # FastAPI Backend App (Routers, Middleware, API logic)
├── database/           # SQLAlchemy Models, Repositories, DB Manager
├── ui/                 # PyQt6 Frontend App (Views, Reusable Widgets, Styles)
├── config/             # Shared Business Configuration & Enums
├── tests/              # Pytest backend and frontend tests
└── main.py             # Desktop App Entry Point (UI launcher)
```

## 📄 License

Proprietary - All rights reserved.
