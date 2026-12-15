# Run and deploy SD-1

This setup runs the browser app, Python API, saved Laya checkpoint, Ollama, and SQLite on one Linux host. Caddy is the public HTTPS entry point. SQLite and the model endpoints stay on the host's private network. Keep one Python application worker so its reply limit applies across the app.

## Local preview on Windows

From the repository root, run the first command once per environment and the second whenever you want to start SD-1. The launcher expects the Laya checkpoint and its runtime in `results`, a Python installation with SD-1’s inference dependencies, and Ollama running with `qwen3.5:2b` installed.

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -File production\start_local.ps1 -Prepare
powershell -NoProfile -ExecutionPolicy Bypass -File production\start_local.ps1
```

Open `http://127.0.0.1:8082` and choose **Try it out** to open the account screen. Choose **Create an account** and use a username with 3–32 letters, digits, or underscores and a password with 15–128 characters. Send a message, sign out, sign back in, and reopen the saved chat. Sign out and choose **Continue as guest** to try a temporary conversation. Ask a follow-up, then refresh to clear the guest conversation.

The default local database is `production-data/chat.sqlite3`. It stores private account chats and password hashes. The local login currently has no self-service password reset. Guest messages go to the inference server for the reply and remain in the current browser page for follow-ups. They are excluded from SQLite.

