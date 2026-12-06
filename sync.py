import os
import requests

APP_KEY = os.environ["ECOWITT_APP_KEY"].strip()
API_KEY = os.environ["ECOWITT_API_KEY"].strip()
MAC = os.environ["ECOWITT_MAC"].strip()
WC_WID = os.environ["WC_WID"].strip()
WC_KEY = os.environ["WC_KEY"].strip()

# 1. Stažení aktuálních dat z Ecowitt API v3
ecowitt_base = "https://api." + "ecowitt.net/api/v3/device/real_time"
ecowitt_url = (
    f"{ecowitt_base}"
    f"?application_key={APP_KEY}&api_key={API_KEY}&mac={MAC}&call_back=all"
)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

resp = requests.get(ecowitt_url, headers=headers).json()
if resp.get("code") != 0:
    print("Chyba z Ecowitt API:", resp)
    exit(1)

data = resp.get("data", {})

def get_val(section, key):
    try:
        return float(data[section][key]["value"])
    except (KeyError, TypeError, ValueError):
        return None

wc_params = {
    "wid": WC_WID,
    "key": WC_KEY,
    "ver": "1.0",
    "type": "201"
}

# Povinná základní čidla (převod z imperiálních jednotek Ecowitt na metrické WC)
temp_f = get_val("outdoor", "temperature")
if temp_f is not None:
    wc_params["temp"] = round(((temp_f - 32) * 5.0 / 9.0) * 10)

tempin_f = get_val("indoor", "temperature")
if tempin_f is not None:
    wc_params["tempin"] = round(((tempin_f - 32) * 5.0 / 9.0) * 10)

hum = get_val("outdoor", "humidity")
if hum is not None:
    wc_params["hum"] = round(hum)

humin = get_val("indoor", "humidity")
if humin is not None:
    wc_params["humin"] = round(humin)

barom_in = get_val("pressure", "relative")
if barom_in is not None:
    wc_params["bar"] = round((barom_in * 33.86389) * 10)

# Vítr (mph -> m/s * 10)
wind_mph = get_val("wind", "wind_speed")
if wind_mph is not None:
    wc_params["wspd"] = round((wind_mph * 0.44704) * 10)

gust_mph = get_val("wind", "wind_gust")
if gust_mph is not None:
    wc_params["wspdhi"] = round((gust_mph * 0.44704) * 10)

wdir = get_val("wind", "wind_direction")
if wdir is not None:
    wc_params["wdir"] = round(wdir)

# Srážky (in -> mm * 10)
rain_day = get_val("rainfall", "daily")
if rain_day is not None:
    wc_params["rain"] = round((rain_day * 25.4) * 10)

rain_rate = get_val("rainfall", "rain_rate")
if rain_rate is not None:
    wc_params["rainrate"] = round((rain_rate * 25.4) * 10)

# Slunce a UV
solar = get_val("solar_and_uvi", "solar")
if solar is not None:
    wc_params["solarrad"] = round(solar * 10)

uvi = get_val("solar_and_uvi", "uvi")
if uvi is not None:
    wc_params["uvi"] = round(uvi * 10)

# Vlhkost půdy (aby se nepřepsala prázdnou hodnotou)
soil_1 = get_val("soil_ch1", "soilmoisture")
if soil_1 is not None:
    wc_params["soilmoist"] = round(soil_1)

# Doplnění rosného bodu a pocitové teploty z Ecowitt (pokud jsou dostupné)
dew_f = get_val("outdoor", "dew_point")
if dew_f is not None:
    wc_params["dew"] = round(((dew_f - 32) * 5.0 / 9.0) * 10)

feels_f = get_val("outdoor", "feels_like")
if feels_f is not None:
    wc_params["chill"] = round(((feels_f - 32) * 5.0 / 9.0) * 10)
    wc_params["heat"] = round(((feels_f - 32) * 5.0 / 9.0) * 10)

# Vlhkost půdy (kanál 1)
soil_1 = get_val("soil_ch1", "soilmoisture")
if soil_1 is not None:
    wc_params["soilmoist"] = round(soil_1)
    wc_params["soilmoist01"] = round(soil_1)

# Kvalita ovzduší: PM2.5 + AQI
pm25 = get_val("pm25_ch1", "pm25")
if pm25 is not None:
    wc_params["pm25"] = round(pm25)

aqi = get_val("pm25_ch1", "real_time_aqi")
if aqi is not None:
    wc_params["aqi"] = round(aqi)

# Ovlhčení listů (Weathercloud vyžaduje číslovaný kanál leafwet01)
leaf_1 = get_val("leaf_ch1", "leaf_wetness")
if leaf_1 is not None:
    wc_params["leafwet"] = round(leaf_1)
    wc_params["leafwet01"] = round(leaf_1)

# 2. Odeslání dat na Weathercloud
wc_url = "https://api." + "weathercloud.net/v01/set"
wc_resp = requests.get(wc_url, params=wc_params, headers=headers)
print("Odeslané parametry:", wc_params)
print("Odpověď Weathercloud:", wc_resp.status_code, wc_resp.text)
