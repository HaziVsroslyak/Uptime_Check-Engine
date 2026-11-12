from time import sleep

from .url import TargetURL

import http.client
import logging


logger = logging.getLogger(__name__)
def log_all_attempts_failed(target: TargetURL):
    logger.error(f"Не удалось подключиться к серверу {target.scheme}://{target.host}:{target.port}{target.path}")



def send_request(target, timeout=5):
    request_path = target.path
    if target.scheme == "http":
        logger.debug("Инициализация HTTP соединения...")
        conn = http.client.HTTPConnection(target.host, target.port, timeout=timeout)
    else:
        logger.debug("Инициализация HTTPS соединения...")
        conn = http.client.HTTPSConnection(target.host, target.port, timeout=timeout)

    try:
        logger.info("Посылаю запрос для проверки...,")
        conn.request("GET", url=request_path, headers={"User-Agent": "ResourceChecker/1.0"})
        response = conn.getresponse()
        logger.debug("Ответ получен. Извлекаю код статуса...")
        status_code = str(response.status)
        logger.info(f"Статус код: {status_code}")
        return status_code
    finally:
        logger.debug("Закрываю соединение..")
        conn.close()
        logger.debug("Соединение закрыто.")



def check_resource(target: TargetURL) -> bool:
    for attempt in range(1, 6):
        try:
            logger.info("Попытка %d: отправка запроса...", attempt)
            status_code = send_request(target)
        except OSError as err:
            logger.warning("Попытка %d не удалась (%s), повторное подключение..", attempt, err)
            if attempt < 5:
                sleep(3)
            continue
        if status_code == "200":
            logger.info(f"Сервер жив. Код ответа: {status_code}")
            return True
        else:
            logger.warning(f"Сервер отвечает кодом {status_code}, а не 200.")
        if attempt < 5:
            logger.warning("Ожидание 3 секунд перед попыткой №%d..", attempt + 1)
            sleep(3)
    else:
        log_all_attempts_failed(target)
        logger.error("Соединение не удалось. Фиксирую ошибку в логах..")
        return False
