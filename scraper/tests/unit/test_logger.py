import logging
from src.utils.logger import setup_logger


def test_setup_logger_returns_logger():
    logger = setup_logger("test_logger")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "test_logger"


def test_setup_logger_info_level():
    logger = setup_logger("test_info")
    assert logger.level == logging.INFO


def test_setup_logger_adds_handler_once():
    logger_a = setup_logger("singleton")
    handler_count_before = len(logger_a.handlers)
    logger_b = setup_logger("singleton")
    assert len(logger_b.handlers) == handler_count_before
