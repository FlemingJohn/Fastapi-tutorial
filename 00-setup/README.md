# 00 — Setup

> Official docs: https://fastapi.tiangolo.com/virtual-environments/

## What you'll learn

Set up a clean, isolated Python environment and install FastAPI so the rest of
the chapters work. You only do this once.

---

## What is this — and why does it matter?

### The concept
A **virtual environment** is a private, self-contained copy of Python that lives
inside one project folder. Packages you install while it's active go *only*
there, not into your system-wide Python.

### The problem it solves
Without it, every project on your computer shares one global pile of packages.
Project A needs FastAPI 0.100, project B needs 0.138 — they conflict and one
breaks. Uninstalling a package for one project breaks another. A venv walls each
project off so they never collide.

### When you'd use it in a real app
- **Every** Python project, no exceptions — it's the first thing you do.
- When a teammate clones your project: they make their own venv and install from
  your `requirements.txt`, getting the exact same versions.

### Real-world example
You finish this tutorial (FastAPI 0.138). Next month you start a Django project
that pins an older `pydantic`. Without venvs, installing Django's pydantic
breaks this tutorial's code. With venvs, each project keeps its own pydantic and
both run fine.

---

## Step 1 — Read this first

Read the official **Virtual Environments** page (link above). It explains why we
keep each project's packages in its own folder instead of installing everything
globally.

Plain summary: a **virtual environment** is a private copy of Python for this
project only. It keeps FastAPI (and its packages) from messing up other projects
on your computer.

---

## Step 2 — Type this

### 2.1 Create a project folder

In your terminal, make a folder for your code and go into it:

```bash
mkdir my-api        # 👈 create a folder called my-api
cd my-api           # 👈 move into it
```

> You already have the `fastapi-tutorial` folder. You can put `my-api` inside it
> or anywhere you like. Pick one place and stay there for every chapter.

### 2.2 Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
py -3 -m venv .venv          # 👈 create a virtual env named .venv
.\.venv\Scripts\Activate.ps1 # 👈 turn it on (your prompt shows (.venv))
```

**Windows (cmd):**
```cmd
py -3 -m venv .venv
.\.venv\Scripts\activate.bat
```

**Windows (Git Bash):**
```bash
py -3 -m venv .venv              # 👈 create the virtual env
source .venv/Scripts/activate    # 👈 activate it (forward slashes, no .bat)
```

> In Git Bash you use `source` with **forward slashes** and the `activate`
> script (no `.bat` / `.ps1`). This is the same `source` command as macOS/Linux,
> just pointing at the Windows `Scripts/` folder instead of `bin/`.

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

If activation worked, your terminal prompt now starts with `(.venv)`.

> **Troubleshooting Git Bash:** if you see `bash: py: command not found`, use
> `python -m venv .venv` instead (Git Bash may not find the `py` launcher).
> To deactivate and exit the venv, run `deactivate` (no `source` needed).

### 2.3 Install FastAPI

```bash
pip install "fastapi[standard]"   # 👈 the quotes matter on Windows
```

What the `[standard]` part does: it also installs the dev server (`fastapi dev`),
`uvicorn` (the real server), `httpx` (for testing), and other handy tools.
Without it, you only get the bare framework.

### 2.4 Verify the install

```bash
fastapi --version   # 👈 should print a version number, no error
```

---

## Step 3 — Run it

There is nothing to run yet — this chapter is just setup. But confirm the
tools respond:

```bash
fastapi --version
```

Expected: a version number prints (something like `FastAPI CLI version 0.0.x`).
No red error text.

---

## Step 4 — Check it

Run this one-liner to prove FastAPI is installed and importable:

```bash
python -c "import fastapi; print('FastAPI', fastapi.__version__)"
```

Expected output (your number may differ):

```
FastAPI 0.138.0
```

If you see a version number, setup is complete.

---

## Step 5 — Tiny challenge

Find where the virtual environment put FastAPI. Run:

```bash
pip show fastapi
```

Look at the `Location:` line. That path is inside your `.venv` folder — proof
that FastAPI is installed only for this project, not globally.

---

## Recap

- A **virtual environment** isolates this project's packages.
- `pip install "fastapi[standard]"` installs FastAPI plus the dev server and
  testing tools.
- `fastapi --version` confirms the CLI is available.
- Every chapter from now on assumes this setup is done and the venv is active.

Next: `../01-first-steps/README.md`
