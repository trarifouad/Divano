"""
Costume Rental System - Main Entry Point
"""
import sys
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
    logger.info("Starting Costume Rental System...")
    
    # Initialize database
    db_manager = DatabaseManager()
    db_manager.initialize()
    
    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("Costume Rental System")
    
    # Create and show main window
    main_window = MainWindow()
    main_window.show()
    
    # Run application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
