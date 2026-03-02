import xbmcplugin
import xbmcgui
import xbmcaddon
import xbmcvfs
import json
import sys
from urllib.parse import urlencode, parse_qsl

# --------- Основные переменные ---------
ADDON_HANDLE = int(sys.argv[1])
BASE_URL = sys.argv[0]
addon = xbmcaddon.Addon()
addon_id = addon.getAddonInfo('id')

profile_path = addon.getAddonInfo('profile')
file_path = profile_path + "user-chosen_icons.txt"
sections_file = addon.getAddonInfo('path') + "sections.json"

# Создаём папку, если нет
if not xbmcvfs.exists(profile_path):
    xbmcvfs.mkdirs(profile_path)

# Создаём файл, если нет
if not xbmcvfs.exists(file_path):
    f = xbmcvfs.File(file_path, 'w')
    f.write(b"")
    f.close()


# Чтение JSON
if xbmcvfs.exists(sections_file):
    f = xbmcvfs.File(sections_file, 'r')
    sections_content = f.read()  # уже str, decode не нужен
    f.close()
    SECTIONS = json.loads(sections_content)


# --------- Построение URL ---------
def build_url(params):
    return f"{BASE_URL}?{urlencode(params)}"

# --------- Сохранение выбранной иконки ---------
def save_chosen_icon(icon_name):
    try:
        # Читаем текущий контент
        if xbmcvfs.exists(file_path):
            f = xbmcvfs.File(file_path, 'r')
            content = f.read()
            f.close()
        else:
            content = b""

        # Записываем старое + новое
        f = xbmcvfs.File(file_path, 'w')
        if content:
            f.write(content)
        f.write((icon_name + "\n").encode('utf-8'))
        f.close()

        xbmcgui.Dialog().notification("Сохранено!", icon_name, icon_name, 3000)
    except Exception as e:
        xbmcgui.Dialog().notification("Error saving icon", str(e), '', 5000)

# --------- Список разделов ---------
def list_sections():
    for section in SECTIONS:
        li = xbmcgui.ListItem(label=section)
        li.setArt({'icon': 'DefaultFolder.png', 'thumb': 'DefaultFolder.png'})
        url = build_url({'action': 'list_items', 'section': section})
        xbmcplugin.addDirectoryItem(ADDON_HANDLE, url, li, isFolder=True)
    xbmcplugin.endOfDirectory(ADDON_HANDLE)

# --------- Список иконок с подписью ---------
def list_items(section):
    for icon_name in SECTIONS.get(section, []):
        li = xbmcgui.ListItem(label=icon_name)
        li.setArt({'icon': icon_name, 'thumb': icon_name})
        li.setInfo('video', {
            'plot': f'[B]При нажатии название иконки будет сохранено в файле [/B] \n{file_path}'
        })
        url = build_url({'action': 'choose_icon', 'icon': icon_name})
        xbmcplugin.addDirectoryItem(ADDON_HANDLE, url, li, isFolder=False)
    xbmcplugin.endOfDirectory(ADDON_HANDLE)

# --------- Маршрутизация ---------
def router(params):
    action = params.get('action')
    if action == 'list_items':
        list_items(params.get('section'))
    elif action == 'choose_icon':
        save_chosen_icon(params.get('icon'))
        xbmcplugin.endOfDirectory(ADDON_HANDLE, succeeded=False)
    else:
        list_sections()

# --------- Запуск ---------
if __name__ == '__main__':
    params = dict(parse_qsl(sys.argv[2][1:]))
    router(params)

