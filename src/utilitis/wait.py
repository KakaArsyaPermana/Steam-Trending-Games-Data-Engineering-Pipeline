import time
import requests
from src.config.config_ingestion.config_log import log_selenium

def wait_for_selenium():
    attemps = 1
    while attemps < 4:
        try:
            log_selenium('info','Attempt {attempts}/3 - Checking Selenium service availability')
            response = requests.get('http://selenium:4444/ui')
            if response.status_code == 200:
                log_selenium('info','Selenium service is ready')
                break
            else:
                log_selenium('warning','Selenium service not ready yet')
                log_selenium('info','Waiting 5 seconds before retry...')
                time.sleep(5) 
                attemps += 1       
        except requests.exceptions.RequestException as e:
            log_selenium('info','Selenium service unreachable: {e}')
            log_selenium('info','Waiting 5 seconds before retry..')
            time.sleep(5)
            attemps += 1

    if attemps == 4:
        log_selenium('critical','Selenium failed to become ready after maximum retries')
        return False