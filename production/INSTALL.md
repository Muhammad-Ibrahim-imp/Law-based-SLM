# Install Laya

Laya uses one installable web app for phones and desktops. Deploy the existing
FastAPI service over HTTPS using production/DEPLOYMENT.md. The server already
serves the client. No JavaScript build or separate mobile server is required.

The client ZIP contains the public web assets for an existing Laya deployment.
It excludes the server, models, data, credentials and chat history. To deploy
the ZIP separately, serve index.html at /chat, home.html at /, sw.js at /sw.js
and the static directory at /static on the same HTTPS origin as the Laya API
and authentication routes. Serve sw.js as JavaScript. Opening the HTML directly
from disk will not work.

## Install on a device

- Android or desktop Chrome and Edge users can open the homepage and select
  **Install Laya**. Use the browser's install menu if prompted.
- On iPhone or iPad, open the site in Safari, tap Share, choose Add to Home
  Screen, then Add. Enable Open as Web App if offered.
- On a Mac with Safari, use File > Add to Dock.

Installed apps open /chat. Chat and sign-in need a connection. The service
worker stores only an offline notice. Guest chats still clear on refresh.

## Change models on the server

Pull the desired chat model into the same Ollama instance as the app. Set
SD1_MODEL_ID in the deployment environment to change the default. Optionally
set SD1_FAMILY_MODEL_ID, SD1_CRIMINAL_MODEL_ID or SD1_GENERAL_MODEL_ID.
Blank overrides inherit the default. Recreate the app service after changes.
On Windows, pass -ModelId to start_local.ps1 for the default and set the
role overrides in PowerShell before starting it. Clients need no update.

Direct mixed questions use each domain's model. A single grounded response
uses the first routed domain (family for a mixed request). Existing refusals
and source checks remain active. Test a replacement with the current prompt
format and token limits before deployment. The router tokenizer still estimates
length, so models with a different tokenizer may need adjusted budgets.

The Ollama chat protocol lives in production/ollama_chat.py. Change that
adapter for a different chat API. Embeddings and routing are independent.
Changing the embedding model requires rebuilding and validating the vector
index. Changing SD1_LAYA_CHECKPOINT requires a compatible router checkpoint.
