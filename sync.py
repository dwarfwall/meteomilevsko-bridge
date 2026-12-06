import os
import requests

# Načtení a vyčištění klíčů od případných mezer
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

raw_resp = requests.get(ecowitt_url, headers=headers)
print("HTTP stav Ecowitt:", raw_resp.status_code)

try:
    resp = raw_resp.json()
except Exception:
    print("Ecowitt nevrátil JSON. Odpověď serveru:", raw_resp.text[:500])
    exit(1)

if resp.get("code") != 0:
    print("Chyba z Ecowitt API:", resp)
    exit(1)

data = resp.get("data", {})
print("Dostupné sekce čidel z Ecowitt:", list(data.keys()))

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

temp_f = get_val("outdoor", "temperature")
if temp_f is not None:
    temp_c = (temp_f - 32) * 5.0 / 9.0
    wc_params["temp"] = round(temp_c * 10)

hum = get_val("outdoor", "humidity")
if hum is not None:
    wc_params["hum"] = round(hum)

barom_in = get_val("pressure", "relative")
if barom_in is not None:
    barom_hpa = barom_in * 33.86389
    wc_params["bar"] = round(barom_hpa * 10)

pm25 = get_val("pm25_ch1", "pm25")
if pm25 is not None:
    wc_params["pm25"] = round(pm25 * 10)

soil_1 = get_val("soil_ch1", "soilmoisture")
if soil_1 is not None:
    wc_params["soilmoist"] = round(soil_1)

# 2. Odeslání dat na Weathercloud
wc_url = "https://api." + "weathercloud.net/set"
wc_resp = requests.get(wc_url, params=wc_params, headers=headers)
print("Odeslané parametry:", wc_params)
print("Odpověď Weathercloud:", wc_resp.status_code, wc_resp.text)
