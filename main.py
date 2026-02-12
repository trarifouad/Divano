"""
Costume Rental System - Main Entry Point
"""
import sys
import os
from PyQt6.QtWidgets import QApplication
from dotenv import load_dotenv

from database.db_manager import DatabaseManager
from ui.main_window import MainWindow
from utils.logger import setup_logger


def main():
    """Application entry point"""
    # Load environment variables
    load_dotenv()
    
    # Setup logging
    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("Starting Costume Rental System")
    logger.info("=" * 60)
    
    # Initialize database
    try:
        db_manager = DatabaseManager()
        db_manager.initialize()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        sys.exit(1)
    
    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("Costume Rental System")
    app.setOrganizationName("Costume Rental")
    
    # Set global font
    # Load QSS stylesheet
    qss_path = os.path.join(os.path.dirname(__file__), "ui", "resources", "style.qss")
    if os.path.exists(qss_path):
        with open(qss_path, "r") as f:
            app.setStyleSheet(f.read())
    else:
        logger.warning(f"⚠️ Stylesheet not found at {qss_path}")
        # Fallback font setting
        app.setStyleSheet("""
            * {
                font-family: "Segoe UI", "Noto Color Emoji", Arial, sans-serif;
            }
        """)
    
    # Create and show main window
    try:
        main_window = MainWindow()
        main_window.show()
        logger.info("✅ Main window displayed")
        logger.info("🚀 Application is running...")
    except Exception as e:
        logger.error(f"❌ Failed to create main window: {e}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)
    
    # Run application
    exit_code = app.exec()
    logger.info(f"Application exited with code: {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()