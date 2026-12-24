import time
import random
import logging
import requests
from config import BOT_CONFIG
from storage import StorageSystem

logger = logging.getLogger(__name__)

#ملف منشور مجاني للجميع ممنوع بيعه 

#  المطور : @oivxm
# القنات الاساسية : https://t.me/anankfg
class APISystem:
    _circuit_breaker: dict = {}
    _api_stats: dict = {}

    @classmethod
    def call(cls, messages: list, model: str = 'deepseek-reasoner', user_id=None, retries: int = 3) -> dict:
        from memory_system import MemorySystem
        import i18n

        character_id = MemorySystem.get_character(user_id, user_id)
        chars = StorageSystem.get_characters()
        char_data = chars.get(character_id)

        if char_data and char_data.get('system_prompt'):
            system_prompt = char_data['system_prompt']
        elif StorageSystem.get_config('system_prompt'):
            system_prompt = StorageSystem.get_config('system_prompt')
        else:
            system_prompt = i18n.get_system_prompt(user_id)

        messages = [{'role': 'system', 'content': system_prompt}] + list(messages)

        data = {
            'model': model,
            'messages': messages,
            'temperature': float(StorageSystem.get_config('temp', 0.7)),
        }

        char_apis = (char_data or {}).get('apis') or []
        all_apis = char_apis if char_apis else StorageSystem.get_apis()
        apis = cls._filter_available_apis(all_apis)
        if not apis:
            apis = all_apis
        if not apis:
            return {'error': True, 'message': "⚠️ لا توجد APIs متاحة."}

        apis = list(cls._prioritize_apis(apis))
        retries = min(retries, len(apis))
        timeouts = [30, 22, 15]
        failed_in_session = []

        for attempt in range(retries):
            api_url = None
            for candidate in apis:
                if candidate not in failed_in_session:
                    api_url = candidate
                    break
            if api_url is None:
                break

            timeout = timeouts[attempt] if attempt < len(timeouts) else 15
            start_time = time.time()
            try:
                resp = requests.post(
                    api_url,
                    json=data,
                    timeout=timeout,
                    headers={'Content-Type': 'application/json', 'Accept': 'application/json'},
                    verify=False
                )
                response_time = time.time() - start_time

                if resp.status_code == 200:
                    res_json = resp.json()
                    result = cls._parse_api_response(res_json)
                    if result and result.get('response'):
                        cls._record_success(api_url, response_time)
                        return result
                    cls._record_failure(api_url, resp.status_code, 'Empty response')
                    failed_in_session.append(api_url)
                    cls._smart_backoff(attempt)
                    continue

                cls._record_failure(api_url, resp.status_code, resp.text[:100])
                failed_in_session.append(api_url)
                if resp.status_code == 429:
                    retry_after = int(resp.headers.get('Retry-After', 1))
                    time.sleep(max(1, min(retry_after, 5)))
                else:
                    cls._smart_backoff(attempt)

            except requests.exceptions.Timeout:
                cls._record_failure(api_url, 0, 'Timeout')
                failed_in_session.append(api_url)
                cls._smart_backoff(attempt)
            except Exception as e:
                logger.error(f"[APISystem] Error calling {api_url}: {e}")
                cls._record_failure(api_url, 0, str(e))
                failed_in_session.append(api_url)
                cls._smart_backoff(attempt)

        if StorageSystem.is_notifications_enabled():
            admin_id = BOT_CONFIG.get('admin_id', '')
            from telegram_system import TelegramSystem
            TelegramSystem.send_message(admin_id, f"⚠️ API Error\nUser: {user_id}\nModel: {model}")

        return {
            'error': True,
            'message': "⚠️ عذراً، الذكاء الاصطناعي مشغول حالياً. يرجى المحاولة مجدداً بعد قليل ☃️",
        }

    @classmethod
    def _smart_backoff(cls, attempt: int):
        base = 0.1 * (attempt + 1)
        jitter = random.uniform(0, 0.05)
        time.sleep(base + jitter)

    @classmethod
    def _parse_api_response(cls, res: dict) -> dict | None:
        if 'response' in res:
            return {
                'response': res['response'],
                'thinking': res.get('thinking', res.get('reasoning_content', '')),
            }
        if 'choices' in res and res['choices']:
            msg = res['choices'][0].get('message', {})
            return {
                'response': msg.get('content', ''),
                'thinking': msg.get('reasoning_content', res['choices'][0].get('reasoning_content', '')),
            }
        if 'candidates' in res and res['candidates']:
            parts = res['candidates'][0].get('content', {}).get('parts', [])
            text = ''.join(p.get('text', '') for p in parts)
            return {'response': text, 'thinking': ''}
        return None

    @classmethod
    def _filter_available_apis(cls, apis: list) -> list:
        now = time.time()
        available = []
        for api in apis:
            cb = cls._circuit_breaker.get(api)
            if not cb:
                available.append(api)
                continue
            failures = cb.get('count', 0)
            last_fail = cb.get('last_fail', 0)
            if failures >= 3 and (now - last_fail) < 120:
                continue
            if failures >= 3 and (now - last_fail) >= 120:
                cls._circuit_breaker[api]['count'] = 2
            available.append(api)
        return available

    @classmethod
    def _prioritize_apis(cls, apis: list) -> list:
        if len(apis) <= 1:
            return apis
        scored = {url: cls._get_api_score(url) for url in apis}
        sorted_apis = sorted(scored, key=lambda u: scored[u], reverse=True)
        top_n = min(3, len(sorted_apis))
        top = sorted_apis[:top_n]
        random.shuffle(top)
        return top + sorted_apis[top_n:]

    @classmethod
    def _get_api_score(cls, url: str) -> float:
        stats = cls._api_stats.get(url, {
            'success': 5, 'total': 5, 'avg_time': 2.0, 'last_success': time.time()
        })
        success_rate = (stats['success'] / stats['total']) if stats['total'] > 0 else 0.5
        avg_time = max(float(stats.get('avg_time', 2.0)), 0.1)
        speed_score = min(1.0, 2.0 / avg_time)
        time_since = time.time() - (stats.get('last_success') or 0)
        recent_score = max(0.0, 1.0 - (time_since / 3600))
        return (success_rate * 0.5) + (speed_score * 0.3) + (recent_score * 0.2)

    @classmethod
    def _record_success(cls, url: str, response_time: float):
        if url not in cls._api_stats:
            cls._api_stats[url] = {'success': 0, 'total': 0, 'avg_time': 0.0, 'last_success': 0}
        s = cls._api_stats[url]
        s['success'] += 1
        s['total'] += 1
        s['last_success'] = time.time()
        alpha = 0.3
        s['avg_time'] = alpha * response_time + (1 - alpha) * float(s['avg_time'])
        if url in cls._circuit_breaker:
            cls._circuit_breaker[url]['count'] = 0

    @classmethod
    def _record_failure(cls, url: str, http_code: int = 0, error: str = ''):
        if url not in cls._api_stats:
            cls._api_stats[url] = {'success': 0, 'total': 0, 'avg_time': 5.0, 'last_success': 0}
        cls._api_stats[url]['total'] += 1
        if url not in cls._circuit_breaker:
            cls._circuit_breaker[url] = {'count': 0, 'last_fail': 0, 'last_code': 0}
        cls._circuit_breaker[url]['count'] += 1
        cls._circuit_breaker[url]['last_fail'] = time.time()
        cls._circuit_breaker[url]['last_code'] = http_code

    @classmethod
    def test_api(cls, api_url: str, model: str = 'deepseek-reasoner') -> bool:
        data = {
            'model': model,
            'messages': [{'role': 'user', 'content': 'pong'}],
            'temperature': 0.1,
            'max_tokens': 10,
        }
        try:
            start = time.time()
            resp = requests.post(api_url, json=data, timeout=8, verify=False)
            response_time = time.time() - start
            if resp.status_code == 200:
                cls._record_success(api_url, response_time)
                return True
            cls._record_failure(api_url, resp.status_code, 'Test failed')
            return False
        except Exception:
            cls._record_failure(api_url, 0, 'Test exception')
            return False

    @classmethod
    def get_api_stats(cls) -> list:
        report = []
        for url, stats in cls._api_stats.items():
            total = stats.get('total', 0)
            success = stats.get('success', 0)
            success_rate = round((success / total) * 100, 1) if total > 0 else 0
            cb_count = cls._circuit_breaker.get(url, {}).get('count', 0)
            last_success = stats.get('last_success', 0)
            report.append({
                'url': url[:40],
                'success_rate': f"{success_rate}%",
                'avg_time': f"{round(float(stats.get('avg_time', 0)), 2)}s",
                'total_requests': total,
                'circuit_breaker': 'OPEN' if cb_count >= 3 else 'OK',
                'last_success': time.strftime('%H:%M:%S', time.localtime(last_success)) if last_success else 'N/A',
            })
        return report

    @classmethod
    def reset_circuit_breaker(cls, api_url: str = None):
        if api_url:
            cls._circuit_breaker.pop(api_url, None)
        else:
            cls._circuit_breaker.clear()
