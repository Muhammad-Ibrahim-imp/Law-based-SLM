# Law-based-SLM product requirements and system design

**Status:** Draft for review. Implementation begins after the design is approved.

## 1. What the project must deliver

Build a legal question-answering system for supported family-law and criminal-law questions. Laya selects which specialist handles a question. Users can access the system in two ways.

- **Offline mobile:** After installation and provisioning, users can launch the app, ask supported questions, and get answers without a network connection. For the first release, bundle every required model, tokenizer, configuration, and reference asset with the app or an explicitly installed offline package. If first launch must also work offline, test a fresh install with the bundle already present and networking disabled.
- **Hosted service:** Multiple users can submit questions at the same time. The service keeps their requests isolated, controls how much work it accepts, and returns useful errors when it reaches capacity.

Start with single-turn questions. Accounts, cloud sync, and persistent chat history are outside the first release. Define the supported jurisdiction, legal source cutoff, and intended audience before approving the legal evaluation.

## 2. Where the repository stands

- The [README](../README.md) proposes two approximately 200M-parameter specialists, an 8,192-token context, a SmolLM2 tokenizer, and Laya. Treat these as design inputs. Confirm the actual architecture, context limit, tokenizer, and inference artifacts for each release candidate.
- The [Laya runner](../scripts/run_laya_router.py) loads a local checkpoint, scores the four routes, and applies calibrated probabilities. The [Laya guide](../reports/README_laya.md) documents the planned final inference export. Check its availability and version before using it as a release dependency.
- The [generation CLI](../scripts/chat.py) loads an experiment checkpoint and performs text continuation. Its documented behavior establishes a generation entry point. The project still needs to demonstrate useful instruction-following answers from both domain checkpoints.

## 3. Start with one question going through the whole system

System design starts by defining what happens to one request, then measuring what happens when the same flow runs on a phone or under concurrent load.

```text
Question + jurisdiction
        |
        v
Validate input and check token limits
        |
        v
Laya selects Family, Criminal, Both, or None
        |
        +-- Family / Criminal --> run the selected specialist
        +-- Both -------------> run both; assemble two labeled sections
        +-- None -------------> return an out-of-scope response
        |
        v
Return answer or clarification with model and source versions
```

Choose four sample questions, one for each route. Use those examples to agree on what a correct response looks like, then build the flow in Python using the existing router and generation modules. Add a separate case for an ambiguous question. Use a clarification response when jurisdiction is missing or a validated routing policy treats the decision as uncertain. Laya confidence describes the route only. It does not measure whether the answer is correct.

A minimal request carries the question and optional jurisdiction. A response carries the route, outcome, answer sections where applicable, verified source references where available, and artifact versions. Use explicit outcomes for clarification, out of scope, and failure. For a Both request, return a clearly labeled partial result if only one specialist succeeds. Keep the two sections separate for the first version so a third generation step is unnecessary.

## 4. Design the two deployment paths

### Mobile

The app invokes local inference behind the same behavior contract as the server. The phone may use a different runtime and model format. Test whether the selected specialist's tokenizer, attention, positional encoding, and token-by-token generation with a KV cache can be exported and run correctly. The KV cache holds intermediate attention data so the model can reuse it as it generates each token. Run the same compatibility test for Laya and preserve its label order and calibration behavior.

Start with one physical phone and one specialist. Export a baseline, check it against the Python reference, then try quantization. Quantization stores weights with fewer bits and can reduce memory use, but the converted model may change answers. Two 200M-parameter specialists at four bits would have roughly 200 MB of raw weights combined. That estimate excludes Laya, quantization metadata, tokenizer files, runtime, cache, and activations. Measure installation size and peak memory separately.

For Both requests, start with sequential specialist execution on mobile and profile whether to keep models loaded or release them between calls. Start with a smaller measured context budget if needed. Define the behavior for oversized questions explicitly and surface it to users. Bundle all assets locally, check their versions at load time, and test a cold restart in airplane mode. Track first-token time, full response time, memory, package size, and heat or slowdown across repeated requests.

