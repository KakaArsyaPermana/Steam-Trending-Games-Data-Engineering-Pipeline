import logging


def log_selenium(levelname: str, message: str):
    # log selenium
    logger_selenium = logging.getLogger('Selenium')

    # hanya buat handler jika belum ada
    if not logger_selenium.hasHandlers():
        console_handler_selenium = logging.StreamHandler()

        # formater
        formater_selenium = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(name)s -  %(message)s",
            datefmt="%A, %d %B %Y"
        )   

        # memasang formater ke handler
        console_handler_selenium.setFormatter(formater_selenium)

        # memasang handler ke logger
        logger_selenium.addHandler(console_handler_selenium)

        # set level supaya semua log muncul
        logger_selenium.setLevel(logging.DEBUG)

    # pilih level log sesuai parameter
    if levelname.upper() == "INFO":
        return logger_selenium.info(message)
    if levelname.upper() == "DEBUG":
        return logger_selenium.debug(message)
    if levelname.upper() == "ERROR":
        return logger_selenium.error(message)
    if levelname.upper() == "CRITICAL":
        return logger_selenium.critical(message)
    if levelname.upper() == "WARNING":
        return logger_selenium.warning(message)
    if levelname.upper() == "EXCEPTION":
        return logger_selenium.exception(message)

def log_minio(levelname: str, message: str):
    # logger khusus MinIO
    logger_minio = logging.getLogger('MinIO')

    # hanya buat handler jika belum ada
    if not logger_minio.hasHandlers():
        console_handler_minio = logging.StreamHandler()

        # formatter
        formatter_minio = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(name)s - %(message)s",
            datefmt="%A, %d %B %Y"
        )

        # pasang formatter ke handler
        console_handler_minio.setFormatter(formatter_minio)

        # pasang handler ke logger
        logger_minio.addHandler(console_handler_minio)

        # set level log
        logger_minio.setLevel(logging.DEBUG)

    # mapping level log
    levelname = levelname.upper()

    if levelname == "INFO":
        logger_minio.info(message)
    elif levelname == "DEBUG":
        logger_minio.debug(message)
    elif levelname == "ERROR":
        logger_minio.error(message)
    elif levelname == "CRITICAL":
        logger_minio.critical(message)
    elif levelname == "WARNING":
        logger_minio.warning(message)
    elif levelname == "EXCEPTION":
        logger_minio.exception(message)