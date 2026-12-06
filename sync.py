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
print("Dostupné sekce čidel:", list(data.keys()))

# Vypíše přesný obsah sekcí pro ovzduší a listy (pro kontrolu)
for k, v in data.items():
    if "pm25" in k or "leaf" in k:
        print(f"Detail {k}:", v)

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

# Kvalita ovzduší PM2.5 CH1 (hodnota i AQI index)
pm25 = get_val("pm25_ch1", "pm25")
if pm25 is not None:
    wc_params["pm25"] = round(pm25 * 10)

aqi = get_val("pm25_ch1", "real_time_aqi")
if aqi is not None:
    wc_params["aqi"] = round(aqi)

# Ovlhčení listů (zkontroluje kanály 1 až 4)
for ch in range(1, 5):
    leaf = get_val(f"leaf_ch{ch}", "leaf_wetness")
    if leaf is not None:
        wc_params["leafwet"] = round(leaf)
        break

# 2. Odeslání dat na Weathercloud
wc_url = "https://api." + "weathercloud.net/set"
wc_resp = requests.get(wc_url, params=wc_params, headers=headers)
print("Odeslané parametry:", wc_params)
print("Odpověď Weathercloud:", wc_resp.status_code, wc_resp.text)
