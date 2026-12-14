import requests
import xml.etree.ElementTree as ET

URL = "http://www2.stm.info/1997/alertesmetro/esm.xml"

def fetch_metro_status():
    try:
        response = requests.get(URL, timeout=10)
        response.raise_for_status()
    except Exception as e:
        print("Failed to fetch STM data:", e)
        return

    # Parse XML
    root = ET.fromstring(response.content)

    print("\n🚇 Montreal STM Metro Status\n" + "-" * 40)

    # Each "ligne" = metro line
    for line in root.findall(".//ligne"):
        name = line.findtext("nom") or "Unknown line"
        status = line.findtext("etat") or "Unknown status"
        message = line.findtext("message") or ""

        print(f"\n{name}")
        print(f"Status: {status}")

        if message.strip():
            print(f"Info: {message.strip()}")

if __name__ == "__main__":
    fetch_metro_status()