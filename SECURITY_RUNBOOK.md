# Security Runbook — Phase 0 Triage

The project as uploaded had two secrets checked into git history. This runbook
walks through rotating them and wiping the history before you publish the
project anywhere.

## What was leaked

| File | What it contained | Risk |
| --- | --- | --- |
| `project/app/.env` | `GEMINI_API_KEY` (and possibly other keys) | Anyone with the repo can call Google AI Studio on your billing account. |
| `project/app/credentials.json` | Google Cloud **service-account private key** with `calendar` scope | Anyone with the repo can read/write to your Google Calendar. |

Both files have been deleted from the working tree. They still exist in **git
history** until you run `scripts/scrub_history.sh`.

## Step-by-step

### 1. Rotate the Gemini API key

We're moving off Gemini anyway, but the leaked key is still live. Revoke it:

1. Go to https://aistudio.google.com/apikey.
2. Find the key that starts with the same prefix as the one in your local
   `.env` (you saw it earlier; we deleted the file).
3. Click the trash icon next to it. **Do not** generate a replacement — we're
   switching to Anthropic.

### 2. Rotate the Google service-account key

The calendar integration uses a Google Cloud service account. The downloaded
JSON contains a private RSA key that anyone can use to impersonate the
service account.

1. Go to https://console.cloud.google.com/iam-admin/serviceaccounts.
2. Find the service account that the old `credentials.json` belonged to.
   (The `client_email` field in the old file would tell you which one — it
   ends in `@<project>.iam.gserviceaccount.com`.)
3. Click into it → **Keys** tab.
4. Delete the existing key (the one whose ID matches `private_key_id` in the
   old JSON).
5. **Don't** create a replacement yet — we'll do that in Phase 1 when we set
   up env-based secret loading.

### 3. Get an Anthropic API key

1. https://console.anthropic.com/settings/keys → **Create Key**.
2. Name it `rady-property-platform-dev`.
3. Copy the `sk-ant-...` value.
4. Open `.env` (you'll create it from `.env.example`) and set
   `ANTHROPIC_API_KEY=sk-ant-...`.

### 4. Get a Voyage AI API key (embeddings)

1. https://dash.voyageai.com → sign up → **API Keys**.
2. Create a key, copy the `pa-...` value.
3. Set `VOYAGE_API_KEY=pa-...` in `.env`.

### 5. Scrub git history

Install `git-filter-repo`:

```bash
brew install git-filter-repo
```

Then from the repo root:

```bash
bash scripts/scrub_history.sh
```

It will prompt you to type `SCRUB` to confirm. After it finishes, follow the
next-steps it prints — primarily:

1. Create a **new** empty GitHub repo.
2. `git remote add origin git@github.com:<you>/<new-repo>.git`
3. `git push -u origin main --force`
4. **Delete or make private the OLD repo** on GitHub.

### 6. Verify

After pushing, click around the new repo on GitHub:

- The file tree should not contain `project/app/.env`, `project/app/credentials.json`, or anything under `project/app/database/`.
- The **commits** view should still show your history (just rewritten — different SHAs).
- Search the repo for `sk-` and for the PEM private-key header (`BEGIN` + space + `PRIVATE` + space + `KEY`) — should return zero matches.

## Why this matters

A common mistake is deleting a secret in a new commit and assuming it's gone.
It isn't — anyone can `git log -p -- path/to/secret` and recover it from any
prior commit. Until the history itself is rewritten and force-pushed, the
secret is still public to anyone with read access to the repo.

`git-filter-repo` rewrites every commit that touched those paths, producing a
fresh history with different commit SHAs. Combined with deleting (or
privatizing) the original GitHub repo, this fully closes the exposure.
