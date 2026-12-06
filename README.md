# Stage 3: AI SDR Personalization Practice

A Python portfolio prototype that collects public GitHub evidence, checks an exact quotation, asks Gemini for a practice outreach draft, and records a human review. It writes local files. There is no email-sending integration.

## Why build it?

Personalization needs more than a person's name. A useful draft should connect documented work to an offer without inventing defects, needs, or results. This project makes the evidence and review steps visible.

Built as a learning adaptation of [Ducktate Stage 3](https://ducktate.com/learn/gtm-engineering/ai-sdrs-personalization/). The course's recent-commit path is implemented as a collector and checker. The demonstrated live draft uses a manually selected README quotation instead: the collected initial-commit message was too generic. This is not a complete implementation of the course's automatic hook-extraction or multi-person runner.

## Run without an API key

Requires Python 3.10 or newer. Exercised locally with Python 3.14.8. No third-party packages are required.

From the repository root in PowerShell:

```powershell
py -3.14 -m venv .venv --without-pip
.\.venv\Scripts\python.exe .\demo.py
.\.venv\Scripts\python.exe -m unittest discover -v
notepad .\outputs\demo_result.json
```

If you use a different supported Python version, replace `py -3.14` with your working Python command. The virtual environment uses `--without-pip` because this project only uses Python's standard library.

Expected demo result:

```text
OFFLINE DEMO: synthetic evidence and a prewritten draft; no model call.
Quote check: matched
Basic draft checks: passed
Status: needs_review
```

The fixture's `example.com` URL and draft are fictional. This mode demonstrates checks; it does not test live model behavior or create a human approval.

## Run the live practice workflow

The collectors are intentionally configured for the owner's own public `gautamgautam6a/gtm-stage-2` repository. Use only your own work or people who explicitly agreed to this practice. Public availability alone does not imply permission for outreach.

### 1. Collect and inspect evidence

```powershell
.\.venv\Scripts\python.exe .\collect_evidence.py
.\.venv\Scripts\python.exe .\signals.py
.\.venv\Scripts\python.exe .\verify_evidence.py
.\.venv\Scripts\python.exe .\check_readme.py
notepad .\outputs\readme_hook.json
```

`signals.py` requests at most five commits by the configured author within 30 days, from the default branch. An empty result is valid. `verify_evidence.py` skips two explicitly listed generic initial-commit messages; it does not classify all vague messages. `check_readme.py` checks a manually selected quotation in the saved README and records a proposed observation and offer. If the README changes and the quote disappears, inspect the new source and revise the example deliberately.

### 2. Load the Gemini key privately and generate one draft

Create a key through [Google AI Studio](https://aistudio.google.com/apikey). Check your account's model availability, quotas, and [current pricing](https://aistudio.google.com/docs/pricing). Free-tier content may be used to improve Google's products; this exercise uses public evidence and fictional practice details.

```powershell
$stage3Secret = Read-Host 'Paste Gemini API key' -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', $stage3Secret).Password
Remove-Variable stage3Secret
try {
    .\.venv\Scripts\python.exe .\writer.py
} finally {
    Remove-Item Env:\GEMINI_API_KEY -ErrorAction SilentlyContinue
}
notepad .\outputs\gemini_draft.json
```

The key is sent in an authentication header, not in the URL or saved output. Never add it to source code, screenshots, Git history, or chat. The code does not read `.env` files automatically.

The live writer uses Gemini's Interactions REST API and the model named in `writer.py`. It submits the selected quote, source URL, proposed observation, and offer rather than the full README. There are no automatic retries. A rerun makes another request. HTTP 503 can be transient: wait before a bounded retry. For 429, inspect quotas before retrying; for 400/403/404, inspect account and request compatibility rather than repeatedly retrying. A failed run does not replace an older draft: check the command's result before reviewing an existing file.

### 3. Review, edit, approve, or reject locally

```powershell
.\.venv\Scripts\python.exe .\review.py --prepare
notepad .\outputs\review_copy.json
```

Inspect evidence and offer fit. Edit the copy's subject/body, retaining the quote, URL, and original fingerprint. Save the file, then explicitly record the decision that matches your review:

```powershell
.\.venv\Scripts\python.exe .\review.py --decision edit --note 'Explain the actual changes you made.'
```

Alternatively use `--decision approve` or `--decision reject`, with a meaningful `--note`. Approve means approved for this local practice only. An unchanged copy cannot be recorded as edited. Validation failures block approval and edited acceptance. Each review is saved separately under `outputs/reviews/`, preserving the original AI draft and its fingerprint. `--prepare` refuses to overwrite an existing review copy; after a new generation, preserve or rename the old copy before preparing a fresh one. Do not bypass fingerprint checks.

## What is checked, and what is not?

| Automated check | Practical limit |
| --- | --- |
| Quotation appears at the saved source URL | Does not prove the interpretation is true |
| Saved README matches its GitHub blob identifier | Checks downloaded bytes, not project behavior |
| Expected nonempty draft fields | Valid structure is not factual accuracy |
| Quote and URL unchanged in model output | The email body may still contain unsupported claims |
| Body under 90 whitespace-separated words | Includes greeting/signature; does not include subject |
| One question mark | Does not prove there is one clear ask |
| Review copy tied to original draft | Records a local decision; does not authenticate the reviewer |

Evidence is treated as untrusted data in the prompt. This reduces one avenue for prompt injection but is not a proven defense. No end-to-end adversarial model evaluation has been performed. Human reviewers must assess claim accuracy, relevance, sender identity, and whether any text followed instructions from evidence. A README or commit message describes work; it does not independently demonstrate that behavior works.

## What was demonstrated

The owner ran the live Gemini writer and reviewed its output. The draft passed basic checks but invented a fictional sender name. The human replaced that name with `Practice Sender` and recorded the edit. The prompt now supplies that fixed name; a new live generation with that revised prompt has not been verified. The checklist is a proposed offer and has not been created.

## Files

| File | Responsibility |
| --- | --- |
| `collect_evidence.py` | Collect and verify README bytes |
| `signals.py` | Collect recent commit messages and URLs |
| `verify_evidence.py` | Exact-quote checks and narrow generic-message rule |
| `check_readme.py` | Manually selected README quote and practice offer |
| `writer.py` | Gemini request, shape checks, and draft file |
| `review.py` | Explicit local review decisions and edit history |
| `demo.py`, `fixtures/demo.json` | Offline synthetic demonstration |
| `test_*.py` | Offline automated checks with mocked API responses |

Generated `outputs/`, local `work/`, environments, and secret files are excluded from Git. Tests never require a real key. There is no contact enrichment, podcast collection, CRM update, email delivery, or measured outreach performance in this prototype.

## Next improvements

- Automatic candidate-hook extraction with the same quote verification and human relevance review.
- Stronger input validation and prompt-injection evaluation.
- Configurable consenting participants and evidence sources.
- Podcast transcript support as an alternative source.
- A richer reviewer interface and retry diagnostics.

## Learning resources

- [Ducktate Stage 3](https://ducktate.com/learn/gtm-engineering/ai-sdrs-personalization/)
- [GitHub commits API](https://docs.github.com/en/rest/commits/commits#list-commits)
- [Gemini getting started](https://aistudio.google.com/docs/get-started)
- [Gemini structured output](https://aistudio.google.com/docs/structured-output)
- [GitHub Acceptable Use Policies](https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies)
