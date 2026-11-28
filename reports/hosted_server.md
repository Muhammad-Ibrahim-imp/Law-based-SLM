# Hosted implementation checkpoint

The first server prototype accepts multi-turn conversations. The router and the selected specialists receive the same recent transcript, including the latest question. Each model tokenizes it with its own tokenizer and has its own generation cache where applicable. Model-specific input limits still apply.

Start the service from the repository root in a Python environment with PyTorch, the project dependencies, and the matching Laya package installed.

```powershell
python -m scripts.serve_law --router "path/to/laya-export" --family "path/to/family-config.json" "path/to/family-checkpoint.pt" --criminal "path/to/criminal-config.json" "path/to/criminal-checkpoint.pt" --device cuda
```

Use trusted specialist checkpoints. Omit the device flag to run on CPU. Send requests to the loopback endpoint.

```powershell
$url = 'http://127.0.0.1:8000/v1/ask'
$first = Invoke-RestMethod $url -Method Post -ContentType 'application/json' -Body (
    @{question = 'What does legal custody mean?'} | ConvertTo-Json
)
Invoke-RestMethod $url -Method Post -ContentType 'application/json' -Body (
    @{question = 'How does it differ from physical custody?'; conversation_id = $first.conversation_id} | ConvertTo-Json
)
```

Omit the ID to start a new conversation. Treat the returned ID as a secret since holding it grants access to continue that conversation. The prototype keeps up to 256 recent conversations and four completed turns per conversation in process memory. History is lost on restart. Ollama mode admits up to five in-flight requests. Other backends admit one. Excess requests receive HTTP 503.

Before hosting publicly, add authenticated session ownership and a production ingress with TLS and request limits. Verify that the supplied checkpoints are the intended legal specialists, measure routing and answer quality on follow-up questions, and run the concurrency benchmark from the requirements document on the target host.

## Qwen demo first

From the repo root in PowerShell, use the saved Laya export and the runtime that matches it. Run with an environment that has PyTorch and Transformers with Qwen3.5 support. The first launch downloads Qwen unless you pass a local model folder to the demo flag.

```powershell
$run = Resolve-Path 'results/laya_routing/c-20261115-finalist-02'
$env:PYTHONPATH = "$run/runtime/3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
python -m scripts.serve_law --router "$run/final/final-inference" --demo-qwen Qwen/Qwen3.5-0.8B
```

Open a second terminal and use the two requests above. In the response, inspect route, profiles, and request_id. Try a separate conversation with "Hello!" to exercise the General profile when Laya selects None. Try family and criminal questions separately before trying a combined question. The observed route always comes from Laya. Reusing the conversation ID sends the recent turns to both routing and generation.

One Qwen checkpoint serves all three profiles. Their role prompts live in scripts/serve_law.py. The server logs the request ID, route, profile ID, and generation duration without logging the conversation text.
When the transcript exceeds the token budget, the server drops the oldest whole turns before handing the shared snapshot to the models. It returns HTTP 422 if the new question alone exceeds the budget.

## Run the Ollama prototype

Keep Ollama running and confirm that `ollama list` shows `qwen3.5:0.8b`. From the repository root, start the server in PowerShell.

```powershell
.\scripts\start_ollama_prototype.ps1
```

The launcher uses the repository's Laya virtual environment when available. Pass `-Python "C:\path\to\python.exe"` to select another environment with the project dependencies. Leave the first terminal open. Run this in a second terminal.

```powershell
$url = 'http://127.0.0.1:8000/v1/ask'
function Ask-Law($question, $conversationId) {
    $body = @{question = $question}
    if ($conversationId) { $body.conversation_id = $conversationId }
    Invoke-RestMethod $url -ContentType 'application/json' -Method Post -Body (
        $body | ConvertTo-Json
    )
}

Ask-Law 'Hello! Say hello briefly.'
$family = Ask-Law 'What is the difference between legal and physical child custody?'
$family | ConvertTo-Json -Depth 5
Ask-Law 'Can you explain physical custody in one sentence?' $family.conversation_id
Ask-Law 'What is the difference between robbery and burglary?'
Ask-Law 'How can allegations of a criminal assault affect child custody proceedings?'
```

Check the first request for route None and profile general. The custody and robbery questions should select family and criminal respectively. The combined question is a probe for Both. If Laya selects Both, expect two profile IDs and two answer sections. If it selects one profile, record the actual route as a routing result to investigate. Reusing the family conversation ID carries the earlier exchange into the follow-up. Omitting it starts a new conversation. Match the response request ID to the server log to see which profiles ran and how long they took.

Laya classifies the transcript. The server sends the same transcript to each selected profile with a different system prompt. Ollama generates each answer using the same local Qwen weights. The server stores the final reply for the next turn. Restarting the server clears the in-memory history.

## Iteration 1: Five simultaneous requests

Restart the server to load the concurrency changes. In a second terminal, use the same Python environment as the launcher to run these commands one at a time.

```powershell
python -m scripts.test_prototype_load --clients 5
python -m scripts.test_prototype_load --clients 10
python -m scripts.test_prototype_load --clients 1
```

The five-client burst checks capacity. All five should return HTTP 200 with nonempty replies. The ten-client burst tries to saturate the local prototype. Expect some HTTP 503 responses when all five slots are occupied. The one-client burst confirms that capacity is released afterward. Compare the elapsed times and keep an eye on the server's routing and generation logs. This test exercises short General replies. A separate round with Both requests is a heavier workload because each request runs two generations.

A slot covers one complete request. Laya classifies one transcript at a time. Once a request finishes routing, it can call Ollama while Laya classifies the next request. Ollama's configuration and hardware determine how many generations execute in parallel. The API admits five concurrent requests even if Ollama queues some of them internally.

The server allows one active turn per conversation. A second request using the same conversation ID during that turn receives HTTP 409. Laya and both selected profiles read the same transcript snapshot. After a successful reply, the server commits one complete turn and releases the slot. If inference fails, it releases the slot without committing a partial turn.

Observed on the local CPU prototype with real Laya and Ollama. Five simultaneous greetings returned five HTTP 200 responses in 15.92 to 39.37 seconds. Ten simultaneous greetings returned five HTTP 200 responses and five HTTP 503 responses. The rejected clients waited less than one second. A single request after the burst succeeded in 4.04 seconds. These figures capture one run. Repeat with warm and cold Ollama starts and a mix of routes before setting a latency target.
