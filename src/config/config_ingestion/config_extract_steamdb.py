SELENIUM = {
    "executor": "http://selenium:4444/wd/hub",
    "options": [
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-notifications",
        "--disable-extensions"
    ],
    "base_url":"https://steamdb.info/charts/",
    "dropdown_value":"250",
    "path_appid":"//table//tbody//tr[@data-appid]",
    "path_current_views":"//table//tbody//tr//td[@data-sort][1]",
    "path_name_games":"//table//tbody//tr//td//a[@class = 'b']"
}