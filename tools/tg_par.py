"""Parallel byte-range Telegram downloader.

Usage:
    python3 tg_par.py <message_id> <dest_path> <seconds_budget> [parts] [channel_id]

Why: a serial Telethon download runs at about 0.5 MB/s. Splitting the file into parts and
downloading them concurrently with iter_download(offset=...) reaches several MB/s.

Re-running resumes each part from its current size, so a download can be done in several
short runs. Credentials come from files named by TG_SESSION_FILE / TG_API_ID_FILE /
TG_API_HASH_FILE; they are never printed.
"""
import asyncio, os, sys, time
from telethon import TelegramClient
from telethon.sessions import StringSession

SESSION = open(os.environ['TG_SESSION_FILE']).read().strip()
API_HASH = open(os.environ['TG_API_HASH_FILE']).read().strip()
API_ID = int(open(os.environ['TG_API_ID_FILE']).read().strip())
CHANNEL = int(os.environ.get('TG_CHANNEL_ID', '0'))


async def part(client, msg, start, end, path, stop):
    want = end - start
    have = os.path.getsize(path) if os.path.exists(path) else 0
    if have >= want:
        return
    with open(path, 'ab') as f:
        async for chunk in client.iter_download(msg, offset=start + have, request_size=512 * 1024):
            room = want - have
            if room <= 0:
                return
            f.write(chunk[:room])
            have += min(len(chunk), room)
            if have >= want or time.time() > stop:
                return


async def main():
    mid, dest = int(sys.argv[1]), sys.argv[2]
    budget = float(sys.argv[3])
    parts = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    channel = int(sys.argv[5]) if len(sys.argv) > 5 else CHANNEL
    async with TelegramClient(StringSession(SESSION), API_ID, API_HASH) as client:
        entity = await client.get_entity(channel)
        msg = await client.get_messages(entity, ids=mid)
        size = msg.file.size
        step = size // parts
        stop = time.time() + budget
        jobs = []
        for i in range(parts):
            a = i * step
            b = size if i == parts - 1 else (i + 1) * step
            jobs.append(part(client, msg, a, b, f'{dest}.p{i}', stop))
        await asyncio.gather(*jobs, return_exceptions=True)
        total = sum(os.path.getsize(f'{dest}.p{i}') for i in range(parts) if os.path.exists(f'{dest}.p{i}'))
        print(f'{total/1e6:.1f}MB of {size/1e6:.1f}MB')
        if total >= size - 1000:
            with open(dest, 'wb') as out:
                for i in range(parts):
                    p = f'{dest}.p{i}'
                    if os.path.exists(p):
                        with open(p, 'rb') as fh:
                            out.write(fh.read())
            print(f'assembled {os.path.getsize(dest)}')


asyncio.run(main())
