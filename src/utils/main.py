from src.utils import TargetURL
from src.utils import engine
from src.utils import url

import logging
import argparse

parser = argparse.ArgumentParser(description="Uptime-Check Engine")

logging.basicConfig(
    format = '%(threadName)s %(name)s %(levelname)s: %(message)s',
    level=logging.debug())