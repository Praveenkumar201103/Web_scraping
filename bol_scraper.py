import time
import random
import json
import urllib.request
import pandas as pd
from playwright.sync_api import sync_playwright
from deep_translator import GoogleTranslator

URLS = [
    "https://www.bol.com/nl/nl/p/p/9300000173172033/",
    "https://www.bol.com/nl/nl/p/philips-3000-serie-airfryer-7-2l-na341-00/9300000186182184/",
    "https://www.bol.com/nl/nl/p/philips-5000-series-dual-basket-airfryer-na551-00-stoomfunctie-dubbele-mand-9l-tot-6-personen/9300000193078812/",
    "https://www.bol.com/nl/nl/p/philips-1000-series-na130-00-airfryer-1000-serie-6-2-liter/9300000177050952/",
    "https://www.bol.com/nl/nl/p/philips-oneup-elektrische-dweil-5000-series-xv5113-01-dweilsysteem-vloerreiniger/9300000199000097/",
    "https://www.bol.com/nl/nl/p/philips-powerpro-compact-fc9331-09-stofzuiger-zonder-zak/9200000084475208/",
    "https://www.bol.com/nl/nl/p/philips-3000-series-compacte-en-opvouwbare-handstomer/9300000114223182/",
    "https://www.bol.com/nl/nl/p/philips-l-or-barista-sublime-lm9012-20-koffiecupmachine-grijs/9300000071082408/",
    "https://www.bol.com/nl/nl/p/philips-2200-serie-ep2220-10-espressomachine-zwart/9200000106983899/",
    "https://www.bol.com/nl/nl/p/philips-5400-series-ep5447-90-volautomatische-espressomachines/9300000006026349/",
    "https://www.bol.com/nl/nl/p/philips-baristina-bar300-60-espressomachine-koffiemachine-met-bonen-zwart/9300000186181869/",
    "https://www.bol.com/nl/nl/p/philips-aquatrio-9000-serie-xw9383-01-steelstofzuiger-dweil/9300000126637130/",
]

SPEC_HEADINGS = {
    "technische specificaties", "ontwerp en afwerking", "productspecificaties",
    "specificaties", "kenmerken", "technische gegevens", "afmetingen",
    "accessoires & extra functies", "energie", "geluid", "verpakking",
}

def open_spec_dropdown(page):
    try:
        page.locator("text=Toon meer").first.click(timeout=5000)
        print("  >>> Clicked 'Toon meer'")
        page.wait_for_timeout(3000)
    except:
        print(" >>> Could not click 'Toon meer'")

def extract_specs(page):
    rows = []
    try:
        text = page.inner_text("body")
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        current_subtitle = None
        in_spec_section = False
        for line in lines:
            if line.lower().strip("•· ") in SPEC_HEADINGS:
                current_subtitle = line.strip("•· ")
                in_spec_section = True
                continue
            if in_spec_section and len(line) > 150 and ":" not in line:
                in_spec_section = False
                continue
            if in_spec_section and ":" in line:
                parts = line.split(":", 1)
                spec = parts[0].strip("•· ").strip()
                value = parts[1].strip()
                if spec and value and len(spec) < 80:
                    rows.append({"Subtitle": current_subtitle, "Specification": spec, "Value": value})
    except Exception as e:
        print(f"  >>> Extraction failed: {e}")
    return rows

def scrape_all(urls):
    data = []
    ws_url = json.loads(urllib.request.urlopen("http://127.0.0.1:9222/json/version").read())["webSocketDebuggerUrl"]
    print(f">>> Connected to Chrome")

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(ws_url)
        context = browser.contexts[0]
        page = context.new_page()

        for i, url in enumerate(urls, 1):
            print(f"[{i}] Fetching...")
            try:
                page.evaluate(f"window.location.href = '{url}'")
                page.wait_for_load_state("domcontentloaded", timeout=60000)
                time.sleep(random.uniform(4, 7))

                name = page.locator("h1").first.inner_text().strip()
                open_spec_dropdown(page)  #call_function

                specs = extract_specs(page)   #call_function
                print(f"  > {name} — {len(specs)} specs")

                for row in specs:
                    data.append({"Product": name, "Subtitle": row["Subtitle"],
                                 "Specification": row["Specification"], "Value": row["Value"]})
            except Exception as e:
                print(f"  >> Error: {e}")

            time.sleep(random.uniform(3, 6))

        page.close()
    return data

def translate_df(df):
    translator = GoogleTranslator(source="nl", target="en")
    def safe(x):
        try:
            return translator.translate(x) if x else x
        except:
            return x
    for col in df.columns:
        df[col] = df[col].apply(safe)
    return df

if __name__ == "__main__":      #main__function
    rows = scrape_all(URLS)     #call_function
    if not rows:
        print("No data ❌")
    else:
        df = pd.DataFrame(rows, columns=["Product", "Subtitle", "Specification", "Value"])
        df = translate_df(df)
        df.to_excel("output.xlsx", index=False)
        print("Done! Saved to output.xlsx")