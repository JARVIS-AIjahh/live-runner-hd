#!/usr/bin/env python3
"""Per-run YouTube live broadcast: create broadcast + stream, bind, print RTMP ingest URL.

Why: the channel's persistent stream key is bound to ONE video, so every new live
overwrites that video's title/thumbnail/archive. Creating a fresh broadcast and stream
per run gives every class its own video and keeps older replays intact.

Usage:
  yt_broadcast.py create    -> creates broadcast+stream, binds them, writes state file
  yt_broadcast.py cleanup   -> deletes the broadcast+stream recorded in the state file
  yt_broadcast.py url       -> prints the RTMP URL from the state file

Env (create):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN   OAuth for the channel
  BC_TITLE        broadcast title (default: "Live class")
  BC_PRIVACY      public | unlisted | private        (default: public)
  BC_START        ISO8601 start time (default: now, UTC)
  BC_STATE_FILE   state path (default: yt_broadcast.json)
  GITHUB_ENV      when set, RTMP_URL / YT_BROADCAST_ID are appended for later steps
"""
import json, os, sys, urllib.parse, urllib.request, datetime

API = "https://www.googleapis.com/youtube/v3/"
TOKEN_URL = "https://oauth2.googleapis.com/token"


def token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    with urllib.request.urlopen(TOKEN_URL, data) as r:
        return json.load(r)["access_token"]


def call(tok, path, method="POST", params=None, body=None):
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + tok)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        msg = e.read().decode()[:800]
        raise SystemExit(f"YouTube API {path} failed {e.code}: {msg}")


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def state_path():
    return os.environ.get("BC_STATE_FILE", "yt_broadcast.json")


def load_state():
    p = state_path()
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        return json.load(f)


def save_state(st):
    with open(state_path(), "w") as f:
        json.dump(st, f, indent=2)


def cmd_create():
    tok = token()
    title = os.environ.get("BC_TITLE", "Live class")
    privacy = os.environ.get("BC_PRIVACY", "public")
    start = os.environ.get("BC_START") or now_iso()

    bc = call(tok, "liveBroadcasts", params={"part": "snippet,status,contentDetails"}, body={
        "snippet": {"title": title[:100], "scheduledStartTime": start},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
        "contentDetails": {
            "enableAutoStart": True,
            "enableAutoStop": True,
            "enableDvr": True,
            "recordFromStart": True,
            "latencyPreference": "normal",
        },
    })
    bc_id = bc["id"]

    st = call(tok, "liveStreams", params={"part": "snippet,cdn,contentDetails"}, body={
        "snippet": {"title": (title[:80] + " stream")[:128]},
        "cdn": {"frameRate": "30fps", "resolution": "1080p", "ingestionType": "rtmp"},
        "contentDetails": {"isReusable": False},
    })
    stream_id = st["id"]
    ingest = st["cdn"]["ingestionInfo"]
    addr, name = ingest["ingestionAddress"], ingest["streamName"]

    call(tok, "liveBroadcasts/bind", params={"id": bc_id, "streamId": stream_id, "part": "id,contentDetails"})

    state = {"broadcast_id": bc_id, "stream_id": stream_id,
             "watch_url": f"https://www.youtube.com/watch?v={bc_id}",
             "rtmp_url": addr.rstrip("/") + "/" + name, "title": title,
             "privacy": privacy, "created": now_iso()}
    save_state(state)

    # never print the stream key: mask it in Actions logs
    if os.environ.get("GITHUB_ENV"):
        with open(os.environ["GITHUB_ENV"], "a") as f:
            f.write(f"RTMP_URL={state['rtmp_url']}\n")
            f.write(f"YT_BROADCAST_ID={bc_id}\n")
    print(f"created broadcast {bc_id} (privacy {privacy}) with stream {stream_id}")
    print(f"watch url: {state['watch_url']}")
    print("rtmp url: <masked>")


def cmd_cleanup():
    st = load_state()
    if not st:
        print("no state file, nothing to clean")
        return
    tok = token()
    if st.get("broadcast_id"):
        try:
            got = call(tok, "liveBroadcasts", method="GET",
                       params={"id": st["broadcast_id"], "part": "id,status"})
            life = (got.get("items") or [{}])[0].get("status", {}).get("lifeCycleStatus", "")
            if life in ("live", "complete"):
                # never delete a broadcast that actually went live: that is the class archive
                print(f"broadcast {st['broadcast_id']} is {life}, keeping it")
            else:
                call(tok, "liveBroadcasts", method="DELETE", params={"id": st["broadcast_id"]})
                print("deleted unused broadcast", st["broadcast_id"], f"(was {life or 'unknown'})")
        except SystemExit as e:
            print(str(e)[:200])
    if st.get("stream_id"):
        try:
            call(tok, "liveStreams", method="DELETE", params={"id": st["stream_id"]})
            print("deleted stream", st["stream_id"])
        except SystemExit as e:
            print(str(e)[:200])


def cmd_url():
    st = load_state()
    if not st.get("rtmp_url"):
        raise SystemExit("no rtmp url in state file")
    print(st["rtmp_url"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "create"
    {"create": cmd_create, "cleanup": cmd_cleanup, "url": cmd_url}.get(cmd, cmd_create)()
