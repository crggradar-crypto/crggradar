"""Kikeresi a Telegram csoport/csatorna azonosítóját, hogy ne kelljen kézzel beállítani.

Sorrend: TELEGRAM_CHAT_ID titok (ha van) -> adat/telegram-chat.txt -> a bot getUpdates listája
(a bot csoportba vételekor érkező esemény). A megtalált azonosítót elmenti adat/telegram-chat.txt-be.
Kimenet: az azonosító a szabványos kimenetre, vagy üres, ha még nincs.
"""
import json, os, sys, urllib.request

FAJL = 'adat/telegram-chat.txt'
TIPUSOK = {'group', 'supergroup', 'channel'}


def main():
    chat = (os.environ.get('CHAT') or '').strip()
    if chat:
        print(chat); return
    if os.path.exists(FAJL):
        chat = open(FAJL).read().strip()
        if chat:
            print(chat); return
    token = (os.environ.get('TOKEN') or '').strip()
    if not token:
        return
    try:
        with urllib.request.urlopen(f'https://api.telegram.org/bot{token}/getUpdates', timeout=20) as r:
            adat = json.load(r)
    except Exception as e:
        print(f'getUpdates hiba: {type(e).__name__}', file=sys.stderr); return
    talalt = None
    for u in adat.get('result', []):
        for kulcs in ('my_chat_member', 'message', 'channel_post', 'edited_message', 'chat_member'):
            m = u.get(kulcs)
            if not isinstance(m, dict):
                continue
            c = m.get('chat') or {}
            if c.get('type') in TIPUSOK:
                talalt = c.get('id')
            if m.get('migrate_to_chat_id'):
                talalt = m['migrate_to_chat_id']
    if talalt is None:
        print('Még nincs csoport a bot eseményei között.', file=sys.stderr); return
    os.makedirs('adat', exist_ok=True)
    open(FAJL, 'w').write(f'{talalt}\n')
    print(talalt)


main()
