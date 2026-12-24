from database import execute, get_conn
from storage import StorageSystem
from config import BOT_CONFIG

#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
class MemorySystem:

    @staticmethod
    def get_history(chat_id, user_id, limit: int = None) -> list:
        if limit is None:
            limit = BOT_CONFIG['max_history']
        rows = execute("""
            SELECT role, content FROM chat_history
            WHERE chat_id=? AND user_id=?
            ORDER BY id DESC LIMIT ?
        """, (str(chat_id), str(user_id), limit), fetchall=True)
        if not rows:
            return []
        return [{'role': r['role'], 'content': r['content']} for r in reversed(rows)]

    @staticmethod
    def update_history(chat_id, user_id, content: str, role: str):
        execute(
            "INSERT INTO chat_history(chat_id, user_id, role, content) VALUES(?,?,?,?)",
            (str(chat_id), str(user_id), role, content),
            commit=True
        )
        max_history = BOT_CONFIG['max_history'] * 2
        execute("""
            DELETE FROM chat_history WHERE id IN (
                SELECT id FROM chat_history
                WHERE chat_id=? AND user_id=?
                ORDER BY id ASC
                LIMIT MAX(0, (SELECT COUNT(*) FROM chat_history WHERE chat_id=? AND user_id=?) - ?)
            )
        """, (str(chat_id), str(user_id), str(chat_id), str(user_id), max_history), commit=True)

    @staticmethod
    def clear_history(chat_id, user_id):
        execute(
            "DELETE FROM chat_history WHERE chat_id=? AND user_id=?",
            (str(chat_id), str(user_id)), commit=True
        )

    @staticmethod
    def clear_all_histories():
        execute("DELETE FROM chat_history", commit=True)

    @staticmethod
    def get_character(chat_id, user_id) -> str:
        row = execute(
            "SELECT character FROM user_context WHERE chat_id=? AND user_id=?",
            (str(chat_id), str(user_id)), fetchone=True
        )
        return row['character'] if row else 'default'

    @staticmethod
    def set_character(chat_id, user_id, character_id: str):
        execute("""
            INSERT INTO user_context(chat_id, user_id, character)
            VALUES(?,?,?)
            ON CONFLICT(chat_id, user_id) DO UPDATE SET character=excluded.character
        """, (str(chat_id), str(user_id), character_id), commit=True)

    @staticmethod
    def get_model(chat_id, user_id) -> str:
        row = execute(
            "SELECT model FROM user_context WHERE chat_id=? AND user_id=?",
            (str(chat_id), str(user_id)), fetchone=True
        )
        return row['model'] if row else BOT_CONFIG['models']['normal']

    @staticmethod
    def build_messages(chat_id, user_id, user: dict, chat: dict, text: str) -> dict:
        character_id = MemorySystem.get_character(chat_id, user_id)
        chars = StorageSystem.get_characters()
        char_data = chars.get(character_id, chars.get('default', {}))
        model = char_data.get('model') or MemorySystem.get_model(chat_id, user_id) or BOT_CONFIG['models']['normal']

        history = MemorySystem.get_history(chat_id, user_id)
        history.append({'role': 'user', 'content': text})

        return {'messages': history, 'model': model, 'character_id': character_id}

    @staticmethod
    def should_reply_in_group(message: dict, chat_type: str, bot_username: str = '') -> bool:
        text = message.get('text', '') or message.get('caption', '') or ''
        trigger_words = BOT_CONFIG.get('trigger_words', [])
        text_lower = text.lower()
        for word in trigger_words:
            if word.lower() in text_lower:
                return True
        if bot_username and f'@{bot_username.lower()}' in text_lower:
            return True
        if message.get('reply_to_message'):
            reply = message['reply_to_message']
            if reply.get('from', {}).get('is_bot'):
                return True
        if message.get('entities'):
            for entity in message['entities']:
                if entity.get('type') == 'mention':
                    mentioned = text[entity['offset']:entity['offset'] + entity['length']]
                    if bot_username and mentioned.lstrip('@').lower() == bot_username.lower():
                        return True
        return False
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️