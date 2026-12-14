#!/usr/bin/env python3
"""Download one Telegram video into the runner's temp dir, without any release asset.

Env: TG_SESSION_STRING, TG_API_ID, TG_API_HASH, TG_CHAT_ID, TG_MSG_ID, DEST
Prints size and duration. Never prints credentials.
"""
import asyncio, os, sys
from telethon import TelegramClient
from telethon.sessions import StringSession

S = os.environ['TG_SESSION_STRING'].strip()
AID = int(os.environ['TG_API_ID'].strip())
AH = os.environ['TG_API_HASH'].strip()
CHAT = int(os.environ['TG_CHAT_ID'].strip())
MSG = int(os.environ['TG_MSG_ID'].strip())
DEST = os.environ['DEST']

async def main():
    c = TelegramClient(StringSession(S), AID, AH)
    await c.connect()
    m = await c.get_messages(CHAT, ids=MSG)
    if m is None or m.file is None:
        print('ERROR: no media on that message'); sys.exit(2)
    print('remote:', m.file.name, m.file.size, 'bytes', getattr(m.file, 'duration', None), 's', flush=True)
    path = await c.download_media(m, file=DEST)
    print('saved:', path, os.path.getsize(path), 'bytes', flush=True)
    await c.disconnect()

asyncio.run(main())
