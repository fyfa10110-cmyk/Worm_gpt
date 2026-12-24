import re
import time
import html
from telegram_system import TelegramSystem
from i18n import t

MAX_MESSAGE_LENGTH = 4000
CODE_TO_FILE_LIMIT = 800
DELAY_PARTS = 0.25
DELAY_CHUNKS = 0.15

LANG_EXTENSIONS = {
    'php': 'php', 'python': 'py', 'py': 'py', 'javascript': 'js', 'js': 'js',
    'typescript': 'ts', 'ts': 'ts', 'html': 'html', 'css': 'css', 'scss': 'scss',
    'sass': 'sass', 'java': 'java', 'kotlin': 'kt', 'swift': 'swift', 'c': 'c',
    'cpp': 'cpp', 'cs': 'cs', 'go': 'go', 'rust': 'rs', 'ruby': 'rb',
    'bash': 'sh', 'sh': 'sh', 'shell': 'sh', 'sql': 'sql', 'json': 'json',
    'xml': 'xml', 'yaml': 'yaml', 'yml': 'yml', 'toml': 'toml',
    'dockerfile': 'dockerfile', 'md': 'md', 'markdown': 'md', 'r': 'r',
    'dart': 'dart', 'lua': 'lua', 'perl': 'pl', 'txt': 'txt',
}

