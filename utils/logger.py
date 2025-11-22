import logging
from datetime import datetime
from pathlib import Path
from config.config import LOGS_DIR, LOG_CONFIG

class ASRLogger:
    """Centralized logging for ASR system"""
    
    def __init__(self, name="ASR"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, LOG_CONFIG['level']))
        
        # Avoid duplicate handlers
        if not self.logger.handlers:
            # File handler
            log_file = LOGS_DIR / f"asr_{datetime.now().strftime('%Y%m%d')}.log"
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)
            
            # Console handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            
            # Formatter
            formatter = logging.Formatter(LOG_CONFIG['format'])
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def info(self, message):
        self.logger.info(message)
    
    def warning(self, message):
        self.logger.warning(message)
    
    def error(self, message):
        self.logger.error(message)
    
    def debug(self, message):
        self.logger.debug(message)
    
    def critical(self, message):
        self.logger.critical(message)

# Create default logger instance
logger = ASRLogger()

if __name__ == "__main__":
    print(" Testing Logger...")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    print(" Logger test complete!")