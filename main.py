"""Main Entry Point"""

import sys
import os
import glob
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor, QFontDatabase, QFont
from PyQt6.QtCore import Qt
from dotenv import load_dotenv

from database.db_manager import DatabaseManager
from ui.main_window import MainWindow
from ui.dialogs.login_screen import LoginScreen, get_users, add_user
from ui.dialogs.first_time_single_form import FirstRunSingleForm
from ui.components.session import Session
from utils.logger import setup_logger


import multiprocessing
from server.launcher import ServerLauncher

# http://127.0.0.1:8000/api/v1/docs for documentation


def main():
    """Application entry point"""
    # Required for PyInstaller + multiprocessing
    multiprocessing.freeze_support()

    load_dotenv()

    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("Starting Costume Rental System")
    logger.info("=" * 60)

    # ── Backend Server ──────────────────────────────────────────
    server = ServerLauncher()
    server.start()

    # ── Database ───────────────────────────────────────────────
    try:
        db_manager = DatabaseManager()
        db_manager.initialize()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        sys.exit(1)

    # ── Qt application ─────────────────────────────────────────
    app = QApplication(sys.argv)
    app.setApplicationName("Costume Rental System")
    app.setOrganizationName("Costume Rental")

    # ── Load bundled fonts ─────────────────────────────────────
    fonts_dir = os.path.join(os.path.dirname(__file__), "ui", "resources", "fonts")
    if os.path.isdir(fonts_dir):
        for font_file in glob.glob(os.path.join(fonts_dir, "*.ttf")):
            font_id = QFontDatabase.addApplicationFont(font_file)
            if font_id >= 0:
                families = QFontDatabase.applicationFontFamilies(font_id)
                logger.info(
                    f"✅ Loaded font: {os.path.basename(font_file)} -> {families}"
                )
            else:
                logger.warning(f"⚠️ Failed to load font: {font_file}")

    # ── Force light mode ───────────────────────────────────────
    app.setStyle("Fusion")
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(255, 255, 255))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(0, 0, 0))
    palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(245, 245, 245))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 255))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(0, 0, 0))
    palette.setColor(QPalette.ColorRole.Text, QColor(0, 0, 0))
    palette.setColor(QPalette.ColorRole.Button, QColor(240, 240, 240))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(0, 0, 0))
    palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 0, 0))
    palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
    app.setPalette(palette)

    # ── Stylesheet ─────────────────────────────────────────────
    qss_path = os.path.join(os.path.dirname(__file__), "ui", "resources", "style.qss")
    if os.path.exists(qss_path):
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
        logger.info("✅ Custom stylesheet loaded")
    else:
        logger.warning(f"⚠️ Stylesheet not found at {qss_path}")
        app.setStyleSheet('* { font-family: "Segoe UI", Arial, sans-serif; }')

    # ── Step 1: First-run check ────────────────────────────────
    def _create_owner(owner_data: dict):
        """Handle owner account creation from first-run wizard"""
        # The first-run wizard sends full_name, role, auth_mode, auth_value
        success = add_user(
            {
                "full_name": owner_data["full_name"],
                "role": "owner",
                "username": owner_data["full_name"].split()[0].lower(),
                "password": owner_data.get("auth_value", "admin123"),
            }
        )
        if success:
            logger.info(f"Owner account created: {owner_data['full_name']}")
        else:
            logger.error(f"Failed to create owner account: {owner_data['full_name']}")

    users = get_users()
    if not users:
        logger.info("No users found — launching first-run wizard")
        wizard = FirstRunSingleForm()
        wizard.finished_setup.connect(_create_owner)
        result = wizard.exec()
        if result == 0:
            logger.info("First-run wizard cancelled — exiting")
            sys.exit(0)
        logger.info("First-run wizard completed")

    # ── Step 2: Show login, then main window ───────────────────
    login = LoginScreen()
    main_window = MainWindow()

    def _on_login(user: dict):
        Session.login(user)
        logger.info(f"✅ Logged in: {user['full_name']} ({user['role']})")
        login.hide()
        main_window.on_session_started()
        main_window.showMaximized()
        logger.info("✅ Main window displayed")

    def _on_logout():
        Session.logout()
        logger.info("🚪 User logged out")
        main_window.hide()
        login.reset()
        login.showMaximized()
        logger.info("🔐 Login screen displayed")

    login.login_success.connect(_on_login)
    main_window.logout_requested.connect(_on_logout)

    login.showMaximized()
    logger.info("🔐 Login screen displayed")
    logger.info("🚀 Application is running...")

    exit_code = app.exec()
    logger.info(f"Application exited with code: {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
