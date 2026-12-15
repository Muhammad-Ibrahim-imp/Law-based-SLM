# Run and deploy SD-1

This setup runs the browser app, Python API, saved Laya router, Qwen3.5 2B through Ollama, Qdrant, and SQLite on one Linux host. Caddy is the public HTTPS entry point. SQLite and model/vector endpoints stay on the host's private network. Keep one Python application worker so its request limit applies across the app.

## Local preview on Windows

From the repository root, run the first command once per environment and the second whenever you want to start SD-1. The launcher expects the Laya checkpoint and its runtime in `results`, a Python installation with SD-1’s inference dependencies, Ollama running with `qwen3.5:2b` and `nomic-embed-text` installed, and either a Qdrant endpoint with a populated `legal_chunks` alias or a persistent embedded-Qdrant snapshot. For a shared/server index, run `docker run -d --name law-qdrant -p 127.0.0.1:6333:6333 -v law-qdrant:/qdrant/storage qdrant/qdrant:v1.16.2` and stop it with `docker stop law-qdrant` when finished. For a single-process local preview without the server, build and validate an unpromoted snapshot with `python -m scripts.build_legal_index`, then pass its storage directory, exact versioned collection name, and manifest model digest to the launcher: `-QdrantPath production-data\legal-qdrant -QdrantCollection <snapshot> -EmbeddingRevision <model_digest>`. Embedded storage allows one process at a time; finish building before starting the API.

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
3. Copy this project to the host, including `System Design/sd1.py`, `legal_rag/`, the production files, and the two router scripts. Transfer the model directories listed in the Compose mounts. The container mounts model files read-only. Keep the original checkpoint and avoid placing chat database files in the upload.
4. From the project root on the server, create `.env.production` from `.env.production.example`. Set `SD1_DOMAIN`. If you configured Google, set both `SD1_GOOGLE_CLIENT_ID` and `SD1_GOOGLE_CLIENT_SECRET`. Set file permissions to the deployment account only, for example `chmod 600 .env.production`.

## Start the site

```sh
docker compose --env-file .env.production -f compose.production.yaml up -d ollama
docker compose --env-file .env.production -f compose.production.yaml exec ollama ollama pull qwen3.5:2b
docker compose --env-file .env.production -f compose.production.yaml exec ollama ollama pull nomic-embed-text
docker compose --env-file .env.production -f compose.production.yaml up -d --build
docker compose --env-file .env.production -f compose.production.yaml ps
```

Open your HTTPS URL. Caddy can obtain a certificate when the domain resolves to the host and ports 80 and 443 are reachable. Check `https://your-domain/health`, then sign in, send a short message, and reopen that chat. Use a second test account to confirm the first account's chats are private. [Caddy HTTPS requirements](https://caddyserver.com/docs/automatic-https)

The server deployment connects to Qdrant over the private `inference` network and persists its index in the `legal_index` volume. Ollama serves both Qwen3.5 2B and `nomic-embed-text` for dense retrieval. Do not expose Qdrant publicly. Ingest and validate a corpus snapshot before serving grounded answers. For server-backed Qdrant, verify the `legal_chunks` alias points to that checked snapshot; for embedded Qdrant, configure `LEGAL_QDRANT_PATH` and the exact versioned collection name directly. The state selector is saved per chat; retrieval applies the selected state, optional secondary state, and federal law. Missing or weak coverage returns an insufficient-coverage refusal; generation or storage errors are surfaced separately. See [architecture and state runbook](ARCHITECTURE.md).

The default configuration admits 30 active reply requests and allows two active replies per user. It requests two parallel Ollama generations. A setting of 30 Ollama slots requires separate verification on the deployment hardware.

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
