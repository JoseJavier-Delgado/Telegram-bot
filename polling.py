import time
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

from config import TELEGRAM_TOKEN

URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"


def codigo_a_texto(codigo):
    codigos = {
        0: "Despejado ☀️", 1: "Mayormente despejado 🌤️",
        2: "Parcialmente nublado ⛅", 3: "Nublado ☁️",
        45: "Niebla 🌫️", 48: "Niebla con escarcha 🌫️",
        51: "Llovizna ligera 🌦️", 53: "Llovizna moderada 🌧️",
        55: "Llovizna intensa 🌧️", 61: "Lluvia ligera 🌦️",
        63: "Lluvia moderada 🌧️", 65: "Lluvia intensa 🌧️",
        71: "Nieve ligera ❄️", 73: "Nieve moderada ❄️",
        75: "Nieve intensa ❄️", 80: "Chubascos ligeros 🌦️",
        81: "Chubascos moderados 🌧️", 82: "Chubascos intensos ⛈️",
        95: "Tormenta ligera ⛈️", 96: "Tormenta con granizo ⛈️",
        99: "Tormenta intensa ⛈️",
    }
    return codigos.get(codigo, f"Código {codigo}")


def obtener_clima(ciudad="La Habana"):
    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": ciudad, "count": 1, "language": "es"},
            timeout=10,
        ).json()

        if not geo.get("results"):
            return "❌ Ciudad no encontrada"

        lat = geo["results"][0]["latitude"]
        lon = geo["results"][0]["longitude"]
        nombre = geo["results"][0]["name"]

        clima = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat, "longitude": lon, "timezone": "auto",
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,"
                           "precipitation,weather_code,wind_speed_10m,is_day",
            },
            timeout=10,
        ).json()["current"]

        estado = codigo_a_texto(clima["weather_code"])
        momento = "🌞 Día" if clima["is_day"] == 1 else "🌙 Noche"

        return (
            f"🌤️ *CLIMA EN {nombre.upper()}*\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"🌡️ Temp: {clima['temperature_2m']}°C\n"
            f"🤔 Sensación: {clima['apparent_temperature']}°C\n"
            f"💧 Humedad: {clima['relative_humidity_2m']}%\n"
            f"🌧️ Precipitación: {clima['precipitation']} mm\n"
            f"☁️ Estado: {estado}\n"
            f"🌬️ Viento: {clima['wind_speed_10m']} km/h\n"
            f"🕒 {momento}"
        )
    except Exception as e:
        return f"⚠️ Error: {e}"


def responder(texto):
    if texto == "/start":
        return "Hola 👋 Usa /help para ver los comandos."
    elif texto == "/hora":
        ahora = datetime.now(ZoneInfo("America/Havana"))
        return f"🕒 La Habana: {ahora.strftime('%H:%M:%S')}"
    elif texto == "/clima":
        return obtener_clima()
    elif texto == "/help":
        return (
            "🤖 *BOT DE PRUEBAS*\n\n"
            "👋 /start → Bienvenida\n"
            "🕒 /hora  → Hora en La Habana\n"
            "🌤️ /clima → Clima actual\n"
            "❓ /help  → Esta lista"
        )
    else:
        return "Comando no reconocido. Usa /help"


def enviar(chat_id, texto):
    try:
        r = requests.post(
            f"{URL}/sendMessage",
            json={"chat_id": chat_id, "text": texto, "parse_mode": "Markdown"},
            timeout=10,
        )
        if r.status_code != 200:
            print(f"❌ Error al enviar: {r.text}")
    except Exception as e:
        print(f"❌ Error de red: {e}")


def main():
    print("🤖 Bot iniciado en modo polling. Ctrl+C para parar.")

    # Borrar webhook si lo hubiera (si no, getUpdates sale vacío)
    requests.get(f"{URL}/deleteWebhook", timeout=10)

    offset = None
    while True:
        try:
            params = {"timeout": 30}
            if offset:
                params["offset"] = offset

            r = requests.get(f"{URL}/getUpdates", params=params, timeout=40)
            data = r.json()

            for upd in data.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message")
                if not msg:
                    continue

                chat_id = msg["chat"]["id"]
                texto = msg.get("text", "").strip()
                nombre = msg["chat"].get("first_name", "?")

                if not texto:
                    continue

                print(f"📩 {nombre} ({chat_id}): {texto}")
                enviar(chat_id, responder(texto))

        except KeyboardInterrupt:
            print("\n👋 Bot detenido.")
            break
        except Exception as e:
            print(f"⚠️ Error en el bucle: {e}")
            time.sleep(5)   # esperar antes de reintentar


if __name__ == "__main__":
    main()