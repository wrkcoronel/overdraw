import os
import sys

PROJECT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def resource_path(*parts):
    return os.path.join(getattr(sys, "_MEIPASS", PROJECT), "assets", *parts)
