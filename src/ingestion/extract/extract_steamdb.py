from src.utilitis.wait import wait_for_selenium

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from src.config.config_extract_steamdb import SELENIUM
from src.config.config_log import log_selenium

from datetime import datetime
from zoneinfo import ZoneInfo


from src.Ingestion.load_datalake.load_steamdb_minio_raw import load_steamdb_minio

def extrcat_steamdb():

    # menunggu selenium ready
    wait_for_selenium()

    log_selenium('info','Memulai proses extract_steamdb')
    # option untuk selenium
    options = Options()
    for agr_option in SELENIUM["options"]:
        options.add_argument(agr_option)

    driver = webdriver.Remote(
        command_executor=SELENIUM['executor'],
        options=options
    )

    # load chrome url
    driver.get(SELENIUM['base_url'])
    log_selenium('info','Halaman berhasil dimuat')
    wait = WebDriverWait(driver, 10)

    # memilih dropdown value (25)
    try:
        dropdown = wait.until(
            EC.presence_of_element_located((By.CLASS_NAME, "dt-input"))
        )
        select = Select(dropdown)
        dropdown_value = SELENIUM["dropdown_value"]
        select.select_by_value(dropdown_value)
        log_selenium('info',f"dropdown berhasil diclick yaitu: {dropdown_value}")
    except Exception as e:
        log_selenium('warning',f"Dropdown tidak ditemukan: {e}")
        

    # scrap data
    try:
        wait.until(
            EC.presence_of_element_located((By.XPATH, '//table//tbody//tr'))
        )

        scrap_appid = driver.find_elements(By.XPATH, SELENIUM["path_appid"])
        scrap_current_player = driver.find_elements(By.XPATH, SELENIUM["path_current_views"])
        scrap_name_games = driver.find_elements(By.XPATH, SELENIUM["path_name_games"])

        log_selenium('info',"Elemen tabel berhasil ditemukan")

    except Exception as e:
        log_selenium('error',f"Gagal melakukan scraping tabel: {e}")
        driver.quit()
        return
   
    data_games = []
    data_app_id = []


    try:
        extracted_at = (
            datetime.now(ZoneInfo("Asia/Jakarta"))
            .replace(minute=0, second=0, microsecond=0)
            .strftime("%Y-%m-%d %H:%M:%S")
        )

        for player, name, appid in zip(scrap_current_player, scrap_name_games, scrap_appid):
            data_games.append({
                "player": player.text,
                "name": name.text,
                "app_id": appid.get_attribute("data-appid"),
                "extracted_at": extracted_at
            })

            data_app_id.append({
                "app_id": appid.get_attribute("data-appid")
            })


    except Exception as e:
        log_selenium('error',f"Kesalahan saat proses looping data: {e}")

    driver.quit()

    if data_games:
        log_selenium("debug",f"Data games berhasil diambil {data_games[:2]}")

    if data_app_id:
        log_selenium("debug", f"Data App ID berhasil diambil{data_app_id[:2]}")


    load_steamdb_minio(data_games,data_app_id)