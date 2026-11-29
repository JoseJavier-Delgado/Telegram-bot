from flask import Flask, request, jsonify
import requests
import json
from datetime import datetime
from zoneinfo import ZoneInfo

from config import TELEGRAM_TOKEN
TOKEN = TELEGRAM_TOKEN

def codigo_a_texto(codigo):
    """Convierte el código de clima de Open-Meteo a texto"""
    codigos = {
        0: "Despejado ☀️",
        1: "Mayormente despejado 🌤️",
        2: "Parcialmente nublado ⛅",
        3: "Nublado ☁️",
        45: "Niebla 🌫️",
        48: "Niebla con escarcha 🌫️",
        51: "Llovizna ligera 🌦️",
        53: "Llovizna moderada 🌧️",
        55: "Llovizna intensa 🌧️",
        61: "Lluvia ligera 🌦️",
        63: "Lluvia moderada 🌧️",
        65: "Lluvia intensa 🌧️",
        71: "Nieve ligera ❄️",
        73: "Nieve moderada ❄️",
        75: "Nieve intensa ❄️",
        80: "Chubascos ligeros 🌦️",
        81: "Chubascos moderados 🌧️",
        82: "Chubascos intensos ⛈️",
        95: "Tormenta eléctrica ligera ⛈️",
        96: "Tormenta eléctrica con granizo ⛈️",
        99: "Tormenta eléctrica intensa ⛈️"
    }
    return codigos.get(codigo, f"Código {codigo}")

def obtener_clima(ciudad="La Habana"):
    try:
        # 1. Obtener coordenadas de la ciudad
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={ciudad}&count=1&language=es"
        geo_response = requests.get(geo_url, timeout=10)
        geo_data = geo_response.json()

        if not geo_data.get('results'):
            return "❌ Ciudad no encontrada"

        lat = geo_data['results'][0]['latitude']
        lon = geo_data['results'][0]['longitude']
        nombre = geo_data['results'][0]['name']
        pais = geo_data['results'][0].get('country', '')

        # 2. Obtener clima actual con todas las variables
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&timezone=auto&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,showers,snowfall,weather_code,cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m,wind_gusts_10m,is_day,uv_index,sunshine_duration"

        weather_response = requests.get(weather_url, timeout=10)
        weather_data = weather_response.json()
        clima = weather_data['current']

        # 3. Traducir código del clima
        estado = codigo_a_texto(clima['weather_code'])

        # 4. Determinar si es de día o noche
        momento = "🌞 Día" if clima['is_day'] == 1 else "🌙 Noche"

        # 5. Formatear respuesta
        mensaje = f"""🌤️ *CLIMA EN {nombre.upper()}, {pais.upper()}*
━━━━━━━━━━━━━━━━━━━━━━━━━

🌡️ *Temperatura:* {clima['temperature_2m']}°C
🤔 *Sensación térmica:* {clima['apparent_temperature']}°C

💧 *Humedad:* {clima['relative_humidity_2m']}%
🌧️ *Precipitación:* {clima['precipitation']} mm
☔ *Lluvia:* {clima['rain']} mm
❄️ *Nieve:* {clima['snowfall']} cm

🌥️ *Nubosidad:* {clima['cloud_cover']}%
☁️ *Estado:* {estado}
🕒 *Momento:* {momento}

🌬️ *Viento:*
• Velocidad: {clima['wind_speed_10m']} km/h
• Ráfagas: {clima['wind_gusts_10m']} km/h
• Dirección: {clima['wind_direction_10m']}°

📊 *Presión atmosférica:* {clima['pressure_msl']} hPa
☀️ *Índice UV:* {clima['uv_index']}
⏱️ *Horas de sol:* {clima['sunshine_duration']} segundos

━━━━━━━━━━━━━━━━━━━━━━━━━
🕒 *Actualizado:* {datetime.now(ZoneInfo("America/Havana")).strftime('%H:%M:%S')}"""

        return mensaje

    except Exception as e:
        return f"⚠️ Error al obtener clima: {str(e)}"

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.get_json()

    print("📩 Mensaje recibido:")
    print(json.dumps(data, indent=2))

    if 'message' in data:
        chat_id = data['message']['chat']['id']
        text = data['message'].get('text')

        if text:
            print(f"✅ Chat ID: {chat_id}, Texto: {text}")

            if text.startswith('/start'):
                reply_text = "Hola, usted ha establecido comunicación con este bot, introduzca el comando /help para conocer más."

            elif text.startswith('/hora'):
                hora = datetime.now(ZoneInfo("America/Havana"))
                reply_text = f"🕒 La hora en La Habana es {hora.strftime('%H:%M:%S')}"

            elif text.startswith('/clima'):
                reply_text = obtener_clima()

            elif text.startswith('/help'):
                reply_text = """🤖 *BOT DE PRUEBAS*

━━━━━━━━━━━━━━━━━━━━━━━━
📌 *Comandos disponibles:*

👋 /start → Mensaje de bienvenida
🕒 /hora  → Hora en La Habana
🌤️ /clima → Clima en La Habana
❓ /help  → Esta lista de comandos

━━━━━━━━━━━━━━━━━━━━━━━━
⚡ *Próximamente:*
• ⏰ Recordatorios
• 💱 Conversión de monedas
• 📅 Eventos importantes

━━━━━━━━━━━━━━━━━━━━━━━━
📱 *¡Escribe /help para ver los comandos!*"""

            else:
                reply_text = "Aún estamos en proceso de desarrollo, por favor introduzca el comando /help para conocer el bot."

            url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

            response = requests.post(url, json={
                "chat_id": chat_id,
                "text": reply_text,
                "parse_mode": "Markdown"
            })

            if response.status_code == 200:
                print("✅ Respuesta enviada con éxito.")
            else:
                print(f"❌ Error al responder: {response.text}")

    return jsonify({"status": "ok"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
