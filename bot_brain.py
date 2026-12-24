import re
import html
import time
import json
import threading
import logging
import random
from datetime import datetime
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
from config import BOT_CONFIG
from storage import StorageSystem
from memory_system import MemorySystem
from telegram_system import TelegramSystem
from api_system import APISystem
from output_system import OutputSystem
from button_system import ButtonSystem
from i18n import t

logger = logging.getLogger(__name__)
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
# Per-user processing locks (replaces file locks from PHP)
_user_locks: dict[str, threading.Lock] = {}
_user_locks_meta: dict = {}
_locks_mutex = threading.Lock()

# Retry tracking (replaces PHP lock files)
_retry_times: dict = {}
_retry_counts: dict = {}


def _get_user_lock(user_id: str) -> threading.Lock:
    with _locks_mutex:
        if user_id not in _user_locks:
            _user_locks[user_id] = threading.Lock()
            _user_locks_meta[user_id] = 0
        return _user_locks[user_id]


class BotBrain:

    # ─── Force Subscription ───────────────────────────────────────────────

    @staticmethod
    def _check_force_subscription(chat_id, user_id, message_id=None) -> bool:
        if StorageSystem.is_vip(user_id):
            return True
        channels = StorageSystem.get_force_channels()
        if not channels:
            return True

        not_subscribed = []
        for ch in channels:
            ident = ch['identifier']
            member = TelegramSystem.get_chat_member(ident, user_id)
            if not member or not member.get('ok'):
                not_subscribed.append(ch)
                continue
            status = member['result']['status']
            if status not in ('creator', 'administrator', 'member'):
                not_subscribed.append(ch)

        if not_subscribed:
            chan_list = ""
            for ch in not_subscribed:
                invite = ch.get('invite_link') or ("https://t.me/" + ch['identifier'].lstrip('@'))
                title = ch.get('title') or ch['identifier']
                chan_list += f"• <a href='{invite}'>{title}</a>\n"
            msg = t('force_sub', user_id) % chan_list
            keyboard = BotBrain._verify_subscription_menu(user_id, not_subscribed)
            TelegramSystem.send_message(chat_id, msg, message_id, keyboard)
            return False

        for ch in channels:
            StorageSystem.increment_force_channel_stat(ch['identifier'], user_id)
        return True

    @staticmethod
    def _verify_subscription_menu(user_id, channels: list) -> str:
        btns = []
        for ch in channels:
            link = ch.get('invite_link') or ("https://t.me/" + ch['identifier'].lstrip('@'))
            title = ch.get('title') or ch['identifier']
            btns.append([{'text': f"📢 {title}", 'url': link}])
        btns.append([{'text': t('verify_btn', user_id), 'callback_data': 'verify_subscription'}])
        return json.dumps({'inline_keyboard': btns})

    @staticmethod
    def _paid_character_actions_menu(user_id, char_id: str, char_data: dict) -> str:
        lang = StorageSystem.get_user_lang(user_id)
        buy_text = "شراء ⭐️" if lang == 'ar' else ("Купить ⭐️" if lang == 'ru' else "Buy ⭐️")
        cancel_text = "إلغاء ❌" if lang == 'ar' else ("Отмена ❌" if lang == 'ru' else "Cancel ❌")
        whoami_text = "من أنا؟ 🤖" if lang == 'ar' else ("Кто я? 🤖" if lang == 'ru' else "Who am I? 🤖")
        return json.dumps({'inline_keyboard': [
            [{'text': buy_text, 'callback_data': f"buy_character_{char_id}", 'style': 'success'}],
            [{'text': whoami_text, 'callback_data': f"whoami_character_{char_id}", 'style': 'primary'}],
            [{'text': cancel_text, 'callback_data': 'change_model', 'style': 'danger'}]
        ]})

    # ─── Group commands ───────────────────────────────────────────────────

    @staticmethod
    def _is_admin_command(text: str) -> bool:
        commands = ['بوت اطرد', 'بوت اكتم', 'بوت فك الكتم']
        text_lower = text.lower()
        return any(cmd in text_lower for cmd in commands)

    @staticmethod
    def _handle_group_command(message: dict) -> bool:
        chat_id = message['chat']['id']
        user_id = message['from']['id']
        text = message.get('text', '')
        reply = message.get('reply_to_message')

        if not BotBrain._is_admin_command(text):
            return False

        member = TelegramSystem.get_chat_member(chat_id, user_id)
        if not member or not member.get('ok'):
            return False
        status = member['result']['status']
        if status not in ('creator', 'administrator'):
            TelegramSystem.send_message(chat_id, t('not_admin', user_id), message['message_id'])
            return True

        commands = {
            'بوت اطرد': 'kick',
            'بوت اكتم': 'mute',
            'بوت فك الكتم': 'unmute',
        }
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
        for cmd, action in commands.items():
            if cmd in text:
                if not reply:
                    TelegramSystem.send_message(chat_id, "⚠️ يرجى الرد على رسالة المستخدم المستهدف.", message['message_id'])
                    return True
                target_id = reply['from']['id']
                if action == 'kick':
                    TelegramSystem.kick_chat_member(chat_id, target_id)
                    TelegramSystem.send_message(chat_id, t('user_kicked', user_id), message['message_id'])
                elif action == 'mute':
                    TelegramSystem.restrict_chat_member(chat_id, target_id, {'can_send_messages': False})
                    TelegramSystem.send_message(chat_id, t('user_muted', user_id), message['message_id'])
                elif action == 'unmute':
                    TelegramSystem.restrict_chat_member(chat_id, target_id, {
                        'can_send_messages': True, 'can_send_media_messages': True,
                        'can_send_polls': True, 'can_send_other_messages': True,
                        'can_add_web_page_previews': True
                    })
                    TelegramSystem.send_message(chat_id, t('user_unmuted', user_id), message['message_id'])
                return True
        return False

    # ─── Main entry point ─────────────────────────────────────────────────

    @staticmethod
    def process_update(update: dict):
        try:
            if random.randint(1, 30) == 1:
                StorageSystem.clean_old_data()

            if 'pre_checkout_query' in update:
                TelegramSystem.answer_pre_checkout(update['pre_checkout_query']['id'], True)
                return

            if 'callback_query' in update:
                BotBrain._handle_callback(update['callback_query'])
                return

            if 'message' in update and 'successful_payment' in update['message']:
                BotBrain._handle_payment_success(update['message'])
                return

            if 'message' not in update:
                return

            BotBrain._process_message(update['message'])

        except Exception as e:
            logger.exception(f"[BotBrain] Unhandled error: {e}")
            admin_id = BOT_CONFIG['admin_id']
            TelegramSystem.send_message(admin_id, f"⚠️ <b>خطأ غير متوقع</b>\n\n<code>{str(e)}</code>")

    @staticmethod
    def _process_message(message: dict):
        chat_id = message['chat']['id']
        user_id = message['from']['id']
        user = message['from']
        text = message.get('text', '')
        chat_type = message['chat']['type']
        message_id = message['message_id']

        # Handle /start ref_ referral
        if text.startswith('/start ref_'):
            referrer_id = text.replace('/start ref_', '').strip()
            if referrer_id.isdigit() and referrer_id != str(user_id):
                if StorageSystem.add_referral(referrer_id, user_id):
                    TelegramSystem.send_message(referrer_id, "🔔 <b>صديق جديد انضم عبر رابطك!</b> ☃️🍃")
            text = '/start'

        if text == '/start':
            StorageSystem.clear_session(user_id)

        # Save/update user
        is_new = StorageSystem.save_user_info(user_id, {
            'first_name': user.get('first_name', ''),
            'last_name': user.get('last_name', ''),
            'username': user.get('username', ''),
            'chat_type': chat_type,
        })

        # Save group info
        if chat_type != 'private':
            StorageSystem.save_group_info(chat_id, {
                'title': message['chat'].get('title', ''),
                'username': message['chat'].get('username', ''),
                'type': chat_type,
                'added_by': str(user_id),
                'member_count': 0,
            })

        # Notify admin of new user
        if is_new and StorageSystem.is_new_user_notif_enabled() and not StorageSystem.is_admin(user_id):
            admin_id = BOT_CONFIG['admin_id']
            notify = (
                f"👤 <b>مستخدم جديد!</b> ☃️\n\n"
                f"• الاسم: {user.get('first_name', '')} {user.get('last_name', '')}\n"
                f"• اليوزر: @{user.get('username', 'N/A')}\n"
                f"• الآيدي: <code>{user_id}</code>"
            )
            TelegramSystem.send_message(admin_id, notify)

        # Maintenance mode check
        if StorageSystem.is_maintenance() and not StorageSystem.is_admin(user_id):
            TelegramSystem.send_message(chat_id, t('maintenance_mode', user_id), message_id)
            return

        # User status check
        status = StorageSystem.get_user_status(user_id)
        if status == 'banned':
            TelegramSystem.send_message(chat_id, t('banned_with_contact', user_id), message_id,
                                        ButtonSystem.contact_dev_menu(user_id))
            return
        if status == 'restricted':
            data = StorageSystem.get_user_data(user_id) or {}
            until = data.get('restrict_until', 0) or 0
            remaining = max(0, int(until - time.time()))
            h, m, s = remaining // 3600, (remaining % 3600) // 60, remaining % 60
            remaining_str = f"{h:02d}:{m:02d}:{s:02d}"
            TelegramSystem.send_message(chat_id, t('restricted_temp', user_id) % remaining_str, message_id,
                                        ButtonSystem.contact_dev_menu(user_id))
            return

        # Admin notifications for every message
        if StorageSystem.is_notifications_enabled() and not StorageSystem.is_admin(user_id) and chat_type == 'private':
            admin_id = BOT_CONFIG['admin_id']
            uname = user.get('username', '')
            fname = user.get('first_name', '')
            notify = (
                f"📨 <b>رسالة جديدة</b> ☃️\n"
                f"👤 {fname} (@{uname}) <code>{user_id}</code>\n"
                f"💬 {(text or '[ميديا]')[:100]}"
            )
            TelegramSystem.send_message(admin_id, notify)

        # Session handling (admin waiting for input)
        session = StorageSystem.get_session(user_id, 'wait_input')
        if session:
            if text == '/cancel':
                StorageSystem.clear_session(user_id)
                TelegramSystem.send_message(chat_id, t('cancel', user_id), message_id, ButtonSystem.main_menu(user_id))
                return
            BotBrain._handle_session_input(chat_id, user_id, user, message, text, session)
            return

        # Invite system check
        is_vip = StorageSystem.is_vip(user_id)
        if not is_vip and StorageSystem.is_invite_enabled() and not StorageSystem.is_admin(user_id) and chat_type == 'private':
            required = StorageSystem.get_invite_count()
            current = StorageSystem.get_referral_count(user_id)
            if current < required:
                me = TelegramSystem.get_me()
                bot_username = (me or {}).get('result', {}).get('username', 'bot')
                invite_link = f"https://t.me/{bot_username}?start=ref_{user_id}"
                msg = t('invite_required', user_id) % (required, current, required - current, bot_username, user_id)
                keyboard = json.dumps({'inline_keyboard': [[
                    {'text': t('copy_link', user_id), 'copy_text': {'text': invite_link}},
                    {'text': t('share_link', user_id), 'switch_inline_query': "\n" + invite_link}
                ]]})
                TelegramSystem.send_message(chat_id, msg, message_id, keyboard)
                return

        # Group command check
        if chat_type != 'private' and text:
            if BotBrain._handle_group_command(message):
                return
            if not MemorySystem.should_reply_in_group(message, chat_type, BOT_CONFIG.get('bot_name', '')):
                return

        # Force subscription
        if not BotBrain._check_force_subscription(chat_id, user_id, message_id):
            return

        # Standard commands
        if text == '/start':
            BotBrain._handle_start(chat_id, user, message_id)
            return
        if text == '/reset':
            MemorySystem.clear_history(chat_id, user_id)
            TelegramSystem.send_message(chat_id, t('clear_mem', user_id), message_id, ButtonSystem.main_menu(user_id))
            return
        if text == '/admin':
            BotBrain._handle_admin(chat_id, user_id, message_id)
            return
        if text == '/model':
            BotBrain._show_character_menu(chat_id, user_id, message_id)
            return

        # Media messages
        if 'document' in message or 'photo' in message:
            threading.Thread(
                target=BotBrain._handle_media_message,
                args=(chat_id, user_id, user, message, chat_type),
                daemon=True
            ).start()
            return

        # Normal text message → process in background thread
        if text:
            threading.Thread(
                target=BotBrain._handle_normal_message,
                args=(chat_id, user_id, user, text, message, chat_type),
                daemon=True
            ).start()

    # ─── Session Input Handler ────────────────────────────────────────────

    @staticmethod
    def _handle_session_input(chat_id, user_id, user, message, text, session):
        # Admin-only session handling
        if session.startswith('manage_'):
            if 'restrict' in session:
                StorageSystem.save_session(user_id, 'target_user', text.strip())
                TelegramSystem.send_message(chat_id, "⏳ اختر مدة التقييد:", None, ButtonSystem.restrict_duration_menu(user_id))
            else:
                BotBrain._execute_user_action(user_id, session, text.strip(), chat_id, message['message_id'])
                StorageSystem.clear_session(user_id)
            return

        if session.startswith('broadcast_'):
            threading.Thread(
                target=BotBrain._execute_broadcast,
                args=(user_id, session, text, chat_id, message['message_id']),
                daemon=True
            ).start()
            StorageSystem.clear_session(user_id)
            return

        if session == 'sys_prompt':
            prompt_text = text
            if 'document' in message:
                file_url = TelegramSystem.get_file(message['document']['file_id'])
                if file_url:
                    content = TelegramSystem.download_file(file_url)
                    if content:
                        prompt_text = content.decode('utf-8', errors='replace')
            StorageSystem.set_config('system_prompt', prompt_text)
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, t('sys_prompt_set', user_id), message['message_id'], ButtonSystem.admin_menu(user_id))
            return

        if session == 'temp':
            if not text.replace('.', '', 1).isdigit():
                TelegramSystem.send_message(chat_id, t('input_must_be_number', user_id))
                return
            StorageSystem.set_config('temp', float(text))
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, t('temp_set', user_id), message['message_id'], ButtonSystem.admin_menu(user_id))
            return

        if session == 'set_invite_count':
            if not text.isdigit():
                TelegramSystem.send_message(chat_id, t('input_must_be_number', user_id))
                return
            StorageSystem.set_invite_count(int(text))
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, f"✅ تم تحديث عدد الدعوات إلى: {text}", message['message_id'], ButtonSystem.admin_menu(user_id))
            return

        if session == 'pay_stars_custom':
            amount = int(text) if text.isdigit() else 0
            if amount > 0:
                StorageSystem.clear_session(user_id)
                prices = [{'label': 'Stars', 'amount': amount}]
                keyboard = json.dumps({'inline_keyboard': [[{'text': t('pay_stars_btn', user_id) % amount, 'pay': True}]]})
                TelegramSystem.send_invoice(chat_id, t('stars_invoice_title', user_id),
                                            t('stars_invoice_desc', user_id) % amount,
                                            f"stars_{amount}", "XTR", prices, keyboard)
            else:
                TelegramSystem.send_message(chat_id, "❌ يرجى إرسال رقم صحيح ☃️")
            return

        if session == 'add_character_name':
            StorageSystem.save_session(user_id, 'new_char_name', text)
            StorageSystem.save_session(user_id, 'wait_input', 'add_character_prompt')
            TelegramSystem.send_message(chat_id, "📝 أرسل ملف .md يحتوي على System Prompt، أو أرسل النص مباشرة:")
            return

        if session == 'add_character_prompt':
            name = StorageSystem.get_session(user_id, 'new_char_name') or 'New Character'
            prompt = text
            if 'document' in message:
                file_url = TelegramSystem.get_file(message['document']['file_id'])
                if file_url:
                    content = TelegramSystem.download_file(file_url)
                    if content:
                        prompt = content.decode('utf-8', errors='replace')
            import uuid
            char_id = str(uuid.uuid4())[:8]
            StorageSystem.save_character(char_id, {
                'name': name, 'system_prompt': prompt, 'paid': False,
                'price': 0, 'description': '', 'button_color': 'default',
                'enabled': True, 'apis': []
            })
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, "✅ تم إضافة النموذج بنجاح!", None, ButtonSystem.characters_manage_menu(user_id))
            return

        if session == 'add_api_url':
            url = text.strip()
            if not APISystem.test_api(url):
                TelegramSystem.send_message(chat_id, "❌ فشل الاتصال بالـ API. تأكد من الرابط وحاول مرة أخرى.")
                return
            apis = StorageSystem.get_apis()
            if url not in apis:
                apis.append(url)
                StorageSystem.save_apis(apis)
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, "✅ تم إضافة API بنجاح!", None, ButtonSystem.apis_manage_menu(user_id))
            return

        if session == 'add_force_channel':
            raw = text.strip()
            identifier = raw
            if raw.startswith('https://t.me/'):
                path = raw.replace('https://t.me/', '')
                if path.startswith('+'):
                    identifier = raw
                else:
                    identifier = '@' + path.split('/')[0]
            elif not raw.startswith('@') and not raw.lstrip('-').isdigit():
                identifier = '@' + raw
            if not TelegramSystem.check_bot_channel_admin(identifier):
                TelegramSystem.send_message(chat_id, t('channel_not_admin', user_id))
                return
            chat_data = TelegramSystem.get_chat(identifier)
            title = raw
            invite_link = raw
            if chat_data and chat_data.get('ok'):
                title = chat_data['result'].get('title', raw)
                invite_link = TelegramSystem.create_chat_invite_link(identifier) or raw
            channels = StorageSystem.get_force_channels()
            channels.append({
                'identifier': identifier, 'title': title,
                'invite_link': invite_link,
                'type': 'public' if identifier.startswith('@') else 'private'
            })
            StorageSystem.save_force_channels(channels)
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, t('channel_added', user_id), None, ButtonSystem.force_channels_menu(user_id))
            return

        if session == 'add_admin_id':
            new_id = text.strip()
            if not new_id.isdigit():
                TelegramSystem.send_message(chat_id, t('input_must_be_number', user_id))
                return
            if not StorageSystem.get_user_data(new_id):
                TelegramSystem.send_message(chat_id, t('admin_not_found', user_id))
                return
            if StorageSystem.add_admin(new_id):
                TelegramSystem.send_message(chat_id, t('admin_added', user_id), None, ButtonSystem.admin_menu(user_id))
            StorageSystem.clear_session(user_id)
            return

        if session == 'vip_grant_id':
            target_id = text.strip()
            if not target_id.isdigit():
                TelegramSystem.send_message(chat_id, t('input_must_be_number', user_id)); return
            if not StorageSystem.get_user_data(target_id):
                TelegramSystem.send_message(chat_id, t('admin_not_found', user_id)); return
            if StorageSystem.is_vip(target_id):
                TelegramSystem.send_message(chat_id, t('vip_already', user_id)); return
            StorageSystem.grant_vip(target_id, 0)
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, t('vip_granted', user_id) % (int(target_id), target_id), None, ButtonSystem.vip_manage_menu(user_id))
            return

        if session == 'vip_grant_temp_id':
            target_id = text.strip()
            if not target_id.isdigit():
                TelegramSystem.send_message(chat_id, t('input_must_be_number', user_id)); return
            if not StorageSystem.get_user_data(target_id):
                TelegramSystem.send_message(chat_id, t('admin_not_found', user_id)); return
            StorageSystem.save_session(user_id, 'vip_temp_target', target_id)
            StorageSystem.save_session(user_id, 'wait_input', 'vip_grant_temp_dur')
            TelegramSystem.send_message(chat_id, "⏳ اختر مدة VIP:", None, ButtonSystem.vip_duration_menu(user_id))
            return

        if session == 'vip_remove_id':
            target_id = text.strip()
            if not target_id.isdigit():
                TelegramSystem.send_message(chat_id, t('input_must_be_number', user_id)); return
            StorageSystem.remove_vip(target_id)
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, t('vip_removed', user_id) % int(target_id), None, ButtonSystem.vip_manage_menu(user_id))
            return
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
        if session.startswith('edit_btn_'):
            parts = session.split('_')
            row_i, btn_i = int(parts[2]), int(parts[3])
            custom = StorageSystem.get_button_customization('main_menu')
            if not custom:
                StorageSystem.clear_session(user_id); return
            params = [p.strip() for p in text.split(',')]
            if len(params) >= 3:
                btn_text = params[0]
                url_or_cb = params[1]
                color = params[2]
                new_row = int(params[3]) if len(params) > 3 else row_i
                btn = custom['rows'][row_i][btn_i]
                btn['text'] = btn_text
                if url_or_cb.startswith('http'):
                    btn['url'] = url_or_cb
                else:
                    btn['callback_data'] = url_or_cb
                if color in ('primary', 'success', 'danger', 'default'):
                    btn['color'] = color
                if new_row != row_i:
                    del custom['rows'][row_i][btn_i]
                    while len(custom['rows']) <= new_row:
                        custom['rows'].append([])
                    custom['rows'][new_row].append(btn)
                else:
                    custom['rows'][row_i][btn_i] = btn
                StorageSystem.save_button_customization('main_menu', custom)
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, "✅ تم تعديل الزر!", None, ButtonSystem.customize_buttons_menu(user_id))
            return

        if session.startswith('add_btn_'):
            custom = StorageSystem.get_button_customization('main_menu') or {'rows': []}
            params = [p.strip() for p in text.split(',')]
            if len(params) >= 3:
                btn_text = params[0]
                url_or_cb = params[1]
                color = params[2]
                row = int(params[3]) if len(params) > 3 else 0
                btn = {'text': btn_text}
                if url_or_cb.startswith('http'):
                    btn['url'] = url_or_cb
                else:
                    btn['callback_data'] = url_or_cb
                if color in ('primary', 'success', 'danger', 'default'):
                    btn['color'] = color
                while len(custom['rows']) <= row:
                    custom['rows'].append([])
                custom['rows'][row].append(btn)
                StorageSystem.save_button_customization('main_menu', custom)
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, "✅ تم إضافة الزر!", None, ButtonSystem.customize_buttons_menu(user_id))
            return

        if session.startswith('edit_char_'):
            parts = session.split('_')
            char_id = parts[2]
            field = parts[3]
            chars = StorageSystem.get_characters()
            char = chars.get(char_id)
            if not char:
                StorageSystem.clear_session(user_id); return
            if field == 'name':
                char['name'] = text
            elif field == 'price':
                if not text.isdigit():
                    TelegramSystem.send_message(chat_id, t('input_must_be_number', user_id)); return
                char['price'] = int(text)
                char['paid'] = char['price'] > 0
            elif field == 'prompt':
                prompt = text
                if 'document' in message:
                    file_url = TelegramSystem.get_file(message['document']['file_id'])
                    if file_url:
                        content = TelegramSystem.download_file(file_url)
                        if content:
                            prompt = content.decode('utf-8', errors='replace')
                char['system_prompt'] = prompt
            elif field == 'desc':
                char['description'] = text
            elif field == 'apis':
                char['apis'] = [a.strip() for a in text.split(',')]
            StorageSystem.save_character(char_id, char)
            StorageSystem.clear_session(user_id)
            TelegramSystem.send_message(chat_id, t('character_updated', user_id), None, ButtonSystem.characters_manage_menu(user_id))
            return

    # ─── Callback Handler ─────────────────────────────────────────────────

    @staticmethod
    def _handle_callback(callback: dict):
        try:
            data = callback.get('data', '')
            user_id = callback['from']['id']
            chat_id = callback['message']['chat']['id']
            message_id = callback['message']['message_id']
            has_photo = 'photo' in callback['message'] or 'document' in callback['message']

            TelegramSystem.answer_callback(callback['id'])

            if not StorageSystem.is_admin(user_id):
                admin_callbacks = {
                    'admin_panel', 'broadcast_users', 'broadcast_groups', 'broadcast_lang_menu',
                    'detailed_stats', 'group_list', 'ai_config', 'manage_users', 'set_invite_count',
                    'manage_characters', 'manage_apis', 'manage_force_channels', 'customize_buttons',
                    'manage_admins', 'manage_vip', 'toggle_maintenance', 'toggle_notifications',
                    'toggle_new_user_notif', 'toggle_invite', 'system_check', 'view_logs',
                    'clear_all_memories', 'stats_p2', 'ban_user', 'unban_user', 'restrict_user',
                    'unrestrict_user', 'add_character', 'add_api', 'add_force_channel', 'add_admin',
                    'vip_grant', 'vip_grant_temp', 'vip_remove', 'vip_list', 'force_channel_stats',
                    'set_sys_prompt', 'set_temp',
                }
                if data in admin_callbacks or any(data.startswith(p) for p in [
                    'delete_character_', 'edit_character_', 'delete_api_', 'delete_fc_',
                    'remove_admin_', 'vip_dur_', 'res_', 'edit_btn_', 'delete_btn_',
                    'move_btn_', 'reset_buttons', 'save_buttons', 'add_button', 'broadcast_lang_',
                ]):
                    return

            # ── Main menu callbacks ──────────────────────────────────────
            if data == 'main_menu':
                welcome = t('welcome', user_id) % (
                    ('سيدي المطور' if str(user_id) == str(BOT_CONFIG['admin_id']) else 'عزيزي'),
                    BOT_CONFIG['bot_name']
                )
                TelegramSystem.edit_message(chat_id, message_id, welcome, ButtonSystem.main_menu(user_id), 'HTML', has_photo)

            elif data == 'clear_memory':
                MemorySystem.clear_history(chat_id, user_id)
                TelegramSystem.edit_message(chat_id, message_id, t('clear_mem', user_id), ButtonSystem.main_menu(user_id), 'HTML', has_photo)

            elif data == 'change_model':
                BotBrain._show_character_menu(chat_id, user_id, message_id, has_photo)
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
            elif data == 'change_lang':
                TelegramSystem.edit_message(chat_id, message_id, t('choose_lang', user_id), ButtonSystem.lang_menu(), 'HTML', has_photo)

            elif data.startswith('set_lang_'):
                lang = data.replace('set_lang_', '')
                StorageSystem.set_user_lang(user_id, lang)
                TelegramSystem.edit_message(chat_id, message_id, t('lang_set', user_id), ButtonSystem.main_menu(user_id), 'HTML', has_photo)

            elif data == 'rate_bot':
                TelegramSystem.edit_message(chat_id, message_id, t('rate_bot_title', user_id), ButtonSystem.rating_menu(), 'HTML', has_photo)

            elif data.startswith('rate_'):
                rating = int(data.replace('rate_', ''))
                StorageSystem.save_rating(user_id, rating)
                TelegramSystem.edit_message(chat_id, message_id, t('rate_thanks', user_id), ButtonSystem.main_menu(user_id), 'HTML', has_photo)

            elif data == 'support_stars':
                TelegramSystem.edit_message(chat_id, message_id,
                    t('stars_title', user_id) + "\n\n" + t('stars_desc', user_id),
                    ButtonSystem.stars_menu(user_id), 'HTML', has_photo)

            elif data.startswith('pay_stars_'):
                amount_str = data.replace('pay_stars_', '')
                if amount_str == 'custom':
                    TelegramSystem.send_message(chat_id, t('stars_custom', user_id))
                    StorageSystem.save_session(user_id, 'wait_input', 'pay_stars_custom')
                else:
                    amount = int(amount_str)
                    prices = [{'label': 'Stars', 'amount': amount}]
                    pay_text = t('pay_stars_btn', user_id) % amount
                    keyboard = json.dumps({'inline_keyboard': [[{'text': pay_text, 'pay': True}]]})
                    TelegramSystem.send_invoice(chat_id, t('stars_invoice_title', user_id),
                                               t('stars_invoice_desc', user_id) % amount,
                                               f"stars_{amount}", "XTR", prices, keyboard)

            elif data == 'user_settings':
                TelegramSystem.edit_message(chat_id, message_id, t('settings', user_id), ButtonSystem.user_settings_menu(user_id), 'HTML', has_photo)

            elif data == 'stats':
                BotBrain._show_user_stats(chat_id, message_id, user_id, has_photo)

            elif data == 'toggle_user_notif':
                user_data = StorageSystem.get_user_data(user_id) or {}
                from database import execute
                execute("UPDATE users SET notifications=? WHERE user_id=?",
                        (0 if user_data.get('notifications', 1) else 1, str(user_id)), commit=True)
                TelegramSystem.edit_message(chat_id, message_id, t('settings', user_id), ButtonSystem.user_settings_menu(user_id), 'HTML', has_photo)

            # ── Admin panel ──────────────────────────────────────────────
            elif data == 'admin_panel':
                BotBrain._handle_admin(chat_id, user_id, message_id, has_photo)

            elif data == 'manage_users':
                TelegramSystem.edit_message(chat_id, message_id, "🚫 <b>إدارة المستخدمين</b> ☃️🍃",
                                            ButtonSystem.user_management_menu(user_id), 'HTML', has_photo)

            elif data in ('ban_user', 'unban_user', 'restrict_user', 'unrestrict_user'):
                TelegramSystem.send_message(chat_id, "🆔 أرسل آيدي المستخدم المطلوب ☃️:")
                StorageSystem.save_session(user_id, 'wait_input', f'manage_{data}')

            elif data.startswith('res_'):
                duration = int(data.replace('res_', ''))
                target_id = StorageSystem.get_session(user_id, 'target_user')
                BotBrain._execute_user_action(user_id, 'manage_restrict_user', str(target_id), chat_id, message_id, duration)
                StorageSystem.clear_session(user_id)

            elif data == 'toggle_maintenance':
                status = StorageSystem.toggle_maintenance()
                msg = "✅ تم تفعيل وضع الصيانة ☃️" if status else "✅ تم تعطيل وضع الصيانة ☃️"
                TelegramSystem.answer_callback(callback['id'], msg, True)
                BotBrain._handle_admin(chat_id, user_id, message_id, has_photo)

            elif data == 'toggle_notifications':
                status = StorageSystem.toggle_notifications()
                msg = "✅ تم تفعيل المراقبة ☃️" if status else "✅ تم تعطيل المراقبة ☃️"
                TelegramSystem.answer_callback(callback['id'], msg, True)
                BotBrain._handle_admin(chat_id, user_id, message_id, has_photo)

            elif data == 'toggle_new_user_notif':
                status = StorageSystem.toggle_new_user_notif()
                msg = "✅ تم تفعيل إشعارات الدخول ☃️" if status else "✅ تم تعطيل إشعارات الدخول ☃️"
                TelegramSystem.answer_callback(callback['id'], msg, True)
                BotBrain._handle_admin(chat_id, user_id, message_id, has_photo)

            elif data == 'toggle_invite':
                status = StorageSystem.toggle_invite()
                msg = "✅ تم تفعيل نظام الدعوات ☃️" if status else "✅ تم تعطيل نظام الدعوات ☃️"
                TelegramSystem.answer_callback(callback['id'], msg, True)
                BotBrain._handle_admin(chat_id, user_id, message_id, has_photo)

            elif data == 'set_invite_count':
                TelegramSystem.send_message(chat_id, "🔢 أرسل عدد الدعوات المطلوب الجديد ☃️:")
                StorageSystem.save_session(user_id, 'wait_input', 'set_invite_count')

            elif data == 'ai_config':
                TelegramSystem.edit_message(chat_id, message_id, "🍃 إعدادات الذكاء الاصطناعي ☃️:",
                                            ButtonSystem.ai_config_menu(user_id), 'HTML', has_photo)

            elif data == 'set_sys_prompt':
                TelegramSystem.send_message(chat_id, "أرسل الـ System Prompt الجديد (يمكنك إرسال ملف .md) ☃️:")
                StorageSystem.save_session(user_id, 'wait_input', 'sys_prompt')

            elif data == 'set_temp':
                TelegramSystem.send_message(chat_id, "أرسل الـ Temperature الجديد (0.1 - 1.0) ☃️:")
                StorageSystem.save_session(user_id, 'wait_input', 'temp')

            elif data == 'clear_all_memories':
                MemorySystem.clear_all_histories()
                TelegramSystem.answer_callback(callback['id'], "✅ تم تفريغ جميع الذاكرات ☃️", True)

            elif data == 'detailed_stats':
                BotBrain._show_detailed_stats(chat_id, message_id, has_photo, 1)

            elif data == 'stats_p2':
                BotBrain._show_detailed_stats(chat_id, message_id, has_photo, 2)

            elif data == 'system_check':
                BotBrain._system_check(chat_id, message_id, has_photo)

            elif data == 'group_list':
                BotBrain._show_group_list(chat_id, message_id, user_id, has_photo)

            elif data in ('broadcast_users', 'broadcast_groups'):
                btype = data.replace('broadcast_', '')
                TelegramSystem.send_message(chat_id, f"📤 <b>بث {btype}</b> ☃️\n\nأرسل الرسالة التي تريد بثها...")
                StorageSystem.save_session(user_id, 'wait_input', data)

            elif data == 'stop_broadcast':
                StorageSystem.stop_broadcast()
                TelegramSystem.answer_callback(callback['id'], "🛑 تم إرسال طلب إيقاف البث...", True)

            elif data == 'broadcast_lang_menu':
                TelegramSystem.edit_message(chat_id, message_id, "🌐 <b>اختيار الفئة المستهدفة:</b> ☃️",
                                            ButtonSystem.broadcast_lang_menu(), 'HTML', has_photo)

            elif data.startswith('broadcast_lang_'):
                lang = data.replace('broadcast_lang_', '')
                StorageSystem.save_session(user_id, 'wait_input', data)
                TelegramSystem.send_message(chat_id, f"📝 <b>أرسل رسالة البث (للمستخدمين بـ {lang.upper()}):</b> ☃️",
                                            None, ButtonSystem.cancel_broadcast_menu(user_id))

            elif data == 'view_logs':
                logs = StorageSystem.get_logs(15)
                lines = [f"[{l['created_at']}] [{l['type']}] {l['details']}" for l in logs]
                log_text = "📜 <b>آخر 15 عملية:</b> ☃️\n\n<code>" + "\n".join(lines) + "</code>"
                TelegramSystem.edit_message(chat_id, message_id, log_text, ButtonSystem.admin_menu(user_id), 'HTML', has_photo)

            elif data == 'manage_characters':
                TelegramSystem.edit_message(chat_id, message_id, "🎭 <b>إدارة الشخصيات</b> ☃️",
                                            ButtonSystem.characters_manage_menu(user_id), 'HTML', has_photo)

            elif data == 'add_character':
                StorageSystem.save_session(user_id, 'wait_input', 'add_character_name')
                TelegramSystem.send_message(chat_id, "📛 أرسل اسم النموذج الجديد:")

            elif data.startswith('delete_character_'):
                char_id = data.replace('delete_character_', '')
                if char_id != 'default':
                    StorageSystem.delete_character(char_id)
                TelegramSystem.edit_message(chat_id, message_id, "✅ تم الحذف",
                                            ButtonSystem.characters_manage_menu(user_id), 'HTML', has_photo)

            elif data.startswith('edit_character_'):
                char_id = data.replace('edit_character_', '')
                BotBrain._edit_character_menu(chat_id, message_id, user_id, char_id, has_photo)

            elif data == 'manage_apis':
                TelegramSystem.edit_message(chat_id, message_id, "🔌 <b>إدارة APIs</b> ☃️",
                                            ButtonSystem.apis_manage_menu(user_id), 'HTML', has_photo)

            elif data == 'add_api':
                StorageSystem.save_session(user_id, 'wait_input', 'add_api_url')
                TelegramSystem.send_message(chat_id, "🔗 أرسل رابط API الكامل:")

            elif data.startswith('delete_api_'):
                idx = int(data.replace('delete_api_', ''))
                apis = StorageSystem.get_apis()
                if 0 <= idx < len(apis):
                    apis.pop(idx)
                    StorageSystem.save_apis(apis)
                TelegramSystem.edit_message(chat_id, message_id, "✅ تم حذف API",
                                            ButtonSystem.apis_manage_menu(user_id), 'HTML', has_photo)

            elif data == 'manage_force_channels':
                TelegramSystem.edit_message(chat_id, message_id, "📢 <b>الاشتراك الإجباري</b> ☃️",
                                            ButtonSystem.force_channels_menu(user_id), 'HTML', has_photo)

            elif data == 'add_force_channel':
                StorageSystem.save_session(user_id, 'wait_input', 'add_force_channel')
                TelegramSystem.send_message(chat_id, "📢 أرسل معرف القناة أو رابطها:")

            elif data.startswith('delete_fc_'):
                idx = int(data.replace('delete_fc_', ''))
                channels = StorageSystem.get_force_channels()
                if 0 <= idx < len(channels):
                    channels.pop(idx)
                    StorageSystem.save_force_channels(channels)
                TelegramSystem.edit_message(chat_id, message_id, "✅ تم حذف القناة",
                                            ButtonSystem.force_channels_menu(user_id), 'HTML', has_photo)

            elif data == 'force_channel_stats':
                stats = StorageSystem.get_force_channel_stats()
                channels = StorageSystem.get_force_channels()
                lines = []
                for ch_id, count in stats.items():
                    name = ch_id
                    for ch in channels:
                        if ch['identifier'] == ch_id:
                            name = ch.get('title', ch_id)
                            break
                    lines.append(f"• {name}: <code>{count}</code> مشترك")
                body = "\n".join(lines) if lines else t('no_channels', user_id)
                TelegramSystem.edit_message(chat_id, message_id,
                    t('force_channel_stats', user_id) + "\n\n" + body,
                    ButtonSystem.force_channels_menu(user_id), 'HTML', has_photo)

            elif data == 'verify_subscription':
                if BotBrain._check_force_subscription(chat_id, user_id):
                    TelegramSystem.edit_message(chat_id, message_id, t('subscribed', user_id),
                                                ButtonSystem.main_menu(user_id), 'HTML', has_photo)
                else:
                    TelegramSystem.answer_callback(callback['id'], "❌ لم تشترك بعد!", True)

            elif data == 'manage_admins':
                BotBrain._show_admins_manage(chat_id, message_id, user_id, has_photo, callback['id'])

            elif data == 'add_admin':
                StorageSystem.save_session(user_id, 'wait_input', 'add_admin_id')
                TelegramSystem.send_message(chat_id, "👤 أرسل آيدي المطور الجديد:")

            elif data.startswith('remove_admin_'):
                admin_uid = data.replace('remove_admin_', '')
                if StorageSystem.is_super_admin(user_id):
                    StorageSystem.remove_admin(admin_uid)
                BotBrain._show_admins_manage(chat_id, message_id, user_id, has_photo, callback['id'])

            elif data == 'retry_last':
                uid_key = str(user_id)
                now = time.time()
                last_retry = _retry_times.get(uid_key, 0)
                if now - last_retry < 40:
                    TelegramSystem.answer_callback(callback['id'], "⏳ انتظر قليلاً...", True)
                    return
                count = _retry_counts.get(uid_key, 0)
                if count >= 2:
                    _retry_counts.pop(uid_key, None)
                    _retry_times.pop(uid_key, None)
                    TelegramSystem.answer_callback(callback['id'], "❌ الخدمة غير متاحة حالياً، حاول لاحقاً.", True)
                    TelegramSystem.edit_message(chat_id, message_id,
                        "⚠️ الذكاء الاصطناعي غير متاح حالياً.\nيرجى المحاولة لاحقاً. 🕐",
                        json.dumps({'inline_keyboard': [[{'text': '🏠 القائمة الرئيسية', 'callback_data': 'main_menu'}]]}),
                        'HTML', has_photo)
                    return
                _retry_times[uid_key] = now
                _retry_counts[uid_key] = count + 1
                history = MemorySystem.get_history(chat_id, user_id, limit=20)
                last_msg = ''
                for msg in reversed(history):
                    if msg['role'] == 'user':
                        last_msg = msg['content']
                        break
                if last_msg:
                    threading.Thread(
                        target=BotBrain._handle_normal_message,
                        args=(chat_id, user_id, {'id': user_id}, last_msg,
                              {'message_id': message_id}, 'private'),
                        daemon=True
                    ).start()
                    _retry_counts.pop(uid_key, None)
                    _retry_times.pop(uid_key, None)
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
            elif data.startswith('set_character_'):
                char_id = data.replace('set_character_', '')
                chars = StorageSystem.get_characters()
                char_data = chars.get(char_id)
                if not char_data:
                    return
                is_vip = StorageSystem.is_vip(user_id)
                if (char_data.get('paid') and not is_vip
                        and not StorageSystem.has_purchased_character(user_id, char_id)
                        and not StorageSystem.is_admin(user_id)):
                    desc = char_data.get('description') or t('no_description', user_id)
                    msg = t('paid_character_intro', user_id) % (char_data['name'], char_data.get('price', 0), desc)
                    TelegramSystem.edit_message(chat_id, message_id, msg,
                                                BotBrain._paid_character_actions_menu(user_id, char_id, char_data),
                                                'HTML', has_photo)
                    return
                MemorySystem.set_character(chat_id, user_id, char_id)
                success_msg = t('char_set_success', user_id) % char_data['name']
                TelegramSystem.edit_message(chat_id, message_id, success_msg,
                                            ButtonSystem.main_menu(user_id), 'HTML', has_photo)

            elif data.startswith('buy_character_'):
                char_id = data.replace('buy_character_', '')
                char_data = StorageSystem.get_characters().get(char_id)
                if not char_data:
                    return
                prices = [{'label': 'Stars', 'amount': char_data.get('price', 1)}]
                pay_text = t('buy_char_btn', user_id) % (char_data['name'], char_data.get('price', 1))
                keyboard = json.dumps({'inline_keyboard': [[{'text': pay_text, 'pay': True}]]})
                TelegramSystem.send_invoice(chat_id, t('buy_char_title', user_id),
                                            t('buy_char_invoice_desc', user_id) % char_data['name'],
                                            f"buy_char_{char_id}", "XTR", prices, keyboard)

            elif data.startswith('whoami_character_'):
                char_id = data.replace('whoami_character_', '')
                char_data = StorageSystem.get_characters().get(char_id)
                if not char_data:
                    return
                TelegramSystem.edit_message(chat_id, message_id, t('character_whoami_loading', user_id), None, 'HTML', has_photo)
                messages_list = [
                    {'role': 'system', 'content': char_data.get('system_prompt', '')},
                    {'role': 'user', 'content': t('whoami_prompt', user_id)}
                ]
                api_resp = APISystem.call(messages_list, BOT_CONFIG['models']['normal'], user_id)
                if api_resp.get('error'):
                    TelegramSystem.edit_message(chat_id, message_id, t('model_fail_error', user_id),
                                                BotBrain._paid_character_actions_menu(user_id, char_id, char_data),
                                                'HTML', has_photo)
                    return
                reply_text = api_resp['response']
                lines = reply_text.split('\n')[:4]
                short = '\n'.join(lines)
                if len(reply_text.split('\n')) > 4:
                    short += '\n...'
                desc_msg = t('paid_character_intro', user_id) % (char_data['name'], char_data.get('price', 0), short)
                TelegramSystem.edit_message(chat_id, message_id, desc_msg,
                                            BotBrain._paid_character_actions_menu(user_id, char_id, char_data),
                                            'HTML', has_photo)

            elif data == 'manage_vip':
                TelegramSystem.edit_message(chat_id, message_id, "💎 <b>إدارة VIP</b> ☃️",
                                            ButtonSystem.vip_manage_menu(user_id), 'HTML', has_photo)

            elif data == 'vip_grant':
                StorageSystem.save_session(user_id, 'wait_input', 'vip_grant_id')
                TelegramSystem.send_message(chat_id, "🆔 أرسل آيدي المستخدم لمنحه VIP دائم:")

            elif data == 'vip_grant_temp':
                StorageSystem.save_session(user_id, 'wait_input', 'vip_grant_temp_id')
                TelegramSystem.send_message(chat_id, "🆔 أرسل آيدي المستخدم لمنحه VIP مؤقت:")

            elif data == 'vip_remove':
                StorageSystem.save_session(user_id, 'wait_input', 'vip_remove_id')
                TelegramSystem.send_message(chat_id, "🆔 أرسل آيدي المستخدم لإزالة VIP:")

            elif data == 'vip_list':
                vips = StorageSystem.get_vip_users()
                text_body = "📋 <b>قائمة مستخدمي VIP</b> ☃️\n\n"
                if not vips:
                    text_body += "لا يوجد مستخدمين."
                else:
                    for uid, vdata in vips.items():
                        exp = datetime.fromtimestamp(vdata['expires']).strftime('%Y-%m-%d %H:%M') if vdata.get('expires') else 'دائم'
                        text_body += f"• <code>{uid}</code> - ينتهي: {exp}\n"
                TelegramSystem.edit_message(chat_id, message_id, text_body,
                                            ButtonSystem.vip_manage_menu(user_id), 'HTML', has_photo)

            elif data.startswith('vip_dur_'):
                dur = int(data.replace('vip_dur_', ''))
                target_id = StorageSystem.get_session(user_id, 'vip_temp_target')
                if not target_id:
                    TelegramSystem.answer_callback(callback['id'], "❌ انتهت الجلسة", True)
                    return
                StorageSystem.grant_vip(target_id, dur)
                StorageSystem.clear_session(user_id)
                TelegramSystem.send_message(chat_id, t('vip_granted', user_id) % (int(target_id), target_id),
                                            None, ButtonSystem.vip_manage_menu(user_id))

            elif data == 'customize_buttons':
                TelegramSystem.edit_message(chat_id, message_id, t('customize_buttons_title', user_id),
                                            ButtonSystem.customize_buttons_menu(user_id), 'HTML', has_photo)

            elif data == 'add_button':
                StorageSystem.save_session(user_id, 'wait_input', 'add_btn_0')
                TelegramSystem.send_message(chat_id, t('btn_add_prompt', user_id))

            elif data == 'reset_buttons':
                StorageSystem.save_button_customization('main_menu', None)
                TelegramSystem.edit_message(chat_id, message_id, "✅ تم إعادة التعيين",
                                            ButtonSystem.customize_buttons_menu(user_id), 'HTML', has_photo)

            elif data.startswith('delete_btn_'):
                parts = data.split('_')
                row_i, btn_i = int(parts[2]), int(parts[3])
                custom = StorageSystem.get_button_customization('main_menu')
                if custom and 0 <= row_i < len(custom.get('rows', [])):
                    row = custom['rows'][row_i]
                    if 0 <= btn_i < len(row):
                        row.pop(btn_i)
                    if not row:
                        custom['rows'].pop(row_i)
                    StorageSystem.save_button_customization('main_menu', custom)
                TelegramSystem.edit_message(chat_id, message_id, "✅ تم حذف الزر",
                                            ButtonSystem.customize_buttons_menu(user_id), 'HTML', has_photo)
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
            elif data.startswith('edit_btn_'):
                parts = data.split('_')
                row_i, btn_i = parts[2], parts[3]
                StorageSystem.save_session(user_id, 'wait_input', f'edit_btn_{row_i}_{btn_i}')
                TelegramSystem.send_message(chat_id, t('btn_edit_prompt', user_id))

            elif data.startswith('editchar_name_'):
                char_id = data.replace('editchar_name_', '')
                StorageSystem.save_session(user_id, 'wait_input', f'edit_char_{char_id}_name')
                TelegramSystem.send_message(chat_id, "📝 أرسل الاسم الجديد للنموذج:")

            elif data.startswith('editchar_price_'):
                char_id = data.replace('editchar_price_', '')
                StorageSystem.save_session(user_id, 'wait_input', f'edit_char_{char_id}_price')
                TelegramSystem.send_message(chat_id, "💰 أرسل السعر الجديد بالنجوم (رقم، 0 = مجاني):")

            elif data.startswith('editchar_prompt_'):
                char_id = data.replace('editchar_prompt_', '')
                StorageSystem.save_session(user_id, 'wait_input', f'edit_char_{char_id}_prompt')
                TelegramSystem.send_message(chat_id, "📋 أرسل الـ System Prompt الجديد (نص أو ملف .md):")

            elif data.startswith('editchar_desc_'):
                char_id = data.replace('editchar_desc_', '')
                StorageSystem.save_session(user_id, 'wait_input', f'edit_char_{char_id}_desc')
                TelegramSystem.send_message(chat_id, "📄 أرسل الوصف الجديد للنموذج:")

            elif data.startswith('editchar_apis_'):
                char_id = data.replace('editchar_apis_', '')
                StorageSystem.save_session(user_id, 'wait_input', f'edit_char_{char_id}_apis')
                TelegramSystem.send_message(chat_id, "🔌 أرسل روابط APIs مفصولة بفاصلة (اتركه فارغاً للاستخدام العام):")

        except Exception as e:
            logger.exception(f"[BotBrain] Callback error: {e}")

    # ─── Payment ──────────────────────────────────────────────────────────

    @staticmethod
    def _handle_payment_success(message: dict):
        user_id = message['from']['id']
        chat_id = message['chat']['id']
        payload = message['successful_payment']['invoice_payload']
        amount = message['successful_payment']['total_amount']

        if payload.startswith('buy_char_'):
            char_id = payload.replace('buy_char_', '')
            StorageSystem.add_purchased_character(user_id, char_id)
            chars = StorageSystem.get_characters()
            char_data = chars.get(char_id, {'name': 'نموذج'})
            TelegramSystem.send_message(chat_id, t('character_buy_success', user_id),
                                        message['message_id'], ButtonSystem.main_menu(user_id))
            admin_notif = (
                f"💰 <b>شراء نموذج!</b> ☃️\n\n"
                f"👤 المستخدم: <code>{user_id}</code>\n"
                f"🎭 النموذج: {char_data['name']}\n"
                f"⭐ المبلغ: {amount} نجمة"
            )
            TelegramSystem.send_message(BOT_CONFIG['admin_id'], admin_notif)
        else:
            TelegramSystem.send_message(chat_id, t('stars_success', user_id) % amount,
                                        message['message_id'], ButtonSystem.main_menu(user_id))
            fname = message['from'].get('first_name', 'مجهول')
            admin_notif = (
                f"💰 <b>تبرع جديد!</b> ☃️\n\n"
                f"👤 من: {fname}\n"
                f"🆔 الآيدي: <code>{user_id}</code>\n"
                f"⭐ المبلغ: {amount} نجمة"
            )
            TelegramSystem.send_message(BOT_CONFIG['admin_id'], admin_notif)

    # ─── Normal message ───────────────────────────────────────────────────

    @staticmethod
    def _handle_normal_message(chat_id, user_id, user, text, message, chat_type):
        uid_key = str(user_id)
        lock = _get_user_lock(uid_key)

        if not lock.acquire(blocking=False):
            return
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
        try:
            msg_id = message.get('message_id')
            loading_id = TelegramSystem.send_animated_waiting(chat_id, msg_id, user_id)
            TelegramSystem.send_typing(chat_id)

            message_data = MemorySystem.build_messages(chat_id, user_id, user, {}, text)
            api_response = BotBrain._call_api_with_retry(message_data['messages'], message_data['model'], user_id)

            TelegramSystem.remove_loading(chat_id)

            if api_response.get('error'):
                err_msg = ("⚠️ " + (api_response.get('message') or "فشل الاتصال بالذكاء الاصطناعي.")
                           + "\n\n<i>يمكنك الضغط على الزر أدناه للمحاولة مرة أخرى.</i> ☃️")
                retry_kb = json.dumps({'inline_keyboard': [
                    [{'text': t('retry_btn', user_id), 'callback_data': 'retry_last', 'style': 'primary'}],
                    [{'text': '🏠 القائمة الرئيسية', 'callback_data': 'main_menu'}]
                ]})
                TelegramSystem.send_message(chat_id, err_msg, msg_id, retry_kb)
                return

            MemorySystem.update_history(chat_id, user_id, text, 'user')
            bot_reply = api_response['response']
            thinking = api_response.get('thinking', '')
            parts = OutputSystem.organize_response(bot_reply)
            OutputSystem.send_organized_response(chat_id, parts, msg_id, thinking, user_id)
            clean_reply = re.sub(r'<think>[\s\S]*?</think>', '', bot_reply)
            MemorySystem.update_history(chat_id, user_id, html.unescape(re.sub(r'<[^>]+>', '', clean_reply)), 'assistant')

        finally:
            lock.release()

    # ─── Media message ────────────────────────────────────────────────────
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
    @staticmethod
    def _handle_media_message(chat_id, user_id, user, message, chat_type):
        uid_key = str(user_id)
        lock = _get_user_lock(uid_key)
        if not lock.acquire(blocking=False):
            return

        try:
            msg_id = message.get('message_id')
            caption = message.get('caption', '')
            file_id, file_name, file_size = '', 'file', 0

            if 'document' in message:
                doc = message['document']
                file_id = doc['file_id']
                file_name = doc.get('file_name', 'document')
                file_size = doc.get('file_size', 0)
            elif 'photo' in message:
                photo = message['photo'][-1]
                file_id = photo['file_id']
                file_name = 'photo.jpg'
                file_size = photo.get('file_size', 0)

            file_url = TelegramSystem.get_file(file_id)
            ai_text = f"المستخدم أرسل ملفاً:\nاسم الملف: {file_name}\nحجم الملف: {file_size} bytes\n"

            if file_url and 'document' in message and file_size < 100000:
                content = TelegramSystem.download_file(file_url)
                if content:
                    ai_text += f"\n---\n{content.decode('utf-8', errors='replace')}\n---\n"

            if not caption:
                TelegramSystem.send_message(chat_id, t('file_analyze_ask', user_id) % file_name, msg_id)
                MemorySystem.update_history(chat_id, user_id, f"[File Sent: {file_name}] (Waiting for instruction)", 'user')
                MemorySystem.update_history(chat_id, user_id, ai_text, 'system')
                return

            ai_text += f"رسالة المستخدم المرفقة: {caption}"
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
            loading_id = TelegramSystem.send_animated_waiting(chat_id, msg_id, user_id)
            TelegramSystem.send_typing(chat_id)
            message_data = MemorySystem.build_messages(chat_id, user_id, user, {}, ai_text)
            api_response = BotBrain._call_api_with_retry(message_data['messages'], message_data['model'], user_id)
            TelegramSystem.remove_loading(chat_id)

            if api_response.get('error'):
                err_msg = "⚠️ " + (api_response.get('message') or "فشل الاتصال.") + " ☃️"
                retry_kb = json.dumps({'inline_keyboard': [
                    [{'text': t('retry_btn', user_id), 'callback_data': 'retry_last', 'style': 'primary'}]
                ]})
                TelegramSystem.send_message(chat_id, err_msg, msg_id, retry_kb)
                return

            MemorySystem.update_history(chat_id, user_id, f"[File: {file_name}] {caption}", 'user')
            bot_reply = api_response['response']
            thinking = api_response.get('thinking', '')
            parts = OutputSystem.organize_response(bot_reply)
            OutputSystem.send_organized_response(chat_id, parts, msg_id, thinking, user_id)
            clean_reply = re.sub(r'<think>[\s\S]*?</think>', '', bot_reply)
            MemorySystem.update_history(chat_id, user_id, html.unescape(re.sub(r'<[^>]+>', '', clean_reply)), 'assistant')

        finally:
            lock.release()

    # ─── Broadcast ────────────────────────────────────────────────────────

    @staticmethod
    def _execute_broadcast(admin_id, btype: str, msg_text: str, chat_id, msg_id):
        StorageSystem.clear_broadcast_stop()
        StorageSystem.log_action("BROADCAST_START", {"admin_id": str(admin_id), "type": btype})

        if btype.startswith('broadcast_lang_'):
            target_lang = btype.replace('broadcast_lang_', '')
            all_users = StorageSystem.get_all_users()
            targets = {uid: u for uid, u in all_users.items() if u.get('language', 'ar') == target_lang}
            type_display = f"بث لغة ({target_lang.upper()})"
        elif btype == 'broadcast_groups':
            targets = StorageSystem.get_groups()
            type_display = "بث للمجموعات"
        else:
            targets = StorageSystem.get_all_users()
            type_display = "بث عام للمستخدمين"

        total = len(targets)
        sent = 0
        failed = 0
        processed = 0

        status_res = TelegramSystem.send_message(
            chat_id,
            f"⏳ <b>بدء {type_display}...</b> ☃️\n\n📊 التقدم: 0/{total}\n✅ نجاح: 0\n❌ فشل: 0",
            msg_id, ButtonSystem.cancel_broadcast_menu(admin_id)
        )
        status_id = None
        if status_res and status_res.get('ok'):
            status_id = status_res['result']['message_id']

        broadcast_msg = msg_text + "\n\n☃️ • <b> @WormGpaBoT</b>"

        for uid in list(targets.keys()):
            processed += 1
            if StorageSystem.is_broadcast_stopped():
                if status_id:
                    TelegramSystem.edit_message(chat_id, status_id,
                        f"🛑 <b>تم إيقاف البث!</b> ☃️\n\n📊 النهائي:\n✅ {sent}\n❌ {failed}\n🦠 {processed}/{total}",
                        ButtonSystem.admin_menu(admin_id))
                return
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
            res = TelegramSystem.send_message(uid, broadcast_msg, None, None, 'HTML')
            if res and res.get('ok'):
                sent += 1
            else:
                failed += 1

            if processed % 15 == 0 and status_id:
                TelegramSystem.edit_message(chat_id, status_id,
                    f"⏳ <b>البث جارٍ...</b> ☃️\n\n📊 {processed}/{total}\n✅ {sent}\n❌ {failed}",
                    ButtonSystem.cancel_broadcast_menu(admin_id))

            time.sleep(0.05)
            if processed % 100 == 0:
                time.sleep(1)

        if status_id:
            TelegramSystem.edit_message(chat_id, status_id,
                f"✅ <b>اكتمل البث!</b> ☃️\n\n📊 الإحصائيات:\n✅ نجاح: {sent}\n❌ فشل: {failed}\n👥 الإجمالي: {total}",
                ButtonSystem.admin_menu(admin_id))
        StorageSystem.log_action("BROADCAST_END", {"admin_id": str(admin_id), "sent": sent, "failed": failed})

    # ─── User action ──────────────────────────────────────────────────────

    @staticmethod
    def _execute_user_action(admin_id, session: str, target_id: str, chat_id, msg_id, duration: int = 0):
        action = session.replace('manage_', '')
        if not target_id.isdigit():
            TelegramSystem.send_message(chat_id, "❌ <b>آيدي غير صالح!</b> ☃️", msg_id, ButtonSystem.admin_menu(admin_id))
            return
        if not StorageSystem.get_user_data(target_id):
            TelegramSystem.send_message(chat_id, t('admin_not_found', admin_id), msg_id, ButtonSystem.admin_menu(admin_id))
            return
        if action in ('ban_user', 'unban_user', 'restrict_user', 'unrestrict_user'):
            StorageSystem.set_user_status(target_id, action.replace('_user', ''), duration)
            past = {'ban_user': '🚫 تم حظر', 'unban_user': '✅ تم فك حظر',
                    'restrict_user': '⚠️ تم تقييد', 'unrestrict_user': '🔓 تم فك تقييد'}
            msg = f"{past.get(action, '✅')} المستخدم <code>{target_id}</code> ☃️"
            TelegramSystem.send_message(chat_id, msg, msg_id, ButtonSystem.admin_menu(admin_id))
            TelegramSystem.send_message(target_id, t('banned_msg' if action == 'ban_user' else 'restricted_msg', target_id))

    # ─── Internal helpers ─────────────────────────────────────────────────

    @staticmethod
    def _call_api_with_retry(messages: list, model: str, user_id, max_retries: int = 3) -> dict:
        last = {}
        for attempt in range(1, max_retries + 1):
            resp = APISystem.call(messages, model, user_id)
            if not resp.get('error'):
                return resp
            last = resp
            if attempt < max_retries:
                time.sleep(2 ** (attempt - 1))
        return last

    @staticmethod
    def _handle_start(chat_id, user, message_id):
        user_id = user['id']
        welcome = t('welcome', user_id) % (user.get('first_name', ''), BOT_CONFIG['bot_name'])
        keyboard = ButtonSystem.main_menu(user_id)
        if __import__('os').path.exists('worm.png'):
            res = TelegramSystem.send_photo(chat_id, 'worm.png', welcome, message_id, keyboard, True)
            if not res or not res.get('ok'):
                TelegramSystem.send_message(chat_id, welcome, message_id, keyboard)
        else:
            TelegramSystem.send_message(chat_id, welcome, message_id, keyboard)
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
    @staticmethod
    def _handle_admin(chat_id, user_id, message_id, has_photo=False):
        if not StorageSystem.is_admin(user_id):
            return
        stats = StorageSystem.get_stats()
        panel = (
            f"👑 <b>لوحة التحكم</b> 😎\n\n"
            f"📈 <b>نظرة سريعة:</b>\n"
            f"• 👥 المستخدمون: {stats['total_users']}\n"
            f"• 💬 الرسائل اليوم: {stats['messages_today']}\n"
            f"• 👥 المجموعات: {stats['total_groups']}\n"
            f"• ⭐ التقييم: {stats['avg_rating']}\n\n"
            f"🎮 <b>أدوات التحكم:</b> ☃️🍃"
        )
        res = TelegramSystem.edit_message(chat_id, message_id, panel, ButtonSystem.admin_menu(user_id), 'HTML', has_photo)
        if not res or not res.get('ok'):
            TelegramSystem.send_message(chat_id, panel, None, ButtonSystem.admin_menu(user_id))

    @staticmethod
    def _show_character_menu(chat_id, user_id, message_id, has_photo=False):
        TelegramSystem.edit_message(chat_id, message_id, t('model_menu_text', user_id),
                                    ButtonSystem.character_menu(user_id), 'HTML', has_photo)

    @staticmethod
    def _show_detailed_stats(chat_id, message_id, has_photo=False, page: int = 1):
        stats = StorageSystem.get_stats()
        import platform
        if page == 1:
            msg = (
                f"📊 <b>الرادار: إحصائيات (1/2)</b> ☃️\n\n"
                f"👥 <b>المستخدمين:</b>\n• الإجمالي: <code>{stats['total_users']}</code>\n"
                f"• النشطين اليوم: <code>{stats['active_today']}</code>\n\n"
                f"🌐 <b>اللغات:</b>\n"
                f"• العربية: <code>{stats['lang_stats']['ar']}</code>\n"
                f"• الإنجليزية: <code>{stats['lang_stats']['en']}</code>\n"
                f"• الروسية: <code>{stats['lang_stats']['ru']}</code>\n\n"
                f"🏘 <b>المجموعات:</b>\n• الإجمالي: <code>{stats['total_groups']}</code>\n"
                f"• إجمالي الأعضاء: <code>{stats['total_group_members']}</code>\n\n"
                f"💬 <b>النشاط:</b>\n• رسائل اليوم: <code>{stats['messages_today']}</code>\n"
                f"• التقييمات: <code>{stats['total_ratings']}</code> (<code>{stats['avg_rating']}</code> ⭐)"
            )
            keyboard = json.dumps({'inline_keyboard': [
                [{'text': 'الصفحة التالية ➡️', 'callback_data': 'stats_p2'}],
                [{'text': '🔙 الرجوع', 'callback_data': 'admin_panel'}]
            ]})
        else:
            import sys, os
            py_ver = sys.version.split()[0]
            now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            msg = (
                f"📊 <b>الرادار: إحصائيات النظام (2/2)</b> ☃️\n\n"
                f"💻 <b>النظام:</b>\n• إصدار Python: <code>{py_ver}</code>\n"
                f"• نظام التشغيل: <code>{platform.system()}</code>\n\n"
                f"⏰ <b>الوقت الحالي:</b> {now_str}"
            )
            keyboard = json.dumps({'inline_keyboard': [
                [{'text': '⬅️ الصفحة السابقة', 'callback_data': 'detailed_stats'}],
                [{'text': '🔙 الرجوع', 'callback_data': 'admin_panel'}]
            ]})
        TelegramSystem.edit_message(chat_id, message_id, msg, keyboard, 'HTML', has_photo)

    @staticmethod
    def _system_check(chat_id, message_id, has_photo=False):
        start = time.time()
        api_res = APISystem.call([{'role': 'user', 'content': 'ping'}],
                                 BOT_CONFIG['models']['normal'], BOT_CONFIG['admin_id'])
        latency = round(time.time() - start, 2)
        status = "🔴 Error" if api_res.get('error') else "🟢 OK"
        msg = (f"🔍 <b>System Check</b> ☃️\n\n• API Status: {status}\n• Latency: {latency}s\n"
               f"• Time: {datetime.now().strftime('%H:%M:%S')}")
        TelegramSystem.edit_message(chat_id, message_id, msg, ButtonSystem.admin_menu(BOT_CONFIG['admin_id']), 'HTML', has_photo)

    @staticmethod
    def _show_group_list(chat_id, message_id, user_id, has_photo=False):
        groups = StorageSystem.get_groups()
        msg = "🏘 <b>قائمة المجموعات</b> ☃️\n\n"
        if not groups:
            msg += "لا توجد مجموعات حالياً."
        else:
            for gid, g in groups.items():
                msg += f"• {g.get('title', 'N/A')} (<code>{gid}</code>) - 👥 {g.get('member_count', 0)}\n"
        TelegramSystem.edit_message(chat_id, message_id, msg, ButtonSystem.admin_menu(user_id), 'HTML', has_photo)
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
    @staticmethod
    def _show_admins_manage(chat_id, message_id, user_id, has_photo=False, callback_id=None):
        if not StorageSystem.is_super_admin(user_id):
            if callback_id:
                TelegramSystem.answer_callback(callback_id, "فقط المطور الرئيسي يمكنه إدارة المطورين", True)
            return
        admins = StorageSystem.get_admins()
        keyboard_data = {'inline_keyboard': []}
        for admin_uid in admins:
            if admin_uid == str(BOT_CONFIG['admin_id']):
                continue
            keyboard_data['inline_keyboard'].append([
                {'text': f"👤 {admin_uid}", 'callback_data': 'ignore'},
                {'text': '❌ إزالة', 'callback_data': f'remove_admin_{admin_uid}'}
            ])
        keyboard_data['inline_keyboard'].append([{'text': '➕ إضافة مطور', 'callback_data': 'add_admin'}])
        keyboard_data['inline_keyboard'].append([{'text': '🔙', 'callback_data': 'admin_panel'}])
        TelegramSystem.edit_message(chat_id, message_id, "👥 <b>إدارة المطورين</b> ☃️",
                                    json.dumps(keyboard_data), 'HTML', has_photo)

    @staticmethod
    def _show_user_stats(chat_id, message_id, user_id, has_photo=False):
        user_data = StorageSystem.get_user_data(user_id) or {}
        status = StorageSystem.get_user_status(user_id)
        status_display = "نشط ✅" if status == 'active' else "مقيد ⚠️"
        vip_status = "💎 VIP" if StorageSystem.is_vip(user_id) else "عادي"
        msg = (
            f"📊 <b>إحصائياتك</b>\n\n"
            f"• عدد الرسائل: {user_data.get('message_count', 0)}\n"
            f"• الحالة: {status_display}\n"
            f"• اللغة: {(user_data.get('language', 'ar') or 'ar').upper()}\n"
            f"• الصلاحية: {vip_status}\n"
            f"• أول استخدام: {user_data.get('first_seen', 'N/A')}"
        )
        TelegramSystem.edit_message(chat_id, message_id, msg, ButtonSystem.user_settings_menu(user_id), 'HTML', has_photo)

    @staticmethod
    def _edit_character_menu(chat_id, message_id, user_id, char_id: str, has_photo=False):
        chars = StorageSystem.get_characters()
        char = chars.get(char_id)
        if not char:
            return
        paid_tag = "مدفوع ✅" if char.get('paid') else "مجاني"
        enabled_tag = "مفعل ✅" if char.get('enabled') else "معطل ❌"
        msg = (
            f"🎭 <b>تعديل: {char['name']}</b>\n\n"
            f"• الحالة: {enabled_tag}\n"
            f"• النوع: {paid_tag}\n"
            f"• السعر: {char.get('price', 0)} ⭐\n"
            f"• الوصف: {char.get('description') or 'لا يوجد'}"
        )
        keyboard = {'inline_keyboard': [
            [{'text': "📝 اسم", 'callback_data': f"editchar_name_{char_id}"},
             {'text': "💰 سعر", 'callback_data': f"editchar_price_{char_id}"}],
            [{'text': "📋 Prompt", 'callback_data': f"editchar_prompt_{char_id}"},
             {'text': "📄 وصف", 'callback_data': f"editchar_desc_{char_id}"}],
            [{'text': "🔌 APIs خاصة", 'callback_data': f"editchar_apis_{char_id}"}],
            [{'text': "🔙", 'callback_data': 'manage_characters'}]
        ]}
        TelegramSystem.edit_message(chat_id, message_id, msg, json.dumps(keyboard), 'HTML', has_photo)
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️