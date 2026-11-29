# Bot de Telegram con Python

Bot personal de Telegram que responde a comandos y consulta el clima usando APIs gratuitas.

## Comandos

- `/start` → mensaje de bienvenida
- `/hora` → hora actual en La Habana
- `/clima` → clima actual de La Habana
- `/help` → lista de comandos

## Modos de funcionamiento

- **Polling** (`polling.py`): el bot consulta a Telegram cada pocos segundos. No necesita servidor ni IP pública. Funciona desde el teléfono con Pydroid o Termux.
- **Webhook** (`bot_webhook.py`): Telegram envía los mensajes a una URL pública mediante Flask. Más eficiente en producción, pero requiere un servidor o un túnel (ngrok, cloudflared).

## Requisitos

- Python 3.10 o superior
- `pip install requests flask`

## Configuración

Crea un archivo `config.py` en la misma carpeta con:

```python
TELEGRAM_TOKEN = "tu_token_de_botfather"
CHAT_ID = "tu_chat_id"
```

El token se obtiene hablando con [@BotFather](https://t.me/BotFather) en Telegram. El `chat_id` se obtiene escribiéndole algo al bot y consultando `getUpdates`.

## Uso

Modo polling:

```bash
python polling.py
```

Modo webhook:

```bash
python bot_webhook.py
```

Y registrar el webhook con Telegram:

```bash
curl "https://api.telegram.org/bot<TOKEN>/setWebhook?url=https://tu-url.com/webhook"
```

## APIs utilizadas

- [Open-Meteo](https://open-meteo.com/) → clima
- [Geocoding API de Open-Meteo](https://open-meteo.com/en/docs/geocoding-api) → ciudad a coordenadas
- [Telegram Bot API](https://core.telegram.org/bots/api) → mensajería

## Estructura

```
.
├── config.py          # configuración local 
├── polling.py         # bot en modo polling
├── bot_webhook.py     # bot en modo webhook
├── .gitignore
└── README.md
```

## Próximos pasos

- Recordatorios programados
- Conversión de monedas
- Avisos proactivos