import json
from storage import StorageSystem
from memory_system import MemorySystem
from i18n import t
from config import BOT_CONFIG


def _apply_color(button: dict, color: str) -> dict:
    valid = {'primary', 'success', 'danger', 'default'}
    if color in valid:
        button['style'] = color
    return button


class ButtonSystem:

    @staticmethod
    def main_menu(user_id) -> str:
        custom = StorageSystem.get_button_customization('main_menu')
        buttons = []
        if custom and custom.get('rows'):
            for row in custom['rows']:
                row_btns = []
                for btn in row:
                    b = {'text': btn['text']}
                    if 'url' in btn:
                        b['url'] = btn['url']
                    else:
                        b['callback_data'] = btn.get('callback_data', '')
                    if 'color' in btn:
                        b = _apply_color(b, btn['color'])
                    row_btns.append(b)
                buttons.append(row_btns)
        else:
            buttons = [
                [{'text': t('clear_mem_btn', user_id), 'callback_data': 'clear_memory', 'style': 'danger'}],
                [
                    {'text': t('model_btn', user_id), 'callback_data': 'change_model', 'style': 'primary'},
                    {'text': t('settings_btn', user_id), 'callback_data': 'user_settings', 'style': 'primary'}
                ],
                [{'text': t('rate_btn', user_id), 'callback_data': 'rate_bot', 'style': 'primary'}],
                [
                    {'text': t('stars_btn', user_id), 'callback_data': 'support_stars', 'style': 'success'},
                    {'text': t('dev_channel', user_id), 'url': BOT_CONFIG['channel'], 'style': 'success'}
                ]
            ]

        if StorageSystem.is_admin(user_id):
            buttons.append([{'text': 'لوحة التحكم (Admin)', 'callback_data': 'admin_panel', 'style': 'danger'}])

        return json.dumps({'inline_keyboard': buttons})

    @staticmethod
    def user_settings_menu(user_id) -> str:
        lang = StorageSystem.get_user_lang(user_id)
        user_data = StorageSystem.get_user_data(user_id) or {}
        notif_status = "🔔" if user_data.get('notifications', 1) else "🔕"
        if lang == 'en':
            notif_text = f"Notifications {notif_status}"
            back_text = "🔙 Back"
        elif lang == 'ru':
            notif_text = f"Уведомления {notif_status}"
            back_text = "🔙 Назад"
        else:
            notif_text = f"الإشعارات {notif_status}"
            back_text = "🔙 رجوع"
        return json.dumps({'inline_keyboard': [
            [
                {'text': t('lang_btn', user_id), 'callback_data': 'change_lang', 'style': 'primary'},
                {'text': t('stats_btn', user_id), 'callback_data': 'stats', 'style': 'primary'}
            ],
            [{'text': notif_text, 'callback_data': 'toggle_user_notif', 'style': 'success'}],
            [{'text': back_text, 'callback_data': 'main_menu', 'style': 'danger'}]
        ]})

    @staticmethod
    def cancel_broadcast_menu(user_id=None) -> str:
        lang = StorageSystem.get_user_lang(user_id) if user_id else 'ar'
        if lang == 'en':
            text = "🛑 Stop Broadcast"
        elif lang == 'ru':
            text = "🛑 Остановить"
        else:
            text = "🛑 إيقاف البث"
        return json.dumps({'inline_keyboard': [[{'text': text, 'callback_data': 'stop_broadcast', 'style': 'danger'}]]})

    @staticmethod
    def admin_menu(user_id=None) -> str:
        lang = StorageSystem.get_user_lang(user_id) if user_id else 'ar'
        is_maint = StorageSystem.is_maintenance()
        is_notif = StorageSystem.is_notifications_enabled()
        is_new_notif = StorageSystem.is_new_user_notif_enabled()
        is_invite = StorageSystem.is_invite_enabled()

        if lang == 'en':
            maint_text = "🔴 Maintenance: ON" if is_maint else "🟢 Maintenance: OFF"
            notif_text = "🔔 Monitoring: ON" if is_notif else "🔕 Monitoring: OFF"
            new_notif_text = "👤 New User Notif: ON" if is_new_notif else "👤 New User Notif: OFF"
            invite_text = "🔗 Invite Mode: ON" if is_invite else "🔗 Invite Mode: OFF"
            labels = {
                'broadcast_users': "📢 Broadcast Users",
                'broadcast_groups': "👥 Broadcast Groups",
                'broadcast_lang_menu': "🌐 Broadcast by Lang",
                'detailed_stats': "📊 Radar (Stats)",
                'group_list': "🏘 Groups",
                'ai_config': "⚙️ AI Config",
                'manage_users': "🚫 Manage Users",
                'set_invite_count': "🔢 Set Invite Count",
                'manage_characters': "🎭 Characters",
                'manage_apis': "🔌 APIs",
                'manage_force_channels': "📢 Force Channels",
                'customize_buttons': "🎨 Customize Buttons",
                'manage_admins': "👥 Manage Admins",
                'manage_vip': "💎 Manage VIP",
                'system_check': "🔍 System Check",
                'view_logs': "📜 View Logs",
                'clear_all_memories': "🧹 Clear All Memories",
                'main_menu': "🏠 Main Menu",
            }
        elif lang == 'ru':
            maint_text = "🔴 Обслуживание: ВКЛ" if is_maint else "🟢 Обслуживание: ВЫКЛ"
            notif_text = "🔔 Мониторинг: ВКЛ" if is_notif else "🔕 Мониторинг: ВЫКЛ"
            new_notif_text = "👤 Увед. о новых: ВКЛ" if is_new_notif else "👤 Увед. о новых: ВЫКЛ"
            invite_text = "🔗 Режим приглаш.: ВКЛ" if is_invite else "🔗 Режим приглаш.: ВЫКЛ"
            labels = {
                'broadcast_users': "📢 Рассылка польз.",
                'broadcast_groups': "👥 Рассылка групп",
                'broadcast_lang_menu': "🌐 Рассылка по яз.",
                'detailed_stats': "📊 Радар (Стат)",
                'group_list': "🏘 Группы",
                'ai_config': "⚙️ ИИ Конфиг",
                'manage_users': "🚫 Управ. польз.",
                'set_invite_count': "🔢 Уст. кол-во пригл.",
                'manage_characters': "🎭 Персонажи",
                'manage_apis': "🔌 API",
                'manage_force_channels': "📢 Обязат. каналы",
                'customize_buttons': "🎨 Кнопки",
                'manage_admins': "👥 Админы",
                'manage_vip': "💎 VIP",
                'system_check': "🔍 Пров. системы",
                'view_logs': "📜 Логи",
                'clear_all_memories': "🧹 Очистить память",
                'main_menu': "🏠 Главное меню",
            }
        else:
            maint_text = "🔴 وضع الصيانة: مفعل" if is_maint else "🟢 وضع الصيانة: معطل"
            notif_text = "🔔 المراقبة: مفعلة" if is_notif else "🔕 المراقبة: معطلة"
            new_notif_text = "👤 إشعار دخول: مفعل" if is_new_notif else "👤 إشعار دخول: معطل"
            invite_text = "🔗 نظام الدعوات: مفعل" if is_invite else "🔗 نظام الدعوات: معطل"
            labels = {
                'broadcast_users': "📢 بث عام",
                'broadcast_groups': "👥 بث مجموعات",
                'broadcast_lang_menu': "🌐 بث حسب اللغة",
                'detailed_stats': "📊 الرادار (إحصائيات)",
                'group_list': "🏘 مجموعات",
                'ai_config': "⚙️ إعدادات الذكاء",
                'manage_users': "🚫 إدارة المستخدمين",
                'set_invite_count': "🔢 تعديل الدعوات",
                'manage_characters': "🎭 إدارة الشخصيات",
                'manage_apis': "🔌 إدارة APIs",
                'manage_force_channels': "📢 الاشتراك الإجباري",
                'customize_buttons': "🎨 تخصيص الأزرار",
                'manage_admins': "👥 إدارة المطورين",
                'manage_vip': "💎 إدارة VIP",
                'system_check': "🔍 فحص النظام",
                'view_logs': "📜 سجل العمليات",
                'clear_all_memories': "🧹 تصفير الذاكرة",
                'main_menu': "🏠 القائمة الرئيسية",
            }

        kb = {'inline_keyboard': [
            [{'text': labels['broadcast_users'], 'callback_data': 'broadcast_users'}, {'text': labels['broadcast_groups'], 'callback_data': 'broadcast_groups'}],
            [{'text': labels['broadcast_lang_menu'], 'callback_data': 'broadcast_lang_menu'}],
            [{'text': labels['detailed_stats'], 'callback_data': 'detailed_stats'}],
            [{'text': labels['group_list'], 'callback_data': 'group_list'}, {'text': labels['ai_config'], 'callback_data': 'ai_config'}],
            [{'text': labels['manage_users'], 'callback_data': 'manage_users'}, {'text': labels['set_invite_count'], 'callback_data': 'set_invite_count'}],
            [{'text': labels['manage_characters'], 'callback_data': 'manage_characters'}, {'text': labels['manage_apis'], 'callback_data': 'manage_apis'}],
            [{'text': labels['manage_force_channels'], 'callback_data': 'manage_force_channels'}, {'text': labels['customize_buttons'], 'callback_data': 'customize_buttons'}],
            [{'text': labels['manage_admins'], 'callback_data': 'manage_admins'}, {'text': labels['manage_vip'], 'callback_data': 'manage_vip'}],
            [{'text': maint_text, 'callback_data': 'toggle_maintenance'}, {'text': notif_text, 'callback_data': 'toggle_notifications'}],
            [{'text': new_notif_text, 'callback_data': 'toggle_new_user_notif'}, {'text': invite_text, 'callback_data': 'toggle_invite'}],
            [{'text': labels['system_check'], 'callback_data': 'system_check'}, {'text': labels['view_logs'], 'callback_data': 'view_logs'}],
            [{'text': labels['clear_all_memories'], 'callback_data': 'clear_all_memories'}],
            [{'text': labels['main_menu'], 'callback_data': 'main_menu'}],
        ]}
        return json.dumps(kb)

    @staticmethod
    def user_management_menu(user_id=None) -> str:
        lang = StorageSystem.get_user_lang(user_id) if user_id else 'ar'
        if lang == 'en':
            return json.dumps({'inline_keyboard': [
                [{'text': "🚫 Ban User", 'callback_data': 'ban_user'}, {'text': "✅ Unban User", 'callback_data': 'unban_user'}],
                [{'text': "⚠️ Restrict (Temp)", 'callback_data': 'restrict_user'}, {'text': "🔓 Unrestrict", 'callback_data': 'unrestrict_user'}],
                [{'text': "🔙 Back", 'callback_data': 'admin_panel'}]
            ]})
        elif lang == 'ru':
            return json.dumps({'inline_keyboard': [
                [{'text': "🚫 Бан", 'callback_data': 'ban_user'}, {'text': "✅ Разбан", 'callback_data': 'unban_user'}],
                [{'text': "⚠️ Ограничить", 'callback_data': 'restrict_user'}, {'text': "🔓 Снять огр.", 'callback_data': 'unrestrict_user'}],
                [{'text': "🔙 Назад", 'callback_data': 'admin_panel'}]
            ]})
        return json.dumps({'inline_keyboard': [
            [{'text': "🚫 حظر مستخدم", 'callback_data': 'ban_user'}, {'text': "✅ فك حظر", 'callback_data': 'unban_user'}],
            [{'text': "⚠️ تقييد مؤقت", 'callback_data': 'restrict_user'}, {'text': "🔓 فك تقييد", 'callback_data': 'unrestrict_user'}],
            [{'text': "🔙 الرجوع", 'callback_data': 'admin_panel'}]
        ]})

    @staticmethod
    def restrict_duration_menu(user_id=None) -> str:
        return json.dumps({'inline_keyboard': [
            [{'text': '1m', 'callback_data': 'res_60'}, {'text': '3m', 'callback_data': 'res_180'}, {'text': '10m', 'callback_data': 'res_600'}],
            [{'text': '1h', 'callback_data': 'res_3600'}, {'text': '24h', 'callback_data': 'res_86400'}],
            [{'text': '🔙', 'callback_data': 'manage_users'}]
        ]})

    @staticmethod
    def contact_dev_menu(user_id) -> str:
        dev = BOT_CONFIG['developer'].lstrip('@')
        return json.dumps({'inline_keyboard': [
            [{'text': t('contact_dev', user_id), 'url': f'https://t.me/{dev}'}]
        ]})

    @staticmethod
    def character_menu(user_id=None) -> str:
        chars = StorageSystem.get_characters()
        current_char = MemorySystem.get_character(user_id, user_id)
        kb = {'inline_keyboard': []}
        for char_id, char in chars.items():
            if not char.get('enabled'):
                continue
            color = char.get('button_color', 'default')
            style = color if color in ('primary', 'success', 'danger') else None
            text = char['name']
            if char_id == current_char:
                text = "✅ " + text
                style = 'success'
            btn = {'text': text, 'callback_data': f"set_character_{char_id}"}
            if style:
                btn['style'] = style
            kb['inline_keyboard'].append([btn])
        kb['inline_keyboard'].append([{'text': '🔙', 'callback_data': 'main_menu', 'style': 'danger'}])
        return json.dumps(kb)

    @staticmethod
    def lang_menu() -> str:
        return json.dumps({'inline_keyboard': [
            [{'text': 'العربية 🇩🇿', 'callback_data': 'set_lang_ar', 'style': 'primary'}],
            [{'text': 'English 🇺🇸', 'callback_data': 'set_lang_en', 'style': 'primary'}],
            [{'text': 'Русский 🇷🇺', 'callback_data': 'set_lang_ru', 'style': 'primary'}],
            [{'text': '🔙', 'callback_data': 'main_menu', 'style': 'danger'}]
        ]})

    @staticmethod
    def broadcast_lang_menu() -> str:
        return json.dumps({'inline_keyboard': [
            [{'text': '🇩🇿 العرب فقط', 'callback_data': 'broadcast_lang_ar'}, {'text': '🇺🇸 الإنجليز فقط', 'callback_data': 'broadcast_lang_en'}],
            [{'text': '🇷🇺 الروس فقط', 'callback_data': 'broadcast_lang_ru'}],
            [{'text': '🔙', 'callback_data': 'admin_panel'}]
        ]})

    @staticmethod
    def rating_menu() -> str:
        return json.dumps({'inline_keyboard': [
            [
                {'text': '1 ⭐', 'callback_data': 'rate_1', 'style': 'danger'},
                {'text': '2 ⭐', 'callback_data': 'rate_2', 'style': 'danger'},
                {'text': '3 ⭐', 'callback_data': 'rate_3', 'style': 'primary'},
                {'text': '4 ⭐', 'callback_data': 'rate_4', 'style': 'success'},
                {'text': '5 ⭐', 'callback_data': 'rate_5', 'style': 'success'}
            ],
            [{'text': '🔙', 'callback_data': 'main_menu', 'style': 'danger'}]
        ]})

    @staticmethod
    def stars_menu(user_id) -> str:
        return json.dumps({'inline_keyboard': [
            [
                {'text': '⭐ 1', 'callback_data': 'pay_stars_1', 'style': 'success'},
                {'text': '⭐ 5', 'callback_data': 'pay_stars_5', 'style': 'success'},
                {'text': '⭐ 10', 'callback_data': 'pay_stars_10', 'style': 'success'},
            ],
            [
                {'text': '⭐ 25', 'callback_data': 'pay_stars_25', 'style': 'success'},
                {'text': '⭐ 50', 'callback_data': 'pay_stars_50', 'style': 'success'},
                {'text': '⭐ 100', 'callback_data': 'pay_stars_100', 'style': 'success'},
            ],
            [{'text': '✏️ مبلغ مخصص', 'callback_data': 'pay_stars_custom', 'style': 'primary'}],
            [{'text': '🔙', 'callback_data': 'main_menu', 'style': 'danger'}]
        ]})

    @staticmethod
    def characters_manage_menu(user_id=None) -> str:
        chars = StorageSystem.get_characters()
        kb = {'inline_keyboard': []}
        for char_id, char in chars.items():
            status = "✅" if char.get('enabled') else "❌"
            paid_tag = f" [{char.get('price', 0)}⭐]" if char.get('paid') else ""
            kb['inline_keyboard'].append([
                {'text': f"{status} {char['name']}{paid_tag}", 'callback_data': f"edit_character_{char_id}"},
                {'text': "🗑", 'callback_data': f"delete_character_{char_id}"}
            ])
        kb['inline_keyboard'].append([{'text': "➕ إضافة نموذج", 'callback_data': 'add_character'}])
        kb['inline_keyboard'].append([{'text': '🔙', 'callback_data': 'admin_panel'}])
        return json.dumps(kb)

    @staticmethod
    def apis_manage_menu(user_id=None) -> str:
        apis = StorageSystem.get_apis()
        kb = {'inline_keyboard': []}
        for i, api in enumerate(apis):
            kb['inline_keyboard'].append([
                {'text': f"🔌 {api[:40]}...", 'callback_data': f"view_api_{i}"},
                {'text': "🗑", 'callback_data': f"delete_api_{i}"}
            ])
        kb['inline_keyboard'].append([{'text': "➕ إضافة API", 'callback_data': 'add_api'}])
        kb['inline_keyboard'].append([{'text': '🔙', 'callback_data': 'admin_panel'}])
        return json.dumps(kb)

    @staticmethod
    def force_channels_menu(user_id=None) -> str:
        channels = StorageSystem.get_force_channels()
        kb = {'inline_keyboard': []}
        for i, ch in enumerate(channels):
            kb['inline_keyboard'].append([
                {'text': f"📢 {ch.get('title', ch.get('identifier', ''))[:30]}", 'callback_data': f"view_fc_{i}"},
                {'text': "🗑", 'callback_data': f"delete_fc_{i}"}
            ])
        kb['inline_keyboard'].append([{'text': "➕ إضافة قناة", 'callback_data': 'add_force_channel'}])
        kb['inline_keyboard'].append([{'text': "📊 الإحصائيات", 'callback_data': 'force_channel_stats'}])
        kb['inline_keyboard'].append([{'text': '🔙', 'callback_data': 'admin_panel'}])
        return json.dumps(kb)

    @staticmethod
    def admins_manage_menu(user_id=None) -> str:
        admins = StorageSystem.get_admins()
        kb = {'inline_keyboard': []}
        for admin_id in admins[1:]:
            kb['inline_keyboard'].append([
                {'text': f"👤 {admin_id}", 'callback_data': f"view_admin_{admin_id}"},
                {'text': "🗑", 'callback_data': f"remove_admin_{admin_id}"}
            ])
        kb['inline_keyboard'].append([{'text': "➕ إضافة مطور", 'callback_data': 'add_admin'}])
        kb['inline_keyboard'].append([{'text': '🔙', 'callback_data': 'admin_panel'}])
        return json.dumps(kb)

    @staticmethod
    def vip_manage_menu(user_id=None) -> str:
        return json.dumps({'inline_keyboard': [
            [{'text': "💎 منح VIP دائم", 'callback_data': 'vip_grant'}],
            [{'text': "⏳ منح VIP مؤقت", 'callback_data': 'vip_grant_temp'}],
            [{'text': "❌ إزالة VIP", 'callback_data': 'vip_remove'}],
            [{'text': "📋 قائمة VIP", 'callback_data': 'vip_list'}],
            [{'text': '🔙', 'callback_data': 'admin_panel'}]
        ]})

    @staticmethod
    def vip_duration_menu(user_id=None) -> str:
        return json.dumps({'inline_keyboard': [
            [{'text': '1 يوم', 'callback_data': 'vip_dur_86400'}, {'text': '7 أيام', 'callback_data': 'vip_dur_604800'}],
            [{'text': '30 يوم', 'callback_data': 'vip_dur_2592000'}, {'text': '365 يوم', 'callback_data': 'vip_dur_31536000'}],
            [{'text': '🔙', 'callback_data': 'manage_vip'}]
        ]})

    @staticmethod
    def ai_config_menu(user_id=None) -> str:
        return json.dumps({'inline_keyboard': [
            [{'text': "📝 تعديل System Prompt", 'callback_data': 'set_sys_prompt'}],
            [{'text': "🌡 تعديل Temperature", 'callback_data': 'set_temp'}],
            [{'text': '🔙', 'callback_data': 'admin_panel'}]
        ]})

    @staticmethod
    def customize_buttons_menu(user_id=None) -> str:
        custom = StorageSystem.get_button_customization('main_menu')
        kb = {'inline_keyboard': []}
        if custom and custom.get('rows'):
            for row_i, row in enumerate(custom['rows']):
                for btn_i, btn in enumerate(row):
                    kb['inline_keyboard'].append([
                        {'text': f"✏️ {btn['text'][:20]}", 'callback_data': f"edit_btn_{row_i}_{btn_i}"},
                        {'text': "⬆️", 'callback_data': f"move_btn_up_{row_i}_{btn_i}"},
                        {'text': "⬇️", 'callback_data': f"move_btn_down_{row_i}_{btn_i}"},
                        {'text': "❌", 'callback_data': f"delete_btn_{row_i}_{btn_i}"},
                    ])
        kb['inline_keyboard'].append([{'text': "➕ إضافة زر", 'callback_data': 'add_button'}])
        kb['inline_keyboard'].append([{'text': "🦠 إعادة التعيين", 'callback_data': 'reset_buttons'}, {'text': '🔙', 'callback_data': 'admin_panel'}])
        return json.dumps(kb)
