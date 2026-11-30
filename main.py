import os
import urllib.request
import json
import time

# === БЕРЕМ КЛЮЧИ ИЗ ПЕРЕМЕННЫХ ОКРУЖЕНИЯ RENDER ===
# На Render в разделе Environment Variables должны быть созданы:
# TP_TOKEN (от Travelpayouts), TG_TOKEN (от Telegram), TG_CHAT_ID (число)
TP_TOKEN = os.environ.get("TP_TOKEN")
TG_TOKEN = os.environ.get("TG_TOKEN")
TG_CHAT_ID = os.environ.get("TG_CHAT_ID")

# Проверка: если переменные не заданы (например, запускаем локально без настроек), бот выдаст ошибку
if not TP_TOKEN or not TG_TOKEN or not TG_CHAT_ID:
    print("❌ ОШИБКА: Не заданы переменные окружения (TP_TOKEN, TG_TOKEN, TG_CHAT_ID).")
    print("Проверьте настройки Environment Variables на Render.")
    time.sleep(10)
    exit()

# Направления: (Откуда, Куда, Максимальная цена за 1 чел. в одну сторону)
ROUTES = [
    ("MOW", "IST", 17000),  # Москва -> Стамбул
    ("LED", "IST", 17000),  # Питер -> Стамбул
    ("MOW", "MCT", 17000),  # Москва -> Маскат
    ("LED", "MCT", 17000),  # Питер -> Маскат
    ("MOW", "CAS", 30000),  # Москва -> Касабланка
    ("LED", "CAS", 30000),  # Питер -> Касабланка
]

# Ищем вылеты на 2 января 2027 (захватываем 3 января на случай сдвига)
TARGET_START = "2027-01-02"
TARGET_END = "2027-01-03" 

def send_telegram(text):
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    data = json.dumps({"chat_id": TG_CHAT_ID, "text": text}).encode('utf-8')
    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            pass
    except Exception as e:
        print("Ошибка отправки в ТГ:", e)

def check_prices():
    print(f"Ищу билеты на {TARGET_START}...")
    
    for origin, dest, max_price in ROUTES:
        url = f"https://api.travelpayouts.com/v1/prices/cheap?origin={origin}&destination={dest}&token={TP_TOKEN}"
        req = urllib.request.Request(url)
        
        try:
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode())
                
                if data.get("success") and data.get("data"):
                    for dest_code, entries in data["data"].items():
                        for key, entry in entries.items():
                            price = entry.get("price")
                            depart = entry.get("departure_at", "")[:10]
                            
                            # Проверяем дату (2 января) и цену
                            if price and price <= max_price and TARGET_START <= depart <= TARGET_END:
                                # Ссылка на Aviasales: Туда 2 января, Обратно 6 января, 2 пассажира
                                buy_link = f"https://www.aviasales.ru/?params={origin}0201{dest}06012"
                                
                                msg = (f"🔥 НАЙДЕН БИЛЕТ В ОДНУ СТОРОНУ!\n"
                                       f"Маршрут: {origin} -> {dest}\n"
                                       f"Цена: {price} руб. (за 1 чел.)\n"
                                       f"Дата вылета: {depart}\n\n"
                                       f"👉 Проверить билеты туда-обратно на двоих:\n{buy_link}")
                                
                                print("  ✅ НАШЕЛ:", msg.replace('\n', ' '))
                                send_telegram(msg)
        except Exception as e:
            print(f"  ⚠️ Ошибка запроса {dest}: {e}")
            
    print("Проверка завершена. Сплю 1 час...")

# Этот блок заставляет скрипт работать бесконечно
if __name__ == "__main__":
    print("Бот запущен в фоновом режиме.")
    while True:
        check_prices()
        time.sleep(3600)  # 3600 секунд = 1 час
