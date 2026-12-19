"""Day 18 reusable logging and validation helpers."""

import logging


def configure_logger(name="data_pipeline", log_file=None):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    stream = logging.StreamHandler()
    stream.setFormatter(formatter)
    logger.addHandler(stream)
    if log_file:
        handler = logging.FileHandler(log_file, encoding="utf-8")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


def validate_quantity(value):
    try:
        quantity = int(value)
    except (TypeError, ValueError):
        return False, "quantity_must_be_an_integer"
    if quantity <= 0:
        return False, "quantity_must_be_positive"
    return True, "valid"


def count_duplicate_ids(order_ids):
    seen = set()
    duplicates = []
    for order_id in order_ids:
        if order_id in seen:
            duplicates.append(order_id)
        else:
            seen.add(order_id)
    return len(seen), duplicates
