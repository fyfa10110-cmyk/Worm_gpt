import time
import json
from datetime import datetime
from database import execute, executemany, j_load, j_dump, get_conn
from config import BOT_CONFIG
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️

class StorageSystem:

    # ─── Users ───────────────────────────────────────────────────────────

    @staticmethod
    def save_user_info(user_id, user_data: dict) -> bool:
        user_id = str(user_id)
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        existing = execute(
            "SELECT first_seen, message_count, language, status, restrict_until, bio, first_name, last_name, username FROM users WHERE user_id=?",
            (user_id,), fetchone=True
        )
        is_new = existing is None
        if is_new:
            execute("""
                INSERT INTO users (user_id, first_name, last_name, username, language, status,
                    restrict_until, message_count, first_seen, last_seen, bio, chat_type)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """, (
                user_id,
                user_data.get('first_name', ''),
                user_data.get('last_name', ''),
                user_data.get('username', ''),
                'ar',
                'active', 0, 1, now, now,
                user_data.get('bio', ''),
                user_data.get('chat_type', 'private')
            ), commit=True)
            StorageSystem.log_action("NEW_USER", {"user_id": user_id, "name": user_data.get('first_name', '')})
            StorageSystem.update_daily_stats(new_user=True)
        else:
            execute("""
                UPDATE users SET first_name=?, last_name=?, username=?, last_seen=?,
                    message_count=message_count+1
                WHERE user_id=?
            """, (
                user_data.get('first_name', existing['first_name']),
                user_data.get('last_name', existing['last_name']),
                user_data.get('username', existing['username']),
                now, user_id
            ), commit=True)
            StorageSystem.update_daily_stats(new_user=False)
        return is_new

    @staticmethod
    def get_user_data(user_id) -> dict | None:
        row = execute("SELECT * FROM users WHERE user_id=?", (str(user_id),), fetchone=True)
        return dict(row) if row else None

    @staticmethod
    def get_user_lang(user_id) -> str:
        if user_id is None:
            return 'ar'
        row = execute("SELECT language FROM users WHERE user_id=?", (str(user_id),), fetchone=True)
        return row['language'] if row else 'ar'

    @staticmethod
    def set_user_lang(user_id, lang: str):
        execute("UPDATE users SET language=? WHERE user_id=?", (lang, str(user_id)), commit=True)

    @staticmethod
    def get_user_status(user_id) -> str:
        row = execute("SELECT status, restrict_until FROM users WHERE user_id=?", (str(user_id),), fetchone=True)
        if not row:
            return 'active'
        status = row['status']
        until = row['restrict_until'] or 0
        if status == 'restricted' and until > 0 and time.time() >= until:
            execute("UPDATE users SET status='active', restrict_until=0 WHERE user_id=?", (str(user_id),), commit=True)
            return 'active'
        return status

    @staticmethod
    def set_user_status(user_id, status: str, duration: int = 0) -> bool:
        user_id = str(user_id)
        row = execute("SELECT user_id FROM users WHERE user_id=?", (user_id,), fetchone=True)
        if not row:
            return False
        if status in ('active', 'unrestrict_user', 'unban_user'):
            execute("UPDATE users SET status='active', restrict_until=0 WHERE user_id=?", (user_id,), commit=True)
        else:
            until = (int(time.time()) + duration) if (status == 'restricted' and duration > 0) else 0
            execute("UPDATE users SET status=?, restrict_until=? WHERE user_id=?", (status, until, user_id), commit=True)
        return True

    @staticmethod
    def get_all_users() -> dict:
        rows = execute("SELECT * FROM users", fetchall=True)
        return {str(r['user_id']): dict(r) for r in rows} if rows else {}

    @staticmethod
    def save_group_info(group_id, group_data: dict):
        group_id = str(group_id)
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        execute("""
            INSERT OR REPLACE INTO groups_table (group_id, title, username, type, added_by, added_date, member_count)
            VALUES (?,?,?,?,?,?,?)
        """, (
            group_id,
            group_data.get('title', ''),
            group_data.get('username', ''),
            group_data.get('type', 'group'),
            str(group_data.get('added_by', '')),
            now,
            group_data.get('member_count', 0)
        ), commit=True)

    @staticmethod
    def get_group_data(group_id) -> dict | None:
        row = execute("SELECT * FROM groups_table WHERE group_id=?", (str(group_id),), fetchone=True)
        return dict(row) if row else None

    @staticmethod
    def get_groups() -> dict:
        rows = execute("SELECT * FROM groups_table", fetchall=True)
        return {str(r['group_id']): dict(r) for r in rows} if rows else {}

    # ─── Sessions ─────────────────────────────────────────────────────────

    @staticmethod
    def save_session(user_id, key: str, value):
        execute(
            "INSERT OR REPLACE INTO sessions(user_id, key, value) VALUES(?,?,?)",
            (str(user_id), key, j_dump(value) if not isinstance(value, str) else value),
            commit=True
        )

    @staticmethod
    def get_session(user_id, key: str):
        row = execute("SELECT value FROM sessions WHERE user_id=? AND key=?", (str(user_id), key), fetchone=True)
        if not row:
            return None
        try:
            return json.loads(row['value'])
        except Exception:
            return row['value']

    @staticmethod
    def clear_session(user_id):
        execute("DELETE FROM sessions WHERE user_id=?", (str(user_id),), commit=True)

    # ─── Config ───────────────────────────────────────────────────────────

    @staticmethod
    def set_config(key: str, value):
        execute("INSERT OR REPLACE INTO config(key,value) VALUES(?,?)", (key, j_dump(value)), commit=True)

    @staticmethod
    def get_config(key: str, default=None):
        row = execute("SELECT value FROM config WHERE key=?", (key,), fetchone=True)
        if not row:
            return default
        return j_load(row['value'], default)

    @staticmethod
    def is_maintenance() -> bool:
        return bool(StorageSystem.get_config('maintenance_mode', False))

    @staticmethod
    def toggle_maintenance() -> bool:
        current = StorageSystem.is_maintenance()
        StorageSystem.set_config('maintenance_mode', not current)
        return not current

    @staticmethod
    def is_notifications_enabled() -> bool:
        return bool(StorageSystem.get_config('admin_notifications', True))

    @staticmethod
    def toggle_notifications() -> bool:
        current = StorageSystem.is_notifications_enabled()
        StorageSystem.set_config('admin_notifications', not current)
        return not current

    @staticmethod
    def is_new_user_notif_enabled() -> bool:
        return bool(StorageSystem.get_config('new_user_notif', True))

    @staticmethod
    def toggle_new_user_notif() -> bool:
        current = StorageSystem.is_new_user_notif_enabled()
        StorageSystem.set_config('new_user_notif', not current)
        return not current

    @staticmethod
    def is_invite_enabled() -> bool:
        return bool(StorageSystem.get_config('invite_mode', False))

    @staticmethod
    def toggle_invite() -> bool:
        current = StorageSystem.is_invite_enabled()
        StorageSystem.set_config('invite_mode', not current)
        return not current

    @staticmethod
    def get_invite_count() -> int:
        return int(StorageSystem.get_config('invite_count', 2))

    @staticmethod
    def set_invite_count(count):
        StorageSystem.set_config('invite_count', int(count))

    # ─── Broadcast Stop ───────────────────────────────────────────────────

    @staticmethod
    def stop_broadcast():
        execute("UPDATE broadcast_stop SET stopped=1 WHERE id=1", commit=True)

    @staticmethod
    def is_broadcast_stopped() -> bool:
        row = execute("SELECT stopped FROM broadcast_stop WHERE id=1", fetchone=True)
        return bool(row['stopped']) if row else False

    @staticmethod
    def clear_broadcast_stop():
        execute("UPDATE broadcast_stop SET stopped=0 WHERE id=1", commit=True)

    # ─── Stats & Ratings ──────────────────────────────────────────────────

    @staticmethod
    def update_daily_stats(new_user: bool = False):
        date = datetime.now().strftime('%Y-%m-%d')
        if new_user:
            execute("""
                INSERT INTO daily_stats(date, messages, new_users) VALUES(?,1,1)
                ON CONFLICT(date) DO UPDATE SET messages=messages+1, new_users=new_users+1
            """, (date,), commit=True)
        else:
            execute("""
                INSERT INTO daily_stats(date, messages, new_users) VALUES(?,1,0)
                ON CONFLICT(date) DO UPDATE SET messages=messages+1
            """, (date,), commit=True)

    @staticmethod
    def save_rating(user_id, rating: int):
        execute(
            "INSERT OR REPLACE INTO ratings(user_id, rating, rated_at) VALUES(?,?,?)",
            (str(user_id), rating, datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            commit=True
        )

    @staticmethod
    def get_average_rating() -> float:
        row = execute("SELECT AVG(rating) as avg FROM ratings", fetchone=True)
        return round(row['avg'] or 0, 1)

    @staticmethod
    def get_stats() -> dict:
        users = StorageSystem.get_all_users()
        groups = StorageSystem.get_groups()
        lang_stats = {'ar': 0, 'en': 0, 'ru': 0}
        active_count = 0
        now = time.time()
        for u in users.values():
            lang = u.get('language', 'ar')
            if lang in lang_stats:
                lang_stats[lang] += 1
            try:
                last_seen = datetime.strptime(u.get('last_seen', ''), '%Y-%m-%d %H:%M:%S').timestamp()
                if now - last_seen < 86400:
                    active_count += 1
            except Exception:
                pass
        total_members = sum(g.get('member_count', 0) for g in groups.values())
        today = datetime.now().strftime('%Y-%m-%d')
        row = execute("SELECT messages FROM daily_stats WHERE date=?", (today,), fetchone=True)
        msgs_today = row['messages'] if row else 0
        rating_row = execute("SELECT COUNT(*) as cnt, AVG(rating) as avg FROM ratings", fetchone=True)
        return {
            'total_users': len(users),
            'total_groups': len(groups),
            'total_group_members': total_members,
            'messages_today': msgs_today,
            'active_today': active_count,
            'lang_stats': lang_stats,
            'avg_rating': round(rating_row['avg'] or 0, 1),
            'total_ratings': rating_row['cnt'],
        }

    # ─── Referrals ────────────────────────────────────────────────────────

    @staticmethod
    def add_referral(referrer_id, new_user_id) -> bool:
        referrer_id = str(referrer_id)
        new_user_id = str(new_user_id)
        if referrer_id == new_user_id:
            return False
        row = execute("SELECT message_count FROM users WHERE user_id=?", (new_user_id,), fetchone=True)
        if row and (row['message_count'] or 0) > 1:
            return False
        existing = execute(
            "SELECT 1 FROM referrals WHERE referrer_id=? AND referred_id=?",
            (referrer_id, new_user_id), fetchone=True
        )
        if existing:
            return False
        execute(
            "INSERT INTO referrals(referrer_id, referred_id) VALUES(?,?)",
            (referrer_id, new_user_id), commit=True
        )
        return True

    @staticmethod
    def get_referral_count(user_id) -> int:
        row = execute("SELECT COUNT(*) as cnt FROM referrals WHERE referrer_id=?", (str(user_id),), fetchone=True)
        return row['cnt'] if row else 0

    # ─── Characters ───────────────────────────────────────────────────────

    @staticmethod
    def get_characters() -> dict:
        rows = execute("SELECT * FROM characters ORDER BY id", fetchall=True)
        chars = {}
        if rows:
            for r in rows:
                chars[r['id']] = {
                    'name': r['name'],
                    'system_prompt': r['system_prompt'],
                    'paid': bool(r['paid']),
                    'price': r['price'],
                    'description': r['description'],
                    'button_color': r['button_color'],
                    'enabled': bool(r['enabled']),
                    'apis': j_load(r['apis'], [])
                }
        if not chars:
            from i18n import get_system_prompt
            default = {
                'name': 'WormGPT',
                'system_prompt': get_system_prompt(None),
                'paid': False,
                'price': 0,
                'description': 'النموذج الافتراضية',
                'button_color': 'primary',
                'enabled': True,
                'apis': []
            }
            StorageSystem.save_character('default', default)
            chars['default'] = default
        return chars
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
    @staticmethod
    def save_character(char_id: str, data: dict):
        execute("""
            INSERT OR REPLACE INTO characters
                (id, name, system_prompt, paid, price, description, button_color, enabled, apis)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (
            char_id,
            data.get('name', ''),
            data.get('system_prompt', ''),
            1 if data.get('paid') else 0,
            data.get('price', 0),
            data.get('description', ''),
            data.get('button_color', 'default'),
            1 if data.get('enabled', True) else 0,
            j_dump(data.get('apis', []))
        ), commit=True)

    @staticmethod
    def delete_character(char_id: str):
        execute("DELETE FROM characters WHERE id=?", (char_id,), commit=True)

    # ─── APIs ─────────────────────────────────────────────────────────────

    @staticmethod
    def get_apis() -> list:
        rows = execute("SELECT url FROM apis", fetchall=True)
        if rows:
            return [r['url'] for r in rows]
        defaults = BOT_CONFIG['api_list']
        StorageSystem.save_apis(defaults)
        return defaults

    @staticmethod
    def save_apis(apis: list):
        conn = get_conn()
        conn.execute("DELETE FROM apis")
        conn.executemany("INSERT OR IGNORE INTO apis(url) VALUES(?)", [(u,) for u in apis])
        conn.commit()

    # ─── Force Channels ───────────────────────────────────────────────────

    @staticmethod
    def get_force_channels() -> list:
        rows = execute("SELECT * FROM force_channels ORDER BY id", fetchall=True)
        return [dict(r) for r in rows] if rows else []

    @staticmethod
    def save_force_channels(channels: list):
        conn = get_conn()
        conn.execute("DELETE FROM force_channels")
        for ch in channels:
            conn.execute(
                "INSERT INTO force_channels(identifier, title, invite_link, type) VALUES(?,?,?,?)",
                (ch.get('identifier', ''), ch.get('title', ''), ch.get('invite_link', ''), ch.get('type', 'public'))
            )
        conn.commit()

    @staticmethod
    def increment_force_channel_stat(channel_id, user_id):
        execute(
            "INSERT OR IGNORE INTO force_channel_stats(channel_id, user_id) VALUES(?,?)",
            (str(channel_id), str(user_id)), commit=True
        )

    @staticmethod
    def get_force_channel_stats() -> dict:
        rows = execute("SELECT channel_id, COUNT(*) as cnt FROM force_channel_stats GROUP BY channel_id", fetchall=True)
        return {r['channel_id']: r['cnt'] for r in rows} if rows else {}

    # ─── Admins ───────────────────────────────────────────────────────────
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
    @staticmethod
    def is_admin(user_id) -> bool:
        if str(user_id) == str(BOT_CONFIG['admin_id']):
            return True
        admins = StorageSystem.get_config('additional_admins', [])
        return str(user_id) in [str(a) for a in admins]

    @staticmethod
    def is_super_admin(user_id) -> bool:
        return str(user_id) == str(BOT_CONFIG['admin_id'])

    @staticmethod
    def get_admins() -> list:
        main = str(BOT_CONFIG['admin_id'])
        additional = StorageSystem.get_config('additional_admins', [])
        return [main] + [str(a) for a in additional]

    @staticmethod
    def add_admin(user_id) -> bool:
        admins = StorageSystem.get_config('additional_admins', [])
        uid = str(user_id)
        if uid not in [str(a) for a in admins]:
            admins.append(uid)
            StorageSystem.set_config('additional_admins', admins)
            return True
        return False

    @staticmethod
    def remove_admin(user_id) -> bool:
        admins = StorageSystem.get_config('additional_admins', [])
        uid = str(user_id)
        new_admins = [a for a in admins if str(a) != uid]
        if len(new_admins) != len(admins):
            StorageSystem.set_config('additional_admins', new_admins)
            return True
        return False

    # ─── Button Customization ─────────────────────────────────────────────

    @staticmethod
    def get_button_customization(key: str):
        row = execute("SELECT data FROM button_customization WHERE key=?", (key,), fetchone=True)
        return j_load(row['data']) if row else None

    @staticmethod
    def save_button_customization(key: str, data):
        execute(
            "INSERT OR REPLACE INTO button_customization(key, data) VALUES(?,?)",
            (key, j_dump(data)), commit=True
        )

    # ─── Purchases ────────────────────────────────────────────────────────

    @staticmethod
    def has_purchased_character(user_id, character_id: str) -> bool:
        row = execute(
            "SELECT 1 FROM purchases WHERE user_id=? AND character_id=?",
            (str(user_id), character_id), fetchone=True
        )
        return row is not None

    @staticmethod
    def add_purchased_character(user_id, character_id: str):
        execute(
            "INSERT OR IGNORE INTO purchases(user_id, character_id) VALUES(?,?)",
            (str(user_id), character_id), commit=True
        )

    # ─── VIP ──────────────────────────────────────────────────────────────

    @staticmethod
    def is_vip(user_id) -> bool:
        row = execute("SELECT expires FROM vip WHERE user_id=?", (str(user_id),), fetchone=True)
        if not row:
            return False
        expires = row['expires'] or 0
        if expires > 0 and time.time() > expires:
            execute("DELETE FROM vip WHERE user_id=?", (str(user_id),), commit=True)
            return False
        return True

    @staticmethod
    def grant_vip(user_id, duration: int = 0):
        expires = (int(time.time()) + duration) if duration > 0 else 0
        execute(
            "INSERT OR REPLACE INTO vip(user_id, granted_at, expires, duration) VALUES(?,?,?,?)",
            (str(user_id), int(time.time()), expires, duration), commit=True
        )

    @staticmethod
    def remove_vip(user_id):
        execute("DELETE FROM vip WHERE user_id=?", (str(user_id),), commit=True)

    @staticmethod
    def get_vip_users() -> dict:
        rows = execute("SELECT * FROM vip", fetchall=True)
        result = {}
        now = time.time()
        for r in (rows or []):
            if r['expires'] == 0 or now < r['expires']:
                result[r['user_id']] = dict(r)
            else:
                execute("DELETE FROM vip WHERE user_id=?", (r['user_id'],), commit=True)
        return result

    # ─── Logging ──────────────────────────────────────────────────────────

    @staticmethod
    def log_action(action_type: str, details: dict):
        execute(
            "INSERT INTO action_logs(type, details) VALUES(?,?)",
            (action_type, j_dump(details)), commit=True
        )

    @staticmethod
    def get_logs(limit: int = 50) -> list:
        rows = execute(
            "SELECT * FROM action_logs ORDER BY id DESC LIMIT ?", (limit,), fetchall=True
        )
        return [dict(r) for r in rows] if rows else []

    @staticmethod
    def clean_old_data():
        cutoff = int(time.time()) - 7 * 86400
        cutoff_str = datetime.fromtimestamp(cutoff).strftime('%Y-%m-%d %H:%M:%S')
        conn = get_conn()
        conn.execute("DELETE FROM chat_history WHERE created_at < ?", (cutoff_str,))
        conn.execute("DELETE FROM action_logs WHERE created_at < ?", (cutoff_str,))
        conn.commit()
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️