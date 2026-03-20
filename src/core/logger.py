import logging
import sys
from decouple import config

LOG_LEVEL = config("LOG_LEVEL", default="INFO").upper()

def setup_logging():

    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL, logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout)
        ],
        force=True                                                         
    )

def get_logger(name: str):

    return logging.getLogger(name)