### Server

Start with one HTTP API and one long-lived inference worker on a measured host. The worker loads models once and keeps each request's tokens, decoding state, and cache separate. Use a bounded queue, deadlines, input and output limits, and cancellation. For public hosting, use HTTPS, access controls, and per-client rate limits. Keep raw prompts and answers out of routine logs.

Concurrent users can submit work in parallel even if a first worker generates some answers sequentially. Benchmark queue wait and generation time separately. If the first worker misses the latency target, use measurements to decide whether to batch compatible jobs or replicate workers. Each replica requires capacity for its model weights and active request caches. Exercise Both requests under load because they can consume roughly two specialist calls per user question. Return an explicit overload response when capacity is exhausted.

Track request count, queue depth, p95 latency, error rate, and model memory. p95 latency is the time within which 95% of measured requests finish. Record model versions so a changed result can be traced back to the release that produced it.

## 5. Acceptance criteria

- **Routing:** Exercise all four routes, ambiguous prompts, oversized input, and specialist failures. Agree on per-class recall requirements after measuring the baseline, including Both and None. Compare mobile and server routing against the same held-out examples.
- **Legal content:** Use a held-out review set covering both domains, jurisdiction ambiguity, out-of-scope prompts, and questions whose answers depend on the source date. A reviewer with relevant legal expertise checks correctness, coverage, and that cited authorities exist and support the claim. Unsupported requests or citations should trigger clarification, abstention, or an explicit lack of verified sources. Approve release thresholds before evaluating the final model. If grounding in reference materials is required, ship a versioned local reference collection for mobile and use the corresponding snapshot on the server.
- **Offline:** On a named physical phone, install the full package and cold-start with networking disabled. Pass the end-to-end cases for both specialist routes, Both, and None. Capture package size, peak memory, and latency across repeated runs. Set release budgets after the first device measurements, then rerun against those budgets.
- **Concurrent serving:** As an initial engineering benchmark, run 10 simultaneous clients for 10 minutes with a recorded mix of routes and prompt/output lengths. Report throughput, p95 latency, errors, and overload behavior on documented hardware. Verify zero cross-request data leakage with distinct test inputs. Agree on final concurrency, p95 latency, and acceptable error rate after measuring the first baseline.
- **Reproducibility:** Record model checkpoints, tokenizer/config versions, routing calibration, prompt template, runtime, and checksums. Verify that a release can load entirely from declared assets and can be rolled back as a unit.

## 6. Implementation plan after approval

1. **Inventory and reference path.** Identify loadable checkpoints for Laya and both specialists. Write a shared request/response contract and a Python orchestration entry point around the existing inference modules. If a specialist checkpoint is unavailable, use a labeled test stub to verify wiring while marking end-to-end model quality as pending.
2. **Mobile feasibility spike.** Export one real specialist and Laya, compare their predictions with the Python baseline, and run one local question on a physical phone. Resolve export and memory constraints before choosing the full mobile runtime or building the app UI. If conversion cannot preserve required behavior, evaluate a different runtime or a deployment-compatible model architecture and bring that tradeoff back for review.
3. **Concurrent server baseline.** Wrap the reference pipeline with the API and queue. Exercise simultaneous clients, timeouts, isolation, and overload on one host. Use the results to decide how to scale.
4. **Complete the mobile release.** Package both specialists and the router, add the question-and-answer UI, enforce token budgets, and verify cold-start offline operation on the chosen device.
5. **Release evaluation.** Run the same representative questions through both paths. Review legal correctness and measure deployment-specific acceptance criteria. Record limits and artifact versions before packaging mobile and deploying the hosted service.

For the first implementation pass, approve the four route examples and choose one target phone. Also identify the supported jurisdiction and the available checkpoints. Those choices let us define the first end-to-end demo and reveal the highest-risk dependencies before we commit to a mobile runtime or hosting plan.
