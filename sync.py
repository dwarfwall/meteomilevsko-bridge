python
import os
import requests

# Načtení klíčů z GitHub Secrets
APP_KEY = os.environ["ECOWITT_APP_KEY"]
API_KEY = os.environ["ECOWITT_API_KEY"]
MAC = os.environ["ECOWITT_MAC"]
WC_WID = os.environ["WC_WID"]
WC_KEY = os.environ["WC_KEY"]

# 1. Stažení aktuálních dat z Ecowitt API v3
ecowitt_url = (
    f"https://ecowitt.net"
    f"?application_key={APP_KEY}&api_key={API_KEY}&mac={MAC}&call_back=all"
)

resp = requests.get(ecowitt_url).json()
if resp.get("code") != 0:
    print("Chyba při stahování z Ecowitt:", resp)
    exit(1)

data = resp.get("data", {})

# Funkce pro bezpečné přečtení hodnoty z Ecowitt JSONu
def get_val(section, key):
    try:
        return float(data[section][key]["value"])
    except (KeyError, TypeError, ValueError):
        return None

# Příprava parametrů pro Weathercloud API (hodnoty se násobí 10 dle specifikace WC)
wc_params = {
    "wid": WC_WID,
    "key": WC_KEY,
    "ver": "1.0",
    "type": "201"
}

# Základní venkovní čidla (převod z °F na °C, z inHg na hPa atd., pokud API vrátí imperiální jednotky)
# Ecowitt v3 vrací standardně imperiální jednotky (°F, mph, inHg, in):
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

# Doplňková čidla: Kvalita ovzduší (PM2.5) a Vlhkost půdy
pm25 = get_val("pm25_ch1", "pm25")
if pm25 is not None:
    wc_params["pm25"] = round(pm25 * 10)

soil_1 = get_val("soil_ch1", "soilmoisture")
if soil_1 is not None:
    wc_params["soilmoist"] = round(soil_1)

# 2. Odeslání dat na Weathercloud
wc_url = "https://weathercloud.net"
wc_resp = requests.get(wc_url, params=wc_params)
print("Odeslané parametry:", wc_params)
print("Odpověď Weathercloud:", wc_resp.status_code, wc_resp.text)
