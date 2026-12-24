import time
import random
import logging
import requests
from config import BOT_CONFIG
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
logger = logging.getLogger(__name__)

_token = BOT_CONFIG['token']
_BASE = f"https://api.telegram.org/bot{_token}"
_loading_messages: dict = {}


def _post(method: str, data: dict, timeout: int = 20, files=None) -> dict | None:
    url = f"{_BASE}/{method}"
    try:
        if files:
            resp = requests.post(url, data=data, files=files, timeout=timeout)
        else:
            resp = requests.post(url, json=data, timeout=timeout,
                                 headers={'Content-Type': 'application/json'})
        return resp.json()
    except Exception as e:
        logger.error(f"[TG] {method} error: {e}")
        return None


class TelegramSystem:

    @staticmethod
    def init(token: str):
        global _token, _BASE
        _token = token
        _BASE = f"https://api.telegram.org/bot{_token}"

    # ─── Core send ────────────────────────────────────────────────────────

    @staticmethod
    def make_request(method: str, data: dict, timeout: int = 20) -> dict | None:
        return _post(method, data, timeout=timeout)

    @staticmethod
    def send_message(
        chat_id,
        text: str,
        reply_id=None,
        keyboard=None,
        parse_mode: str = 'HTML',
        disable_preview: bool = True,
        retries: int = 2
    ) -> dict | None:
        payload = {
            'chat_id': str(chat_id),
            'text': text,
            'parse_mode': parse_mode,
            'link_preview_options': {'is_disabled': disable_preview},
        }
        if reply_id:
            payload['reply_to_message_id'] = reply_id
        if keyboard:
            payload['reply_markup'] = keyboard

        for attempt in range(retries + 1):
            result = _post('sendMessage', payload, timeout=20)
            if result and result.get('ok'):
                return result
            if result and result.get('error_code') == 429:
                retry_after = result.get('parameters', {}).get('retry_after', 1)
                time.sleep(int(retry_after))
            elif attempt < retries:
                time.sleep(0.3)
        return None

    @staticmethod
    def edit_message(
        chat_id,
        message_id,
        text: str,
        keyboard=None,
        parse_mode: str = 'HTML',
        has_photo: bool = False
    ) -> dict | None:
        method = 'editMessageCaption' if has_photo else 'editMessageText'
        text_field = 'caption' if has_photo else 'text'
        payload = {
            'chat_id': str(chat_id),
            'message_id': message_id,
            text_field: text,
            'parse_mode': parse_mode,
            'link_preview_options': {'is_disabled': True},
        }
        if keyboard:
            payload['reply_markup'] = keyboard
        return _post(method, payload, timeout=20)

    @staticmethod
    def delete_message(chat_id, message_id) -> dict | None:
        return _post('deleteMessage', {'chat_id': str(chat_id), 'message_id': message_id})

    @staticmethod
    def send_typing(chat_id):
        _post('sendChatAction', {'chat_id': str(chat_id), 'action': 'typing'}, timeout=5)

    @staticmethod
    def answer_callback(callback_id: str, text: str = '', show_alert: bool = False):
        _post('answerCallbackQuery', {
            'callback_query_id': callback_id,
            'text': text,
            'show_alert': show_alert,
        }, timeout=5)

    # ─── Animated waiting ─────────────────────────────────────────────────

    @staticmethod
    def send_animated_waiting(chat_id, reply_id=None, user_id=None) -> int | None:
        from i18n import t
        keys = ['loading', 'loading_2', 'loading_3', 'loading_4']
        base_msg = t(random.choice(keys), user_id)
        message = f"⏳ {base_msg}"
        result = TelegramSystem.send_message(chat_id, message, reply_id, None, 'HTML')
        if result and result.get('ok'):
            msg_id = result['result']['message_id']
            _loading_messages[str(chat_id)] = {
                'message_id': msg_id,
                'base_text': base_msg,
                'step': 0,
                'user_id': user_id,
            }
            return msg_id
        return None

    @staticmethod
    def update_waiting_message(chat_id):
        key = str(chat_id)
        if key not in _loading_messages:
            return False
        info = _loading_messages[key]
        step = info['step']
        emojis = ['⏳', '⌛', '🤔', '💭', '✨']
        new_emoji = emojis[step % len(emojis)]
        TelegramSystem.edit_message(chat_id, info['message_id'], f"{new_emoji} {info['base_text']}")
        _loading_messages[key]['step'] = step + 1
        return True

    @staticmethod
    def remove_loading(chat_id):
        key = str(chat_id)
        if key in _loading_messages:
            TelegramSystem.delete_message(chat_id, _loading_messages[key]['message_id'])
            del _loading_messages[key]

    # ─── Photos ───────────────────────────────────────────────────────────

    @staticmethod
    def send_photo(chat_id, photo, caption: str = '', reply_id=None, keyboard=None, has_spoiler: bool = False):
        import os
        if isinstance(photo, str) and os.path.exists(photo):
            data = {
                'chat_id': str(chat_id),
                'caption': caption,
                'parse_mode': 'HTML',
            }
            if has_spoiler:
                data['has_spoiler'] = 'true'
            if reply_id:
                data['reply_to_message_id'] = str(reply_id)
            if keyboard:
                data['reply_markup'] = keyboard
            with open(photo, 'rb') as f:
                return _post('sendPhoto', data, files={'photo': f}, timeout=30)
        else:
            payload = {
                'chat_id': str(chat_id),
                'photo': photo,
                'caption': caption,
                'parse_mode': 'HTML',
            }
            if has_spoiler:
                payload['has_spoiler'] = True
            if reply_id:
                payload['reply_to_message_id'] = reply_id
            if keyboard:
                payload['reply_markup'] = keyboard
            return _post('sendPhoto', payload, timeout=30)

    # ─── Files ────────────────────────────────────────────────────────────

    @staticmethod
    def send_document_from_memory(chat_id, content: bytes | str, file_name: str, caption: str, reply_id=None, keyboard=None) -> bool:
        if isinstance(content, str):
            content = content.encode('utf-8')
        data = {
            'chat_id': str(chat_id),
            'caption': caption,
            'parse_mode': 'HTML',
        }
        if reply_id:
            data['reply_to_message_id'] = str(reply_id)
        if keyboard:
            data['reply_markup'] = keyboard
        files = {'document': (file_name, content, 'application/octet-stream')}
        try:
            url = f"{_BASE}/sendDocument"
            resp = requests.post(url, data=data, files=files, timeout=60)
            result = resp.json()
            return bool(result.get('ok'))
        except Exception as e:
            logger.error(f"[TG] sendDocument error: {e}")
            return False

    @staticmethod
    def get_file(file_id: str) -> str | None:
        res = _post('getFile', {'file_id': file_id}, timeout=10)
        if res and res.get('ok'):
            path = res['result']['file_path']
            return f"https://api.telegram.org/file/bot{_token}/{path}"
        return None

    @staticmethod
    def download_file(file_url: str) -> bytes | None:
        try:
            resp = requests.get(file_url, timeout=30)
            if resp.status_code == 200:
                return resp.content
            return None
        except Exception:
            return None

    # ─── Invoices ─────────────────────────────────────────────────────────

    @staticmethod
    def send_invoice(chat_id, title: str, description: str, payload: str,
                     currency: str, prices: list, keyboard=None) -> dict | None:
        import json
        data = {
            'chat_id': str(chat_id),
            'title': title,
            'description': description,
            'payload': payload,
            'provider_token': '',
            'currency': currency,
            'prices': json.dumps(prices),
            'start_parameter': 'support',
        }
        if keyboard:
            data['reply_markup'] = keyboard
        return _post('sendInvoice', data, timeout=20)

    @staticmethod
    def answer_pre_checkout(query_id: str, ok: bool = True, error: str = '') -> dict | None:
        data = {'pre_checkout_query_id': query_id, 'ok': ok}
        if not ok:
            data['error_message'] = error
        return _post('answerPreCheckoutQuery', data, timeout=10)

    # ─── Group management ─────────────────────────────────────────────────

    @staticmethod
    def kick_chat_member(chat_id, user_id) -> dict | None:
        return _post('kickChatMember', {'chat_id': str(chat_id), 'user_id': str(user_id)})

    @staticmethod
    def restrict_chat_member(chat_id, user_id, permissions: dict, until_date=None) -> dict | None:
        import json
        data = {
            'chat_id': str(chat_id),
            'user_id': str(user_id),
            'permissions': json.dumps(permissions),
        }
        if until_date:
            data['until_date'] = until_date
        return _post('restrictChatMember', data)

    @staticmethod
    def get_chat_administrators(chat_id) -> dict | None:
        return _post('getChatAdministrators', {'chat_id': str(chat_id)})

    @staticmethod
    def get_chat_member(chat_id, user_id) -> dict | None:
        return _post('getChatMember', {'chat_id': str(chat_id), 'user_id': str(user_id)})

    @staticmethod
    def get_chat(chat_id) -> dict | None:
        return _post('getChat', {'chat_id': str(chat_id)})

    @staticmethod
    def get_me() -> dict | None:
        return _post('getMe', {})

    @staticmethod
    def create_chat_invite_link(chat_id) -> str | None:
        res = _post('createChatInviteLink', {'chat_id': str(chat_id)})
        if res and res.get('ok'):
            return res['result']['invite_link']
        return None

    @staticmethod
    def check_bot_channel_admin(channel_identifier: str) -> bool:
        bot_id = _token.split(':')[0]
        chat_id = channel_identifier
        if not channel_identifier.lstrip('-').isdigit():
            if not channel_identifier.startswith('@'):
                chat_id = '@' + channel_identifier
        member = TelegramSystem.get_chat_member(chat_id, bot_id)
        if not member or not member.get('ok'):
            return False
        status = member['result']['status']
        return status in ('creator', 'administrator')

    @staticmethod
    def check_user_channel_member(user_id, channel_identifier: str) -> bool:
        member = TelegramSystem.get_chat_member(channel_identifier, user_id)
        if not member or not member.get('ok'):
            return False
        status = member['result']['status']
        return status not in ('left', 'kicked')

    # ─── Webhook ──────────────────────────────────────────────────────────

    @staticmethod
    def set_webhook(url: str) -> dict | None:
        return _post('setWebhook', {'url': url, 'drop_pending_updates': True}, timeout=10)

    @staticmethod
    def delete_webhook() -> dict | None:
        return _post('deleteWebhook', {'drop_pending_updates': True}, timeout=10)
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️