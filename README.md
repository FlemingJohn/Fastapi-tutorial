# FastAPI Tutorial — Step-by-Step

A hands-on, type-it-yourself FastAPI tutorial. Each chapter lives in its own
folder with a `README.md` file. Code is given as small snippets with
line-by-line notes — you assemble and type it yourself. Every chapter cites
the official FastAPI documentation page it maps to.

> Official site: https://fastapi.tiangolo.com/

---

## How to use this tutorial

1. Pick a chapter from the table below.
2. Open that chapter's folder → open its `README.md`.
3. Read **Step 1 — Read this first** and click the official docs link.
4. **Type** the code from the snippets yourself (don't copy-paste).
5. Run it (Step 3), check the output (Step 4), do the tiny challenge (Step 5).
6. Move to the next chapter.

> Each chapter's `.md` is verified by running the code with FastAPI's
> `TestClient` before it was written, so nothing is broken.

---

## Chapters

### Core — builds a complete items API (do these in order)

| #  | Chapter                  | Citation link                                                       | What it points to                                          |
|----|--------------------------|---------------------------------------------------------------------|------------------------------------------------------------|
| 00 | Setup                    | https://fastapi.tiangolo.com/virtual-environments/                  | Create a virtual env and install FastAPI                   |
| 01 | First Steps              | https://fastapi.tiangolo.com/tutorial/first-steps/                  | Your first route, return JSON, run the server              |
| 02 | Path Parameters          | https://fastapi.tiangolo.com/tutorial/path-params/                  | Read values from the URL path (`/items/{id}`)              |
| 03 | Query Parameters         | https://fastapi.tiangolo.com/tutorial/query-params/                 | Optional filters after `?` in the URL                      |
| 04 | Request Body             | https://fastapi.tiangolo.com/tutorial/body/                         | Receive JSON using Pydantic models                         |
| 05 | Response Model           | https://fastapi.tiangolo.com/tutorial/response-model/               | Control what fields go out in the JSON response            |
| 06 | Query String Validations | https://fastapi.tiangolo.com/tutorial/query-params-str-validations/ | `max_length`, `regex`, defaults on query params            |
| 07 | Path Numeric Validations | https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/ | `gt`, `ge`, `lt`, `le` constraints on numbers in the path |
| 08 | Body Fields              | https://fastapi.tiangolo.com/tutorial/body-fields/                  | Validation rules inside a Pydantic model                   |
| 09 | Body Nested Models       | https://fastapi.tiangolo.com/tutorial/body-nested-models/           | Models inside models (lists, dicts, deep JSON)             |
| 10 | Handling Errors          | https://fastapi.tiangolo.com/tutorial/handling-errors/              | `HTTPException` and custom error responses                 |
| 11 | Response Status Code     | https://fastapi.tiangolo.com/tutorial/response-status-code/         | Return `201`, `204`, etc. instead of the default `200`     |
| 12 | Bigger Applications      | https://fastapi.tiangolo.com/tutorial/bigger-applications/          | Split your app into multiple files with `APIRouter`        |

### Extras — independent add-ons (after the core)

| #    | Chapter                              | Citation link                                                                          | What it points to                                    |
|------|--------------------------------------|----------------------------------------------------------------------------------------|------------------------------------------------------|
| 13   | Form Data                            | https://fastapi.tiangolo.com/tutorial/request-forms/                                   | Receive form fields instead of JSON                  |
| 14   | Request Files                        | https://fastapi.tiangolo.com/tutorial/request-files/                                   | Upload files with `UploadFile`                       |
| 15   | Dependencies (overview)              | https://fastapi.tiangolo.com/tutorial/dependencies/                                    | Intro to `Depends()` — shared logic and setup        |
| 15.1 | Classes as Dependencies              | https://fastapi.tiangolo.com/tutorial/dependencies/classes-as-dependencies/            | Use a class as a dependency                          |
| 15.2 | Sub-dependencies                     | https://fastapi.tiangolo.com/tutorial/dependencies/sub-dependencies/                   | Dependencies that use other dependencies             |
| 15.3 | Deps in path operation decorators    | https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-in-path-operation-decorators/ | Apply dependencies without using their return value |
| 15.4 | Global Dependencies                  | https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/                | Apply a dependency to every route in the app         |
| 15.5 | Dependencies with yield              | https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/            | Run cleanup code after the request (`yield`)         |
| 16   | Security (overview)                  | https://fastapi.tiangolo.com/tutorial/security/                                        | Intro to security utilities in FastAPI               |
| 16.1 | Security First Steps                 | https://fastapi.tiangolo.com/tutorial/security/first-steps/                            | Basic auth setup with `OAuth2PasswordRequestForm`    |
| 16.2 | Get Current User                     | https://fastapi.tiangolo.com/tutorial/security/get-current-user/                       | Write a dependency that returns the current user     |
| 16.3 | Simple OAuth2 with Bearer            | https://fastapi.tiangolo.com/tutorial/security/simple-oauth2/                          | OAuth2 password flow + Bearer token (no hashing yet) |
| 16.4 | OAuth2 with JWT                      | https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/                             | Full OAuth2 + password hashing + JWT tokens          |
| 17   | Middleware                           | https://fastapi.tiangolo.com/tutorial/middleware/                                      | Run code on every request before/after your routes   |
| 18   | CORS                                 | https://fastapi.tiangolo.com/tutorial/cors/                                            | Allow browsers from other origins to call your API   |
| 19   | SQL (Relational) Databases           | https://fastapi.tiangolo.com/tutorial/sql-databases/                                   | SQLAlchemy + SQLite, CRUD with a real database       |
| 20   | Testing                              | https://fastapi.tiangolo.com/tutorial/testing/                                         | `TestClient` + `pytest` to test your API             |

---

## Folder structure

```
fastapi-tutorial/
├── README.md                      ← you are here (this index)
├── 00-setup/README.md
├── 01-first-steps/README.md
├── ...
├── 15-dependencies/
│   ├── README.md                  ← overview + links to subchapters
│   ├── 15.1-classes-as-dependencies/README.md
│   └── ...
├── 16-security/
│   ├── README.md                  ← overview + links to subchapters
│   └── ...
└── 20-testing/README.md
```

---

## Prerequisites

- **Python 3.11+** installed
- A code editor (VS Code is great with the official FastAPI extension)
- A terminal (PowerShell, cmd, or Git Bash)
- Basic Python: functions, classes, dicts, lists

---

## How to check output (summary)

Every chapter has a **Step 4 — Check it** section. The three methods used:

| Method                  | Where used                | How                                          |
|-------------------------|---------------------------|----------------------------------------------|
| Browser + `/docs` (Swagger UI) | Most chapters     | Open URL → "Try it out" → Execute → see JSON |
| `curl` command          | Body, errors, forms, files, OAuth | Copy-paste the command → read the response |
| `pytest`                | Chapter 20 (Testing)      | Run `pytest` → read pass/fail                 |

---

Good luck. Start at `00-setup/README.md`.
