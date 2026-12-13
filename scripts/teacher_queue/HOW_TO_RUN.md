# How to run the teacher-distillation helper

The repo is private and for the team only. Don't share the queue texts or your outputs outside
the `Law-based-slms` organisation.

| You | `--me` | Your queue |
|---|---|---|
| Uzair | `uzair` | `queues/family.jsonl` |
| Ibrahim | `ibrahim` | `queues/criminal_A_part1.jsonl` (then part2, …) |
| Abdur Rehman | `abdur_rehman` | `queues/criminal_B_part1.jsonl` (then part2, …) |

Ibrahim and Abdur Rehman also have a block of family cases (section 9).

## 1. Install

You need Python 3.10 or newer.

```
pip install -U huggingface_hub pyperclip
```

On Linux, pyperclip also needs `xclip` or `xsel` (`sudo apt install xclip`). Windows and macOS
need nothing extra.

## 2. Access

- You have the write role in the `Law-based-slms` organisation.
- Create a **fine-grained** token at https://huggingface.co/settings/tokens:
  - repository permissions: **write** access to `Law-based-slms/teacher-distillation` only;
  - nothing else.
- Run `hf auth login` and paste the token.
- Check it works: `hf auth whoami`.

## 3. Download your queue and the tools

Pick one folder, for example `teacher-distillation`. Always run the helper from inside it.

Ibrahim:

```
hf download Law-based-slms/teacher-distillation tools/teacher_helper.py tools/team.json tools/prompt.txt tools/merge_outputs.py tools/HOW_TO_RUN.md queues/criminal_A_part1.jsonl --repo-type dataset --local-dir teacher-distillation
```

Abdur Rehman:

```
hf download Law-based-slms/teacher-distillation tools/teacher_helper.py tools/team.json tools/prompt.txt tools/merge_outputs.py tools/HOW_TO_RUN.md queues/criminal_B_part1.jsonl --repo-type dataset --local-dir teacher-distillation
```

Uzair:

```
hf download Law-based-slms/teacher-distillation tools/teacher_helper.py tools/team.json tools/prompt.txt tools/merge_outputs.py tools/HOW_TO_RUN.md queues/family.jsonl --repo-type dataset --local-dir teacher-distillation
```

When you are told a next part is available, download it the same way (for example
`queues/criminal_A_part2.jsonl`). The helper continues into it automatically.

Your work is saved in `teacher-distillation/outputs_<you>.jsonl`, with daily copies in
`teacher-distillation/backups/`. **Never delete or edit these files.**

## 4. ChatGPT settings (check once, and again if anything looks different)

- [ ] Memory **off**: Settings → Personalization → Memory, and also any "Reference chat history"
      option.
- [ ] **No custom instructions** (Settings → Personalization → Custom instructions are empty or off).
- [ ] Model **GPT-6.2 Astra** selected in every new chat.
- [ ] No GPTs, projects or tools. Use a plain new chat.

## 5. The daily routine

```
cd teacher-distillation
python tools/teacher_helper.py --me ibrahim
```

Use your own name after `--me`.

1. **Start the helper.** It shows how many cases are done, remaining and done today. Answer `y`
   if you are using GPT-6.2 Astra.
2. **Open the chat.** Start a **new chat** in ChatGPT and press `p` in the helper (this copies the
   prompt). Paste the prompt into ChatGPT and wait until it replies `READY`. Then press `n` in the
   helper.
3. **Do each case:**
   - press **Enter**: the case is copied;
   - paste it into ChatGPT and wait for the full reply;
   - click ChatGPT's **copy** button under the reply;
   - press **Enter** in the helper: the reply is checked and saved.
4. **Start a new chat every 20 cases.** The helper tells you when (repeat step 2). It also tells
   you to start a new chat early if 3 replies in a row have format problems (that means the chat is
   drifting).
5. **When ChatGPT's usage limit hits,** press `q`. That uploads your work and quits. Resume
   tomorrow with the same command, and it continues where you stopped.

Commands at the `>` prompt:

| Key | What it does |
|---|---|
| Enter | next step (copy the next case / save the reply you copied) |
| `p` | copy the extraction prompt |
| `n` | "I started a new chat and got READY" |
| `s` | skip the current case (you'll be asked why) |
| `b` | mark the last saved reply as bad. That case is redone in your next session |
| `r` | copy the current case again |
| `u` | upload now |
| `q` | upload and quit |

If the helper says **Not saved**, you probably copied the wrong thing. Copy ChatGPT's reply and
press Enter again. If it shows **format warnings** (headings, lists, "Here is…", too short or too
long), you have two choices:
- answer `n`, regenerate the reply in ChatGPT, copy it and press Enter;
- or answer `y` if the reply is fine apart from that.

If ChatGPT replies `NO_REASONING_EXTRACTABLE`, just copy and save it like any other reply.

## 6. The rule

**Upload at least at the end of every working day.** The helper uploads automatically every 25
cases and when you press `q`. If you close the window some other way, start the helper and press
`u`, then `q`. "uploaded N records, verified" means it worked. A warning that the Hub could not be
reached is fine for now: keep working, and it retries at the next checkpoint.

## 7. If an upload is refused

"UPLOAD REFUSED" means the copy on the Hub has records your local file doesn't, for example
because you also worked on another computer. Nothing was overwritten, and the Hub copy has been
saved in `backups/`.
- The helper prints a `--merge-from` command. Run it and then start the helper again; it combines
  both files without losing anything.
- If you are unsure, **don't delete anything**. Send Uzair your `outputs_<you>.jsonl` and the file
  in `backups/`, and wait.

## 8. When the prompt version changes

The helper warns at start-up if `tools/prompt.txt` on the Hub differs from yours. When that
happens:

1. Press `q`.
2. Re-download the tools with the same `hf download` command as in step 3. Your outputs and queue
   progress are kept; only the files you name are replaced.
3. Start the helper again.
4. Start a new chat and paste the new prompt (`p`).

New replies record the new `prompt_version`.

## 9. Family blocks (Ibrahim and Abdur Rehman)

Family ranks are assigned in `tools/assignments.json`:

| Person | Family ranks | Queue file |
|---|---|---|
| Uzair | 1–2000 | `queues/family.jsonl` |
| Ibrahim | 2001–3000 | `queues/family_ibrahim.jsonl` |
| Abdur Rehman | 3001–4000 | `queues/family_abdur_rehman.jsonl` |

Download it into the same folder as before:

```
hf download Law-based-slms/teacher-distillation tools/teacher_helper.py tools/team.json tools/prompt.txt tools/merge_outputs.py tools/HOW_TO_RUN.md tools/assignments.json queues/family_ibrahim.jsonl --repo-type dataset --local-dir teacher-distillation
```

(Abdur Rehman: `queues/family_abdur_rehman.jsonl` instead.) Then run the helper with `--task family`:

```
python tools/teacher_helper.py --me ibrahim --task family
```

- Without `--task family`, the helper does your criminal queue as before.
- Family work is saved separately: `outputs_<you>_family.jsonl` locally and `outputs/<you>_family.jsonl` on the
  Hub. Your criminal file is never touched.
- The helper only gives you the ranks assigned to you. At start it also downloads the others' family outputs
  and skips any case someone else has already done.
- When your block is done, it says **"family block finished, ask Uzair for more"**, uploads and quits.
- Use the same ChatGPT routine as for criminal (new chat, prompt, READY, then the cases). Don't mix family and
  criminal cases in one chat.
- After a refused upload, add `--task family` to the `--merge-from` command; the helper prints it that way.
