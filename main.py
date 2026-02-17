"""
Costume Rental System - Main Entry Point
"""
import sys
import os
import glob
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor, QFontDatabase, QFont
from PyQt6.QtCore import Qt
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
    
    # ============================================================
    # LOAD BUNDLED FONTS
    # ============================================================
    fonts_dir = os.path.join(os.path.dirname(__file__), "ui", "resources", "fonts")
    if os.path.isdir(fonts_dir):
        for font_file in glob.glob(os.path.join(fonts_dir, "*.ttf")):
            font_id = QFontDatabase.addApplicationFont(font_file)
            if font_id >= 0:
                families = QFontDatabase.applicationFontFamilies(font_id)
                logger.info(f"✅ Loaded font: {os.path.basename(font_file)} -> {families}")
            else:
                logger.warning(f"⚠️ Failed to load font: {font_file}")
    
    # ============================================================
    # FORCE LIGHT MODE - Prevent system dark mode override
    # ============================================================
    app.setStyle("Fusion")  # Use Fusion style (consistent across platforms)
    
    # Set custom palette to force light mode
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
    
    # Load QSS stylesheet (this will now take precedence)
    qss_path = os.path.join(os.path.dirname(__file__), "ui", "resources", "style.qss")
    if os.path.exists(qss_path):
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
        logger.info("✅ Custom stylesheet loaded")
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
    exit_code = app.exec()
    logger.info(f"Application exited with code: {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()