To add Google as a third option, register `http://127.0.0.1:8082/auth/callback` on a development **Web application** OAuth client. Keep the JSON outside the repository and pass its path to the launcher. An Internal Google audience allows only organization members. [Google web server OAuth](https://developers.google.com/identity/protocols/oauth2/web-server) · [Google audience settings](https://support.google.com/cloud/answer/15549945)

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -File production\start_local.ps1 -OAuthClientFile "C:\path\to\google-web-client.json"
```

Open `http://127.0.0.1:8082/chat`. A first Google sign-in creates an SD-1 account and later sign-ins reopen that same account. Use the original sign-in method for existing saved chats. Google accounts are keyed by the verified Google subject. Username accounts are keyed separately, so a matching name or email cannot give access to an existing account.

### Google sign-in on the public site

1. In Google Auth Platform, configure Branding, Audience, and a **Web application** client. If people outside the organization will use it, select an External audience subject to your Google project's policies. Follow Google's publishing and verification instructions for that audience.
2. Register the exact URL `https://YOUR-HOST/auth/callback` under **Authorized redirect URIs**. Keep a separate client for local testing. On Windows, pass its downloaded JSON to the public launcher with `-OAuthClientFile`. With Docker Compose, supply the client ID and secret via your protected deployment environment.
3. For a service managed by another supervisor, supply `SD1_GOOGLE_CLIENT_ID` and either `SD1_GOOGLE_CLIENT_SECRET_FILE` (the path to a service-readable secret file) or `SD1_GOOGLE_CLIENT_SECRET`. Keep the file and the downloaded JSON readable only by authorized accounts. With both values absent, username login and guest access are available.
4. Keep HTTPS enabled and redact the callback query string at any reverse proxy that logs requests. After restarting, check the button appears at `/chat`. Sign in with an authorized Google account, sign out, then sign in again and reopen a saved chat.

The login service uses the authorization code flow with PKCE, a browser-bound single-use state, and nonce verification. SQLite stores the Google subject, verified email and name, Argon2id hashes for username accounts, and hashes of the app's session tokens. Google tokens are discarded after verification. The OAuth client secret lives in deployment configuration. [Google OpenID Connect](https://developers.google.com/identity/openid-connect/openid-connect) · [Google sign-in branding](https://developers.google.com/identity/branding-guidelines)

## Share a free HTTPS demo from your Windows PC

### Restart the SD-1 demo using srv.us

This demo uses a dedicated SSH key kept under the ignored `production-data` directory. srv.us derives the public address from that key and the tunnel number. Keep the same key and use tunnel `1` to recover the same address after reconnecting. [srv.us documentation](https://docs.srv.us/)

1. From the repository root, run the tunnel in one Command Prompt and copy the displayed HTTPS origin without the final slash.

   ```cmd
   powershell -NoProfile -ExecutionPolicy Bypass -File production\keep_public_tunnel.ps1
   ```

2. From the repository root in a second Command Prompt, start the app. Replace the example origin with the displayed address.

   ```cmd
   powershell -NoProfile -ExecutionPolicy Bypass -File production\start_local.ps1 -Port 8084 -PublicOrigin "https://your-address.srv.us" -Database "production-data/public-demo.sqlite3"
   ```

3. Open the HTTPS address from a phone using mobile data. Choose **Continue as guest** to test streaming or **Create an account** to check saved chats. Keep the laptop awake, Ollama running, and both commands active. The tunnel launcher retries after disconnections with a 5–60 second delay. Close its console to stop a foreground launcher. After reboot, start both commands again.

### Tailscale Funnel alternative

Tailscale Funnel can give a personal, noncommercial demo a public `*.ts.net` HTTPS address. Laya, Ollama, and the database still run on your PC. It must stay awake and connected while others use it. Funnel is a beta service with bandwidth limits. Install Tailscale and sign in with the account that owns the demo or ask a parent, guardian, or school administrator to set up the account and approve Funnel. [Install Tailscale on Windows](https://tailscale.com/docs/install/windows) · [Funnel setup](https://tailscale.com/docs/features/tailscale-funnel) · [Personal plan](https://tailscale.com/pricing)

1. In one Command Prompt, start the HTTPS tunnel and copy the URL it displays. The first run may ask you to enable HTTPS and Funnel in the browser. This tunnel is public while it runs.

   ```cmd
   tailscale funnel 8084
   ```

2. In another Command Prompt, go to the project directory and launch SD-1. Replace the example `https://` origin with the exact URL copied above, without a trailing slash. This uses a separate SQLite file for demo users.

   ```cmd
   powershell -NoProfile -ExecutionPolicy Bypass -File production\start_local.ps1 -Port 8084 -PublicOrigin "https://your-pc.your-tailnet.ts.net" -Database "production-data/demo.sqlite3" -TrustLoopbackProxy
   ```

3. Open the HTTPS URL on a phone using mobile data. Try guest streaming, then use two test accounts to confirm that saved chats stay private. Keep both windows running for the duration of the demo. Press Ctrl+C in the Funnel window to stop public access.

Render’s free web service has 512 MB RAM and an ephemeral filesystem. Vercel’s Python functions have a 500 MB uncompressed bundle limit and temporary writable disk. SD-1’s Laya weights alone are about 843 MB on disk. Use the Windows demo above or a school-provided Linux host if you have one. [Render pricing](https://render.com/pricing) · [Render free services](https://render.com/docs/free) · [Vercel Python](https://vercel.com/docs/functions/runtimes/python) · [Vercel filesystem](https://vercel.com/docs/functions/runtimes)

## Prepare the public host

1. Choose a Linux host you control with Docker Compose and enough memory for Laya and Qwen. Point a DNS name such as `chat.example.com` at it. Permit inbound TCP 80 and 443 for Caddy, and use your normal restricted SSH access for administration.
2. If you want Google sign-in, use a production **Web application** OAuth client and add `https://chat.example.com/auth/callback` as an authorized redirect URI, using your real domain. The scheme, host, and path must match exactly. [Google OAuth production requirements](https://developers.google.com/identity/protocols/oauth2/production-readiness/policy-compliance)
3. Copy this project to the host, including `System Design/sd1.py`, the production files, and the two router scripts. Transfer the three model directories listed in the Compose mounts. These are the Qwen tokenizer, pinned Laya runtime, and finalized Laya inference bundle under `results`. The container mounts them read-only. Keep the original checkpoint and avoid placing chat database files in the upload.
4. From the project root on the server, create `.env.production` from `.env.production.example`. Set `SD1_DOMAIN`. If you configured Google, set both `SD1_GOOGLE_CLIENT_ID` and `SD1_GOOGLE_CLIENT_SECRET`. Set file permissions to the deployment account only, for example `chmod 600 .env.production`.

## Start the site

```sh
docker compose --env-file .env.production -f compose.production.yaml up -d ollama
docker compose --env-file .env.production -f compose.production.yaml exec ollama ollama pull qwen3.5:2b
docker compose --env-file .env.production -f compose.production.yaml up -d --build
docker compose --env-file .env.production -f compose.production.yaml ps
```

Open your HTTPS URL. Caddy can obtain a certificate when the domain resolves to the host and ports 80 and 443 are reachable. Check `https://your-domain/health`, then sign in, send a short message, and reopen that chat. Use a second test account to confirm the first account's chats are private. [Caddy HTTPS requirements](https://caddyserver.com/docs/automatic-https)

The app admits six active replies by default across guests and accounts. Set `SD1_MAX_ACTIVE` from 1 to 128 based on measurements. This includes replies waiting on Laya or Ollama. When full, new reply requests get HTTP 503 and a `Retry-After` header. All reply slots may be used by guests. Signed-in accounts can run two replies across separate chats by default, with one reply at a time per chat. The same IP may submit 30 username signup or sign-in requests per minute. Up to 30 password requests can be active, with four workers sharing the Argon2 work and a busy response when admission is full.

Laya uses one CPU model to route the current question from each request. It uses six PyTorch threads by default and collects up to the configured admission limit, with a collection window of up to 20 milliseconds. It splits collected questions into model passes of at most 30,720 padded tokens to limit working memory. Qwen receives recent history for answer generation. The routing window defaults to 1,024 tokens including the decision template. Set `SD1_ROUTING_TOKENS` to 512 for the checkpoint training length or up to the encoder limit of 8,192 for evaluation. Confirm routing quality on long input before increasing it.

Qwen defaults to 4,096 context tokens including the reply budget. Set `SD1_CONTEXT_TOKENS` as high as 262,144 for the bundled Qwen model if the runner has enough memory. SD-1 passes that window as `num_ctx` on every inference request. Each answer profile uses its own Ollama model tag. Ollama manages placement and generation slots per model. The earlier six-reply benchmark used only Qwen3.5 2B and must be repeated with all three models. The Linux Compose setup requests two generation slots unless you set `SD1_OLLAMA_PARALLEL` in your private deployment environment. The Windows launcher below requests eight. [Ollama concurrency settings](https://docs.ollama.com/faq#how-does-ollama-handle-concurrent-requests)

Questions accept up to 262,144 characters. Guest history accepts up to 100 complete turns and 512 KiB of UTF-8 text. Message endpoints accept up to 5 MiB of JSON. The model token budget still applies, and earlier complete turns are removed as needed. Guest history stays in the open browser tab.

### Install the specialist models

SD-1 expects these local Ollama tags:

| Route | Ollama tag | Override |
|---|---|---|
| Family Law | dpo-c-750-rft-4-500:latest | SD1_FAMILY_MODEL_ID |
| Criminal Law | dpo-a-250-rft-4-500:latest | SD1_CRIMINAL_MODEL_ID |
| None | qwen3.5:2b | SD1_MODEL_ID |

Both calls Family then Criminal with the same recent chat history and question.
If a specialist is missing, its route reports an inference error. It does not substitute the general model.

Use existing Ollama tags, or create each tag from its merged Ollama-compatible GGUF export. For a GGUF, put a Modelfile beside it with a line such as `FROM ./model.gguf`, using the actual filename. Run `ollama create dpo-c-750-rft-4-500 -f <family-Modelfile>` and `ollama create dpo-a-250-rft-4-500 -f <criminal-Modelfile>`, replacing the placeholders with your paths. Keep the model's training chat template. The app fits context using the shared Qwen tokenizer and chat template in `results/qwen-demo`; specialist exports must be compatible with these. For Docker, import into the Ollama container's model store and pass any tag overrides into the app container.

### Run the measured 2B setup on Windows

Quit Ollama from the system tray first. The benchmark used Ollama 0.40.21. In one PowerShell window, start Ollama with eight generation slots, a 4,096-token context, Flash Attention, a q8_0 KV cache, and a queue limit of 126.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File production\start_ollama.ps1
```

In a second window, start SD-1 with its defaults. Keep your existing port, public origin, database, and OAuth arguments. To override the Laya thread count, use `-LayaThreads` or `SD1_LAYA_THREADS`.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File production\start_local.ps1
```

Six concurrent users reached 4.27 s p95 first text in the repeat burst and 3.13 s under sustained traffic. Eight users came close to the five-second limit at 4.83 s, and 16 users exceeded it at 8.17 s. Eight Ollama slots used less VRAM and came within 0.11 s of 16 slots in the six-user comparison. The sustained run completed 53 replies, saved all 27 signed-in turns, and peaked at 3,696 MiB of VRAM. These measurements apply to the reported Windows setup with Qwen3.5 2B.

To repeat the real-model burst, stop the regular app and run `python -m production.test_concurrency --clients 6 --real --rounds 3` with Ollama running. Use the project's virtual environment. For a separate storage and admission stress test, set `$env:SD1_MAX_ACTIVE = "126"` and run `python -m production.test_concurrency --clients 126` with the simulated model. Repeat with `--guest`. At that test cap the 127th request should get HTTP 503. Clear the override before restarting the regular app.

### Capacity decisions

- **Admission and hashing.** Keep password attempts in a bounded queue, with four workers so password memory and CPU use have a ceiling. At Argon2's current 64 MiB per-operation default, four active hashes use about 256 MiB before overhead. Thirty active hashes would use about 1.9 GiB before overhead.
- **Routing.** A FIFO queue and one model reuse the current PyTorch checkpoint. Batched inference processes a list of independent prompts and returns a label for each. The configured app cap bounds outstanding routing demand, and the collection delay adds up to 20 milliseconds before model work when the queue is otherwise empty.
- **Context.** Exponential search followed by binary search finds a recent suffix with few tokenizer passes. Raising both windows comes with additional CPU or cache memory. Qwen's window can grow independently of the routing window.
- **Alternatives.** NVIDIA Triton provides configurable batching and metrics if classification needs a dedicated service. vLLM provides continuous batching for token generation if compatible Linux/CUDA deployment and generation throughput justify changing runtimes. PostgreSQL makes sense when multiple app hosts need one shared database. Redis can coordinate admission and limits across processes. Keeping these pieces in one app avoids extra services on the current laptop.

To run the local API checks, install the web requirements and `httpx2`, then run `python -m unittest discover -s production/tests -v` from the repo root. These tests use a temporary database and a simulated Google token exchange.

## Back up saved chats

Run a consistent SQLite backup into the private backup volume, then copy it off the server to encrypted storage. Pick a new filename each time. Backups contain account and chat data.

```sh
docker compose --env-file .env.production -f compose.production.yaml exec app python -m production.backup /backups/chat-2026-11-25.sqlite3
install -d -m 0700 ./production-data
docker compose --env-file .env.production -f compose.production.yaml cp app:/backups/chat-2026-11-25.sqlite3 ./production-data/chat-2026-11-25.sqlite3
chmod 600 ./production-data/chat-2026-11-25.sqlite3
```

Check backup integrity with `PRAGMA integrity_check` in a separate copy. To restore onto a fresh host, initialize the stack's volumes, stop the app, and put the verified backup in the new chat volume at `/data/chat.sqlite3` with ownership for UID 10001. Clear restored `sessions` and `pending_logins` rows before starting the app so users sign in again. Decide how long to retain backups and remove expired copies, including backups that may still contain data deleted from the live app.