#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
class OutputSystem:

    @staticmethod
    def organize_response(text: str) -> list:
        parts = []

        # Pre-process [FILE: x]\n...code... blocks
        def replace_file_block(m):
            file_name = m.group(1).strip()
            content = m.group(2).rstrip()
            ext = file_name.rsplit('.', 1)[-1].lower() if '.' in file_name else 'txt'
            return f"```{ext}\n[FILE: {file_name}]\n{content}\n```"

        text = re.sub(
            r'^\[FILE:\s*([^\]]+)\]\s*\n(.*?)(?:\n\[\/FILE\])?(?=\n\[FILE:|\Z)',
            replace_file_block,
            text,
            flags=re.MULTILINE | re.DOTALL
        )
        text = re.sub(r'^\[\/FILE\]\s*$', '', text, flags=re.MULTILINE)

        lines = text.replace('\r\n', '\n').split('\n')
        current_text = ''
        current_code = ''
        in_code_block = False
        lang = 'txt'
        file_name = None
        block_depth = 0

        for line in lines:
            trimmed = line.strip()
            m = re.match(r'^(`{3,})([a-zA-Z0-9._-]*)$', trimmed)
            if m:
                tick_count = len(m.group(1))
                if in_code_block:
                    if tick_count >= block_depth:
                        code_content = current_code.rstrip()
                        if file_name is not None:
                            parts.append({'type': 'file', 'content': code_content, 'name': file_name, 'lang': lang})
                        else:
                            parts.append({'type': 'code', 'content': code_content, 'lang': lang})
                        current_code = ''
                        in_code_block = False
                        file_name = None
                        block_depth = 0
                    else:
                        current_code += line + '\n'
                else:
                    if current_text.strip():
                        parts.append({'type': 'text', 'content': current_text.rstrip()})
                        current_text = ''
                    lang = m.group(2).lower() or 'txt'
                    in_code_block = True
                    file_name = None
                    block_depth = tick_count
            elif in_code_block:
                nm = re.match(r'^```([a-zA-Z0-9._-]+)$', trimmed)
                if nm:
                    if current_code.strip():
                        parts.append({'type': 'code', 'content': current_code.rstrip(), 'lang': lang})
                    current_code = ''
                    lang = nm.group(1).lower() or 'txt'
                    file_name = None
                    block_depth = 3
                else:
                    fm = re.match(r'^\[FILE:\s*(.*?)\]\s*$', trimmed, re.IGNORECASE)
                    if fm and file_name is None and not current_code.strip():
                        file_name = fm.group(1).strip()
                    else:
                        current_code += line + '\n'
            else:
                current_text += line + '\n'

        if current_text.strip():
            parts.append({'type': 'text', 'content': current_text.rstrip()})
        if in_code_block and current_code.strip():
            if file_name is not None:
                parts.append({'type': 'file', 'content': current_code.rstrip(), 'name': file_name, 'lang': lang})
            else:
                parts.append({'type': 'code', 'content': current_code.rstrip(), 'lang': lang})

        return parts

    @staticmethod
    def format_text_to_html(text: str) -> str:
        code_map = {}
        counter = [0]

        def replace_inline_code(m):
            placeholder = f"\x00CODE{counter[0]}\x00"
            code_map[placeholder] = f"<code>{html.escape(m.group(1))}</code>"
            counter[0] += 1
            return placeholder

        text = re.sub(r'`([^`]+)`', replace_inline_code, text)
        text = html.escape(text)

        # Headings -> Bold
        text = re.sub(r'^#{1,3}\s+(.+)$', r'<b>\1</b>', text, flags=re.MULTILINE)

        # Bold
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text, flags=re.DOTALL)
        text = re.sub(r'__(.+?)__', r'<b>\1</b>', text, flags=re.DOTALL)

        # Italic
        text = re.sub(r'(?<![*_])\*(?!\*)(.+?)(?<!\*)\*(?![*])', r'<i>\1</i>', text, flags=re.DOTALL)
        text = re.sub(r'(?<![_\w])_(?!_)(.+?)_(?!\w)', r'<i>\1</i>', text, flags=re.DOTALL)

        # Underline
        text = re.sub(r'\+\+(.+?)\+\+', r'<u>\1</u>', text, flags=re.DOTALL)

        # Strikethrough
        text = re.sub(r'~~(.+?)~~', r'<s>\1</s>', text, flags=re.DOTALL)

        # Spoiler
        text = re.sub(r'\|\|(.+?)\|\|', r'<tg-spoiler>\1</tg-spoiler>', text, flags=re.DOTALL)

        # Blockquote
        text = re.sub(r'^&gt;\s?(.*)$', r'<blockquote>\1</blockquote>', text, flags=re.MULTILINE)
        text = re.sub(r'(</blockquote>)\s*(<blockquote>)', '\n', text, flags=re.DOTALL)

        # Lists
        text = re.sub(r'^[-*•]\s+(.+)$', r'• \1', text, flags=re.MULTILINE)
        text = re.sub(r'^\d+\.\s+(.+)$', r'• \1', text, flags=re.MULTILINE)

        # Links
        text = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', text)

        # Restore inline code
        for placeholder, replacement in code_map.items():
            escaped_p = html.escape(placeholder)
            text = text.replace(escaped_p, replacement)
            text = text.replace(placeholder, replacement)

        return text

    @staticmethod
    def _split_html(text: str, max_length: int = MAX_MESSAGE_LENGTH) -> list:
        if len(text) <= max_length:
            return [text]

        output = []
        while len(text) > 0:
            if len(text) <= max_length:
                output.append(OutputSystem._close_tags(text))
                break

            chunk = text[:max_length]

            # Don't break mid-tag
            last_open = chunk.rfind('<')
            last_close = chunk.rfind('>')
            if last_open != -1 and (last_close == -1 or last_open > last_close):
                chunk = chunk[:last_open]

            # Break at newline or space
            last_nl = chunk.rfind('\n')
            last_sp = chunk.rfind(' ')
            break_at = last_nl if last_nl else last_sp
            if break_at and break_at > max_length * 0.6:
                chunk = chunk[:break_at]

            chunk_len = len(chunk)
            closed_chunk = OutputSystem._close_tags(chunk)
            output.append(closed_chunk)
            rest = text[chunk_len:]
            if rest.strip():
                text = OutputSystem._reopen_tags(chunk) + rest
            else:
                break

        return [c for c in output if c.strip()]

    @staticmethod
    def _close_tags(html_text: str) -> str:
        self_closing = {'br', 'hr', 'img', 'input', 'meta'}
        stack = []
        for m in re.finditer(r'</?([a-z][a-z0-9-]*)\b[^>]*>', html_text, re.IGNORECASE):
            tag = m.group(1).lower()
            if tag in self_closing:
                continue
            if m.group(0).startswith('</'):
                for i in range(len(stack) - 1, -1, -1):
                    if stack[i] == tag:
                        stack.pop(i)
                        break
            else:
                stack.append(tag)
        for tag in reversed(stack):
            html_text += f"</{tag}>"
        return html_text

    @staticmethod
    def _reopen_tags(html_text: str) -> str:
        self_closing = {'br', 'hr', 'img', 'input', 'meta'}
        stack = []
        for m in re.finditer(r'</?([a-z][a-z0-9-]*)\b[^>]*>', html_text, re.IGNORECASE):
            tag = m.group(1).lower()
            if tag in self_closing:
                continue
            if m.group(0).startswith('</'):
                for i in range(len(stack) - 1, -1, -1):
                    if stack[i] == tag:
                        stack.pop(i)
                        break
            else:
                stack.append(tag)
        return ''.join(f"<{tag}>" for tag in stack)

    @staticmethod
    def send_organized_response(chat_id, parts: list, reply_id, thinking: str = '', user_id=None):
        if thinking and thinking.strip():
            think_html = "🧠 <b>Thinking...</b>\n\n<blockquote>" + html.escape(thinking.strip()) + "</blockquote>"
            TelegramSystem.send_message(chat_id, think_html, reply_id, None, 'HTML')
            time.sleep(DELAY_PARTS)

        total_parts = len(parts)
        for index, part in enumerate(parts):
            is_last = (index == total_parts - 1)
            keyboard = None
            if is_last:
                import json
                keyboard = json.dumps({'inline_keyboard': [[{
                    'text': t('retry_btn', user_id),
                    'callback_data': 'retry_last',
                    'style': 'primary'
                }]]})

            if part['type'] == 'text':
                rendered = OutputSystem.format_text_to_html(part['content'])
                chunks = OutputSystem._split_html(rendered)
                total_chunks = len(chunks)
                for ci, chunk in enumerate(chunks):
                    chunk_kb = keyboard if (is_last and ci == total_chunks - 1) else None
                    TelegramSystem.send_message(chat_id, chunk, reply_id, chunk_kb, 'HTML')
                    time.sleep(DELAY_CHUNKS)

            elif part['type'] in ('code', 'file'):
                content = part['content']
                lang = part.get('lang', 'txt')
                ext = LANG_EXTENSIONS.get(lang, lang)
                is_file = part['type'] == 'file'
                is_long = len(content.encode('utf-8')) > CODE_TO_FILE_LIMIT
                send_file = is_file or is_long

                if send_file:
                    if part.get('name'):
                        name = re.sub(r'[^a-zA-Z0-9._\-]', '_', part['name'])
                    else:
                        name = f"code_{time.strftime('%H%M%S')}.{ext}"
                    caption = f"📄 <b>{html.escape(name)}</b>\n🔤 <code>{html.escape(lang)}</code>"
                    sent = TelegramSystem.send_document_from_memory(chat_id, content, name, caption, reply_id, keyboard)
                    if not sent:
                        preview = content[:3500]
                        suffix = "\n\n... (truncated)" if len(content) > 3500 else ""
                        code_html = f"<pre><code class=\"language-{lang}\">{html.escape(preview)}{suffix}</code></pre>"
                        TelegramSystem.send_message(chat_id, code_html, reply_id, keyboard, 'HTML')
                else:
                    code_html = f"<pre><code class=\"language-{lang}\">{html.escape(content)}</code></pre>"
                    TelegramSystem.send_message(chat_id, code_html, reply_id, keyboard, 'HTML')

            time.sleep(DELAY_PARTS)
#🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️
#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
 #🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️🖥️