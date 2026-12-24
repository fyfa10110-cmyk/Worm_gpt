import os
import sys
import time
import json
import logging
import threading
import requests

from database import init_db
from config import BOT_CONFIG
from bot_brain import BotBrain
from telegram_system import TelegramSystem

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

_stop_event = threading.Event()


def delete_webhook():
    token = BOT_CONFIG['token']
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/deleteWebhook",
            json={'drop_pending_updates': True},
            timeout=10
        )
        result = r.json()
        if result.get('ok'):
            logger.info("Webhook deleted — using long polling.")
        else:
            logger.warning(f"deleteWebhook response: {result}")
    except Exception as e:
        logger.error(f"Could not delete webhook: {e}")


def get_updates(offset: int, timeout: int = 30) -> list:
    token = BOT_CONFIG['token']
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/getUpdates",
            json={
                'offset': offset,
                'timeout': timeout,
                'allowed_updates': [
                    'message', 'callback_query',
                    'pre_checkout_query', 'channel_post'
                ]
            },
            timeout=timeout + 10
        )
        data = r.json()
        if data.get('ok'):
            return data.get('result', [])
    except requests.exceptions.ReadTimeout:
        pass
    except Exception as e:
        logger.error(f"getUpdates error: {e}")
        time.sleep(2)
    return []


def polling_loop():
    offset = 0
    logger.info("Long polling started — bot is online ✅")

    while not _stop_event.is_set():
        updates = get_updates(offset, timeout=30)
        for update in updates:
            offset = update['update_id'] + 1
            threading.Thread(
                target=BotBrain.process_update,
                args=(update,),
                daemon=True
            ).start()


def main():
    token = BOT_CONFIG.get('token', '')
    if not token:
        logger.error("BOT_TOKEN not set! Add it to Replit Secrets as BOT_TOKEN.")
        sys.exit(1)

    TelegramSystem.init(token)
    logger.info("Initializing database...")
    init_db()
    logger.info("Database ready.")

    delete_webhook()

    me = TelegramSystem.get_me()
    if me and me.get('ok'):
        username = me['result'].get('username', '?')
        first_name = me['result'].get('first_name', '?')
        logger.info(f"Bot identity: @{username} ({first_name})")
    else:
        logger.error("Cannot reach Telegram API — check your BOT_TOKEN.")
        sys.exit(1)

    try:
        polling_loop()
    except KeyboardInterrupt:
        logger.info("Bot stopped.")


if __name__ == '__main__':
    main()
