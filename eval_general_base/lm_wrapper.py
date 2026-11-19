"""Model-agnostic lm-evaluation-harness wrapper (loglikelihood + rolling).

fmt="doc_start": every context is [EOS] + encode(context) (Step 0 format).
fmt="hf_default": what the harness's hf backend does for SmolLM2: no prefix,
except an empty context becomes [EOS] (the prefix/eot token).
Tokenisation of (context, continuation) copies the harness's _encode_pair:
trailing context spaces move to the continuation; the continuation tokens are
encode(context + continuation)[len(encode(context)):].
"""
from __future__ import annotations

import torch
import torch.nn.functional as F
from lm_eval.api.model import LM
from lm_eval import utils as lm_utils

from evalcore import EOS_ID, forward_logits


class WrappedLM(LM):
    def __init__(self, lm, tokenizer, fmt: str = "doc_start", batch_tokens: int = 32768,
                 autocast: bool = True):
        super().__init__()
        assert fmt in {"doc_start", "hf_default"}
        self.lm, self.tok, self.fmt = lm, tokenizer, fmt
        self.batch_tokens, self.autocast = batch_tokens, autocast
        self.max_length = min(lm.max_len, 8192)

    def tok_encode(self, s: str) -> list[int]:
        return self.tok.encode(s, add_special_tokens=False)

    def _encode_pair(self, context: str, continuation: str):
        n_spaces = len(context) - len(context.rstrip())
        if n_spaces > 0:
            continuation = context[-n_spaces:] + continuation
            context = context[:-n_spaces]
        whole = self.tok_encode(context + continuation)
        ctx = self.tok_encode(context)
        return ctx, whole[len(ctx):]

    def _pairs(self, requests):
        out = []
        for req in requests:
            context, continuation = req.args
            if context == "":
                ctx, cont = [EOS_ID], self.tok_encode(continuation)
            else:
                ctx, cont = self._encode_pair(context, continuation)
                if self.fmt == "doc_start":
                    ctx = [EOS_ID] + ctx
            out.append((ctx, cont))
        return out

    @torch.no_grad()
    def _score(self, pairs):
        """pairs of (context_ids, continuation_ids) -> [(logprob, is_greedy)]."""
        results = [None] * len(pairs)
        seqs = []
        for ctx, cont in pairs:
            full = (ctx + cont)[-(self.max_length + 1):]
            seqs.append((full[:-1], len(cont)))
        order = sorted(range(len(seqs)), key=lambda i: -len(seqs[i][0]))
        i = 0
        while i < len(order):
            longest = len(seqs[order[i]][0])
            bsz = max(1, self.batch_tokens // longest)
            idx = order[i: i + bsz]
            ids = torch.zeros((len(idx), longest), dtype=torch.long)
            attn = torch.zeros((len(idx), longest), dtype=torch.long)
            for r, j in enumerate(idx):
                inp = seqs[j][0]
                ids[r, : len(inp)] = torch.tensor(inp)
                attn[r, : len(inp)] = 1
            logits = forward_logits(self.lm, ids.to(self.lm.device), attn.to(self.lm.device),
                                    autocast=self.autocast).float()
            logp = F.log_softmax(logits, dim=-1)
            for r, j in enumerate(idx):
                inp, n_cont = seqs[j]
                ctx, cont = pairs[j]
                cont_t = torch.tensor(cont[-n_cont:], device=logp.device)
                rows = logp[r, len(inp) - n_cont: len(inp)]
                ll = rows.gather(1, cont_t[:, None]).sum().item()
                greedy = bool((rows.argmax(-1) == cont_t).all().item())
                results[j] = (ll, greedy)
            i += len(idx)
        return results

    def loglikelihood(self, requests):
        return self._score(self._pairs(requests))

    def loglikelihood_rolling(self, requests):
        out = []
        for req in requests:
            (string,) = req.args
            windows = list(map(lm_utils.make_disjoint_window, lm_utils.get_rolling_token_windows(
                token_list=self.tok_encode(string), prefix_token=EOS_ID,
                max_seq_len=self.max_length, context_len=1)))
            out.append(sum(ll for ll, _ in self._score([(list(c), list(t)) for c, t in windows])))
        return out

    def generate_until(self, requests):
        raise NotImplementedError("generation is not needed for these tasks")
