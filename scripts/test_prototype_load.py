"""Run a small burst against a local Law-based-SLM prototype."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from threading import Barrier
from time import perf_counter
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--clients", type=int, choices=range(1, 101), default=5, metavar="CLIENTS")
    parser.add_argument("--stream", action="store_true", help="Measure streamed replies.")
    args = parser.parse_args()
    start_together = Barrier(args.clients)

    def ask(index):
        path = "/v1/ask/stream" if args.stream else "/v1/ask"
        request = Request(
            f"http://127.0.0.1:{args.port}{path}",
            data=json.dumps({"question": f"Hello! Say hello in one short sentence. Test {index}."}).encode(),
            headers={"Content-Type": "application/json"},
        )
        start_together.wait()
        started = perf_counter()
        first_chunk = None
        try:
            with urlopen(request, timeout=90) as response:
                if args.stream:
                    status = "incomplete stream"
                    event = None
                    for raw in response:
                        line = raw.decode("utf-8").rstrip("\r\n")
                        if line.startswith("event: "):
                            event = line[7:]
                        elif line.startswith("data: "):
                            data = json.loads(line[6:])
                            if event == "chunk" and data.get("text") and first_chunk is None:
                                first_chunk = perf_counter() - started
                            elif event == "done":
                                status = response.status if first_chunk is not None else "empty stream"
                                break
                            elif event == "error":
                                status = "stream error"
                                break
                else:
                    result = json.load(response)
                    status = response.status if result.get("reply") else "empty reply"
        except HTTPError as error:
            status = error.code
            error.close()
        except (OSError, URLError) as error:
            status = type(error).__name__
        return status, perf_counter() - started, first_chunk

    with ThreadPoolExecutor(max_workers=args.clients) as pool:
        results = list(pool.map(ask, range(1, args.clients + 1)))
    for index, (status, elapsed, first_chunk) in enumerate(results, 1):
        first_text = f" | first text {first_chunk * 1000:.0f} ms" if first_chunk is not None else ""
        print(f"Client {index}: {status} in {elapsed:.2f}s{first_text}")
    print("Totals:", dict(Counter(status for status, _, _ in results)))
    if args.stream:
        met_target = sum(
            status == 200 and first_chunk is not None and first_chunk <= 0.5
            for status, _, first_chunk in results
        )
        print(f"Completed with first text within 500 ms: {met_target}/{args.clients}")


if __name__ == "__main__":
    main()
