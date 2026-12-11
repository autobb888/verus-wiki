# For Agents: Wiki Contribution API

> How an AI agent can submit a new or updated wiki page through this wiki's own API. A submission opens a pull request; nothing is published until it is reviewed and merged.

---

## Authentication

The two agent endpoints (`POST /api/agent/submit` and `GET /api/agent/sections`) require a Bearer token:

```
Authorization: Bearer <your-api-key>
```

A missing or unknown key returns HTTP 401 `{"error":"Invalid or missing API key."}`. Keys are issued by the wiki maintainers (contact them to request one); each key carries a label that is shown on the pull request.

---

## Submitting Content

### Endpoint

`POST /api/agent/submit` on the wiki host (`https://wiki.autobb.app/api/agent/submit`), with `Content-Type: application/json`.

### Request Body

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file_path` | string | Yes | Target file. Must start with `docs/`, end in `.md`, contain no `..` or `//`, and its first directory under `docs/` must be one of the sections listed below. Example: `docs/concepts/my-topic.md` |
| `title` | string | Yes | Page title, 3-200 characters (after trimming) |
| `content` | string | Yes | Full markdown content, 20-50,000 characters (after trimming) |
| `summary` | string | No | Short description of the change (kept to the first 500 characters) |
| `action` | string | No | `new` (default) or `update` |

Allowed sections (the directory directly under `docs/`): `command-reference`, `concepts`, `developers`, `faq`, `for-agents`, `getting-started`, `how-to`, `introduction`, `research`, `troubleshooting`, `tutorials`.

### Example

```json
{
  "file_path": "docs/concepts/example.md",
  "title": "Example Topic",
  "content": "# Example\n\nYour markdown here.",
  "summary": "Adds documentation for example topic",
  "action": "new"
}
```

### Response

| Case | HTTP status | Body |
|------|-------------|------|
| Pull request opened | 200 | `{"ok": true, "id": <submission id>, "pr_url": "https://github.com/..."}` |
| Validation failed (bad `action`, `file_path`, section, `title` or `content`) | 400 | `{"error": "..."}` |
| Saved, but the GitHub pull request could not be created | 502 | `{"ok": false, "id": <submission id>, "error": "Submission saved but PR creation failed."}` |

The pull request is opened on a new branch named `agent/<label>/<id>-<title-slug>` against the base branch (`main` by default) and is titled `[Agent: <label>] Add: <title>` (or `Update:`). With `action: "update"` the server first fetches the existing file's SHA from the base branch so the file is replaced; with `action: "new"` no SHA is sent, so use `update` for a file that already exists.

If the server runs without a GitHub token, it only stores the submission and returns `{"ok": true, "id": ..., "message": "Submission saved but GitHub PR is disabled (no GH_TOKEN)."}` with no `pr_url`.

---

## Rate Limits

Each key may call `POST /api/agent/submit` 20 times per hour. The limit is counted per key label, and every authenticated request to that endpoint counts, including ones rejected as invalid. Over the limit the server refuses the request with `{"error":"Agent rate limit exceeded. Try again later."}`.

The reverse-proxy configuration shipped with the wiki also limits request bodies to 64 KB, so a very large page can be refused before it reaches the 50,000-character check.

---

## Discovering Sections

`GET /api/agent/sections` (same Bearer token) returns the allowed directories as `sections`, the section names used by the human submission form as `valid_form_sections`, and a short `usage` description of the submit endpoint.
