#!/usr/bin/env python3
"""Fetch one or more Telegram videos in parallel byte ranges, then concat if needed.

Env: TG_SESSION_STRING, TG_API_ID, TG_API_HASH, TG_CHAT_ID, TG_MSG_IDS (comma list),
     DEST (final path), PARTS (default 8)
Prints sizes and timing; never prints credentials.
"""
import asyncio, os, sys, time
from telethon import TelegramClient
from telethon.sessions import StringSession

S = os.environ['TG_SESSION_STRING'].strip()
AID = int(os.environ['TG_API_ID'].strip())
AH = os.environ['TG_API_HASH'].strip()
CHAT = int(os.environ['TG_CHAT_ID'].strip())
MSGS = [int(x) for x in os.environ['TG_MSG_IDS'].replace(' ', '').split(',') if x]
DEST = os.environ['DEST']
PARTS = max(1, int(os.environ.get('PARTS', '8')))
TMP = os.path.dirname(DEST) or '.'

async def part(client, msg, start, end, path):
    want = end - start
    have = os.path.getsize(path) if os.path.exists(path) else 0
    if have >= want:
        return
    with open(path, 'ab') as f:
        async for chunk in client.iter_download(msg, offset=start + have, request_size=512 * 1024):
            room = want - have
            if room <= 0:
                break
            f.write(chunk[:room]); have += min(len(chunk), room)
            if have >= want:
                break

async def one(client, msg_id, out):
    m = await client.get_messages(CHAT, ids=msg_id)
    if m is None or m.file is None:
        print('ERROR: message %s has no media' % msg_id); sys.exit(2)
    size = m.file.size
    print('msg %s: %s %d bytes %s s' % (msg_id, m.file.name, size, getattr(m.file, 'duration', None)), flush=True)
    t0 = time.time()
    bounds = [(size * i // PARTS, size * (i + 1) // PARTS) for i in range(PARTS)]
    paths = ['%s.p%d' % (out, i) for i in range(PARTS)]
    await asyncio.gather(*[part(client, m, a, b, p) for (a, b), p in zip(bounds, paths)])
    with open(out, 'wb') as w:
        for p in paths:
            with open(p, 'rb') as r:
                while True:
                    buf = r.read(4 << 20)
                    if not buf: break
                    w.write(buf)
            os.remove(p)
    got = os.path.getsize(out)
    print('saved %s %d bytes in %.1fs' % (out, got, time.time() - t0), flush=True)
    if got != size:
        print('ERROR: size mismatch for %s' % msg_id); sys.exit(3)

async def main():
    c = TelegramClient(StringSession(S), AID, AH)
    await c.connect()
    outs = []
    for i, mid in enumerate(MSGS):
        o = '%s/part%d.mp4' % (TMP, i)
        await one(c, mid, o); outs.append(o)
    await c.disconnect()
    if len(outs) == 1:
        os.replace(outs[0], DEST)
    else:
        with open('%s/list.txt' % TMP, 'w') as f:
            for o in outs: f.write("file '%s'\n" % o)
        import subprocess
        subprocess.check_call(['ffmpeg','-v','error','-f','concat','-safe','0','-i','%s/list.txt' % TMP,'-c','copy',DEST])
        for o in outs: os.remove(o)
        print('concatenated %d assets -> %s %d bytes' % (len(outs), DEST, os.path.getsize(DEST)), flush=True)
    print('DONE', DEST, os.path.getsize(DEST), flush=True)

asyncio.run(main())
