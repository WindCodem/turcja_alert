import os
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# --- Wczytanie danych z .env ---
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# --- Funkcja wysyłająca wiadomość na Telegram ---
def wyslij_telegram(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": msg}
    try:
        r = requests.post(url, data=payload, timeout=10)
        r.raise_for_status()
    except Exception as e:
        print(f"❌ Błąd przy wysyłaniu do Telegrama: {e}")

# --- Funkcja, która pobiera oferty ---
def sprawdz_oferty():
    URL = "https://r.pl/turcja?wyzywienia=all-inclusive&cena.do=2300&typTransportu=AIR&standardHotelu=10"
    try:
        r = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        r.raise_for_status()  # jeśli HTTP != 200, rzuci wyjątek
    except Exception as e:
        print(f"❌ Błąd podczas pobierania: {e}")
        return []  # zwróć pustą listę, żeby bot się nie wysypał

    soup = BeautifulSoup(r.text, "html.parser")

    # Przykład: znajdź wszystkie kafelki ofert (musisz dopasować selektory)
    oferty = soup.select(".offer-box")  # <- dostosuj do HTML r.pl
    pasujace = []

    for oferta in oferty:
        tytul_el = oferta.select_one(".offer__title")  # <- dopasuj
        cena_el = oferta.select_one(".price")  # <- dopasuj
        if not tytul_el or not cena_el:
            continue
        tytul = tytul_el.get_text(strip=True)
        cena = cena_el.get_text(strip=True)
        pasujace.append(f"{tytul} - {cena}")

    return pasujace

# --- Główna funkcja ---
def main():
    oferty = sprawdz_oferty()
    if oferty:
        wyslij_telegram("🎉 Nowe oferty:\n" + "\n".join(oferty))
    else:
        print("Brak nowych ofert.")

# --- Uruchomienie w pętli co 30 minut ---
if __name__ == "__main__":
    while True:
        try:
            main()
        except Exception as e:
            print(f"❌ Błąd w pętli głównej: {e}")
        time.sleep(60*30)  # co 30 minut
