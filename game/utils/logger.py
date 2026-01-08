"""
Oyun için merkezi logging sistemi
"""
import sys
import logging
from logging.handlers import RotatingFileHandler


class GameLogger:
    """Oyun için merkezi logging sistemi"""
    _logger = None
    _initialized = False
    
    @classmethod
    def setup(cls, log_level=logging.INFO, log_file='game.log', console_output=True):
        """Logging sistemini yapılandırır
        
        Args:
            log_level: Log seviyesi (DEBUG, INFO, WARNING, ERROR)
            log_file: Log dosyası yolu
            console_output: Konsola da yazdırılsın mı
        """
        if cls._initialized:
            return cls._logger
        
        logger = logging.getLogger('HandGestureGame')
        logger.setLevel(log_level)
        logger.handlers.clear()
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        if log_file:
            try:
                file_handler = RotatingFileHandler(
                    log_file,
                    maxBytes=5*1024*1024,
                    backupCount=3,
                    encoding='utf-8'
                )
                file_handler.setLevel(log_level)
                file_handler.setFormatter(formatter)
                logger.addHandler(file_handler)
            except (IOError, OSError) as e:
                print(f"⚠️  Log dosyası oluşturulamadı: {e}")
        
        if console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(log_level)
            console_formatter = logging.Formatter('%(levelname)s - %(message)s')
            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)
        
        cls._logger = logger
        cls._initialized = True
        return logger
    
    @classmethod
    def get_logger(cls):
        """Logger instance'ını döndürür"""
        if not cls._initialized:
            cls.setup()
        return cls._logger


logger = GameLogger.setup(log_level=logging.INFO, log_file='game.log', console_output=True)

