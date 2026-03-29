"""
=============================================================================
FILE 2.5: Logging Module
=============================================================================

BUILD ORDER: Implement this AFTER eviction.py, BEFORE server.py.

WHAT IS THIS?
    A reusable logging module. Every service (cache node, router) will
    import this to write structured log messages to .txt files in logs/.

WHY DO WE NEED LOGGING?
    print() statements disappear when the terminal closes. In production,
    you need a PERMANENT RECORD of what happened — when a key was set,
    when a node went down, when an error occurred. Logs are your black box.

    Imagine your cache crashes at 3 AM. Without logs, you have NO idea
    what happened. With logs, you open logs/cache-node.txt and see:
        "2026-03-29 02:59:58 | WARNING | cache-node | Cache is 95% full"
        "2026-03-29 03:00:01 | ERROR   | cache-node | Failed to evict: no keys"
    Now you know exactly what went wrong.

WHAT IS Python's `logging` module?
    Python has a built-in logging system. Instead of print("error!"), you
    write logger.error("error!"). The logging module handles:
    - WHERE to write (file, console, both)
    - WHAT FORMAT (timestamp, level, message)
    - WHAT LEVEL to show (DEBUG shows everything, ERROR shows only errors)

LOG LEVELS (from most to least verbose):
    DEBUG   → Detailed diagnostic info. "Checking if key user:42 is expired."
    INFO    → Normal operations. "Cache hit for key user:42."
    WARNING → Something unexpected but not broken. "Cache is 90% full."
    ERROR   → Something broke. "Failed to connect to node-2."

    In the FILE, we log everything (DEBUG and above).
    In the CONSOLE, we only show INFO and above (DEBUG is too noisy on screen).

DESIGN PATTERN: Factory Function
    We use a function get_logger(service_name) that CREATES and CONFIGURES
    a logger. This way, each file just calls get_logger("cache-node") and
    gets a ready-to-use logger. No setup code scattered everywhere.

    WHY "FACTORY"?
        A factory is a function that creates and returns objects.
        Instead of each file doing 10 lines of logging setup,
        they call one function. This is the "Don't Repeat Yourself" principle.

WHAT WOULD HAPPEN WITHOUT THIS MODULE?
    Every file would have its own logging setup code — different formats,
    different file paths, some writing to files, some not. A mess.
    Centralizing it here means ONE place to change if you want to
    modify the format, add log rotation, or switch to a logging service.

EXAMPLE OUTPUT (in logs/cache-node.txt):
    2026-03-29 10:30:00 | INFO     | cache-node | Server started on port 8001
    2026-03-29 10:30:05 | INFO     | cache-node | SET key=user:42 ttl=60
    2026-03-29 10:30:06 | DEBUG    | cache-node | Cache size: 12/50
    2026-03-29 10:30:10 | INFO     | cache-node | GET key=user:42 → hit
    2026-03-29 10:35:07 | WARNING  | cache-node | Cache is 90% full, eviction soon
    2026-03-29 10:35:08 | INFO     | cache-node | Evicted key=old-key (LRU)

BONUS CONCEPT (don't implement now, just know it exists):
    In production, you'd use "log rotation" — when a log file gets too big
    (e.g., 10MB), it's renamed to cache-node.txt.1, and a fresh file starts.
    Python has RotatingFileHandler for this. But for learning, simple append is fine.
=============================================================================
"""

import logging
import os


LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")


def get_logger(service_name: str) -> logging.Logger:
    """
    Create and return a configured logger for a service.

    Args:
        service_name: Name of the service (e.g., "cache-node", "cache-router").
                      This determines the log filename: logs/<service_name>.txt

    Returns:
        A configured logging.Logger instance, ready to use.

    USAGE (after you implement this):
        from logger import get_logger
        logger = get_logger("cache-node")

        logger.debug("Checking key expiry")      → only in file
        logger.info("Cache hit for user:42")      → file AND console
        logger.warning("Cache is 90% full")       → file AND console
        logger.error("Node-2 is unreachable!")     → file AND console
    """

    os.makedirs(LOG_DIR, exist_ok=True)
    logger = logging.getLogger(service_name)
    logger.setLevel(logging.DEBUG)
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt = "%Y-%m-%d %H:%M:%S"
    )

    # Create file handler, set level, set formatter
    log_file = os.path.join(LOG_DIR, f"{service_name}.txt")
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Create console handler, set level, set formatter
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Add handlers and return the logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger
    
