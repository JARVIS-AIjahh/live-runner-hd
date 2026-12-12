# live-runner-hd

Streams media from the `v1` release to YouTube over RTMP, so a recorded class can run as a live.

## How a run behaves (read this before sizing a dispatch)

- `stream.py` plays from `start` to the **end of the asset set**. There is no `-t`: `duration` only gates the workflow's job-length validation and the exit check that runs after ffmpeg ends. A run therefore ends on its own when the media ends, not at `duration`.
- To choose a run's length, choose the assets and the start offset. Do not rely on `duration` to stop it.
- Job cap: `timeout-minutes: 350`, `MAX_STREAM_MINUTES: 330` with a 20-minute setup reserve. Size a day's chunk to roughly 3.5 to 4.5 hours of stream so it never approaches the cap. If a run would cross 330 minutes, cancel the job at the mark you want.
- One stream per stream key. The `RTMP_KEY` repo secret belongs to one channel at a time. Swap it when running another channel, then put it back.
- Multiple assets are concatenated with `-c copy` before streaming, so keep them the same codec. Each asset must be under 2 GB (GitHub release limit).
- A stall is survivable: if ffmpeg stops reporting progress for 12 s it is killed and restarted from where it stopped, inside the same job.

## Staging media from Telegram (fast path)

Serial Telethon downloads run at about 0.5 MB/s here, which is 10+ minutes per class.
Downloading each file in parallel byte ranges gets about 4.6 MB/s, so a 300 MB class lands in
roughly a minute. Uploading to the release runs at about 15 MB/s.

Use `tools/tg_par.py`: it splits the file into N parts, downloads the parts concurrently with
`client.iter_download(offset=...)`, then concatenates them. Re-running it resumes each part from
its current size.

    python3 tools/tg_par.py <message_id> /path/out.mp4 <seconds_budget> <parts>

The script reads the Telegram session string, API id and API hash from files whose paths are given
in the `TG_SESSION_FILE`, `TG_API_ID_FILE` and `TG_API_HASH_FILE` environment variables. Never commit
credentials.
