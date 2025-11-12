import logging
from logging.handlers import TimedRotatingFileHandler
from pythonjsonlogger import jsonlogger
from src.configuration.settings import settings


_log_format = "%(asctime)s - (request_id)s - (session_id)s - [%(levelname)s] - %(name)s - {%(filename)s:%(" \
              "funcName)s:%(lineno)d} - %(message)s "

formatter = jsonlogger.JsonFormatter(_log_format)




def get_file_handler():
    handler = TimedRotatingFileHandler(
        settings.LOG_FILE_LOCATION + "app_log.log", when="midnight", backupCount=5
    )
    handler.setLevel(logging.DEBUG)
    handler.setFormatter(formatter)
    return handler


def get_stream_handler():
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.INFO)
    stream_handler.setFormatter(formatter)
    return stream_handler


def get_logger(name):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.addHandler(get_file_handler())
    logger.addHandler(get_stream_handler())
    return logger
