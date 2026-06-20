# 14 — Request Files

> Official docs: https://fastapi.tiangolo.com/tutorial/request-files/

## What you'll learn

Receive uploaded **files** — one or many — using `UploadFile` (preferred) or
`bytes`. Read the file's name, type, and contents.

---

## What is this — and why does it matter?

### The concept
**Request files** are uploaded files received via `UploadFile` (or raw `bytes`).
They arrive as `multipart/form-data`, the HTTP way to send binary data. You get
the filename, content type, and the bytes themselves.

### The problem it solves
You can't put a file in a URL or JSON cleanly — they're text formats with length
limits. Multipart form-data is how the web sends binaries. Without `UploadFile`,
you'd hand-parse multipart boundaries (nightmare). With it, one argument gives
you a streamed file with metadata, ready to save.

### When you'd use it in a real app
- Profile photo / avatar uploads.
- Document uploads (PDFs, contracts).
- CSV imports, image galleries, any "attach a file" feature.

### Real-world example
A user uploads a profile photo. `UploadFile` gives you `.filename`
(`"me.png"`), `.content_type` (`"image/png"`), and `await file.read()` (the
bytes). You save them to disk or S3 and store the path in the DB — all in a few
lines, no multipart parsing written by hand.

---

## Step 1 — Read this first

Open the official **Request Files** page (link above).

Plain summary: file uploads come in as `multipart/form-data`. FastAPI gives you
two ways to receive them:
- `bytes = File()` — the whole file loaded into memory as raw bytes (simple,
  fine for small files).
- `UploadFile` — a smarter object with `.filename`, `.content_type`, and async
  methods (`.read()`, `.write()`). Preferred for most cases.

---

## Step 2 — Type this

Replace `main.py`.

### 2.1 The simple `bytes` version

```python
from fastapi import FastAPI, File   # 👈 import File

app = FastAPI()


@app.post("/files/")
async def create_file(file: bytes = File()):
    # 👈 the whole file is loaded into memory as bytes
    return {"file_size": len(file)}    # 👈 len() = number of bytes
```

### 2.2 The preferred `UploadFile` version

```python
from fastapi import FastAPI, File, UploadFile   # 👈 import UploadFile too


@app.post("/uploadfile/")
async def create_upload_file(file: UploadFile):
    # 👈 UploadFile gives you metadata + async read/write
    contents = await file.read()              # 👈 read all bytes (await it)
    return {
        "filename": file.filename,           # 👈 original name from the client
        "size": len(contents),
        "type": file.content_type,           # 👈 MIME type, e.g. "image/png"
    }
```

`UploadFile` is better for real apps because:
- It streams large files to a temp file on disk instead of holding everything in
  RAM.
- It gives you `.filename` and `.content_type` for free.
- Use `await file.read()` to get the bytes (it's async).

### 2.3 Multiple files at once

```python
@app.post("/uploads/")
async def create_upload_files(files: list[UploadFile]):
    # 👈 list[UploadFile] → accept many files in one request
    return {"filenames": [f.filename for f in files]}
```

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

> File uploads also need `python-multipart`, included in `fastapi[standard]`.

---

## Step 4 — Check it

**Easiest: use `/docs`.** Open http://127.0.0.1:8000/docs → `POST /uploadfile/`
→ **Try it out** → click the file box → pick any file on your computer →
**Execute**. You'll get back its filename, size, and type.

**With curl** (create a tiny file first):

Create a file `note.txt` with the text `hello world`, then:
```bash
curl -X POST "http://127.0.0.1:8000/uploadfile/" -F "file=@note.txt"
```
Expected: `{"filename":"note.txt","size":11,"type":"text/plain"}`

**Multiple files:**
```bash
curl -X POST "http://127.0.0.1:8000/uploads/" -F "files=@note.txt" -F "files=@note.txt"
```
Expected: `{"filenames":["note.txt","note.txt"]}`

**The bytes version:**
```bash
curl -X POST "http://127.0.0.1:8000/files/" -F "file=@note.txt"
```
Expected: `{"file_size":11}`

In `/docs`, the upload routes show a file-picker input instead of a text box.

---

## Step 5 — Tiny challenge

Save the uploaded file to disk. In `create_upload_file`, after reading the
contents, write them out:

```python
async def create_upload_file(file: UploadFile):
    contents = await file.read()
    with open(file.filename, "wb") as f:     # 👈 "wb" = write bytes
        f.write(contents)
    return {"filename": file.filename, "saved": True}
```

Upload a file and confirm a copy of it appears in your project folder.

---

## Recap

- `bytes = File()` reads the whole file into memory (simple, small files).
- `UploadFile` is preferred: gives `.filename`, `.content_type`, and streams
  large files to disk.
- `await file.read()` returns the bytes (it's async).
- `list[UploadFile]` accepts multiple files in one request.
- Test via `/docs` (file picker) or `curl -F "file=@path"`.

Next: `../15-dependencies/README.md`
