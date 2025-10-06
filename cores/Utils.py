import logging
import os
import pickle
import sys
import time


def save_selenium_cookies(cookies, filename):
    pickle.dump(cookies, open(filename, 'wb'))


def load_selenium_cookies(filename):
    return pickle.load(open(filename, 'rb'))


def sleep(seconds):
    for remaining in range(seconds, 0, -1):
        sys.stdout.write("\r")
        sys.stdout.write("{:2d} seconds remaining.".format(remaining))
        sys.stdout.flush()
        time.sleep(1)
    sys.stdout.write("\r")
    sys.stdout.flush()


def append_to_file(content, filename):
    with open(filename, 'a', encoding="utf-8") as m_file:
        m_file.write(content + "\n")


def read_file(filename):
    if not os.path.exists(filename):
        return ''
    with open(filename, 'r', encoding="utf-8") as f:
        return f.read()


def read_file_lines(filename, erase=False):
    if not os.path.exists(filename):
        return ''
    with open(filename, 'r+' if erase else 'r', encoding="utf-8") as f:
        contents = f.read().splitlines()
        if erase:
            f.seek(0)
            f.truncate(0)
        return contents


def remove_file(filename):
    if os.path.exists(filename):
        os.remove(filename)


def divide_chunks(items, chunk_size):
    for i in range(0, len(items), chunk_size):
        yield items[i:i + chunk_size]


def exception_msg():
    exc_type, exc_value, exc_traceback = sys.exc_info()
    return f"Line:{exc_traceback.tb_lineno}|{str(exc_value)}"


def setup_logger(logger_name, log_file, level=logging.INFO):
    rootLogger = logging.getLogger(logger_name)
    formatter = logging.Formatter("%(asctime)s [%(levelname)-5.5s]  %(message)s")
    fileHandler = logging.FileHandler(log_file, mode='w')
    fileHandler.setFormatter(formatter)
    streamHandler = logging.StreamHandler()
    streamHandler.setFormatter(formatter)
    rootLogger.setLevel(level)
    rootLogger.addHandler(fileHandler)
    rootLogger.addHandler(streamHandler)
