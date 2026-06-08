# Cold Outreach Pipeline

One domain in. Three stages. Emails out.

```
python main.py stripe.com
```

## Pipeline

```
seed domain
    │
    ▼
Stage 1 — Apollo.io     find lookalike company domains
    │
    ▼
Stage 2 — Prospeo      find C-suite/VP contacts + their emails
    │
    ▼
  [SAFETY CHECKPOINT]
    │
    ▼
Stage 3 — Brevo        send personalized outreach emails
```

## Setup

### Step 1 — Accounts to create
| Service  | URL                  | Sign up with                          |
|----------|----------------------|---------------------------------------|
| Apollo.io | Apollo.io             | 23bsit105ananyaap@skacas.ac.in        |
| Prospeo  | app.prospeo.io/api   | any email                             |
| Brevo    | app.brevo.com        | any email                             |

### Step 2 — Fill in .env
Open `.env` and paste your API keys after each `=`

### Step 3 — Install & run
```bash
pip install requests
python main.py stripe.com
```

## Files
```
main.py          — runs all 3 stages + safety checkpoint
config.py        — reads .env
stage1_ocean.py  — Ocean.io lookalike finder
stage2_prospeo.py— Prospeo contacts + email finder
stage3_brevo.py  — Brevo email sender
.env             — your API keys (never share/commit this)
```

## Customise email copy
Edit `_build_email()` in `stage3_brevo.py` — update your name, company, pitch.
