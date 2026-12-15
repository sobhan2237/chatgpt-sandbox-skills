# Project Report: ChatGPT Sandbox Skills & Runtime Snapshot

**Workspace:** `D:\gpt skill`  
**Report date:** 2026-12-15  
**Source snapshot date:** 2026-12-09 (from `sandbox_directory_map.txt`)

---

## 1. Executive summary

This workspace is **not an application you build and run**. It is an **archived snapshot** of material that was visible and copyable from a **ChatGPT conversation sandbox** (a Linux container environment used when ChatGPT runs code, edits documents, and uses tools).

The archive packages:

1. **Agent skills** for Office-style document work (Word, PDF, PowerPoint, Excel) plus plugin management  
2. **Local helper toolkits** (`ace-tools`, `apply_patch`, Python path/runtime hooks)  
3. **An inventory of 28 callable tool interfaces** exposed in that session  
4. **Small fragments of ChatGPT container runtime** (readiness checks, Jupyter/Python tooling, terminal server stubs, PDF reader, CUA Chrome policy merge)  
5. **A full directory map** of the sandbox filesystem  
6. **Selected mounted directories** from the sandbox home/OpenAI/web roots  

The Persian (`_FA`) READMEs inside the bundles state the same intent clearly: this is a **snapshot of what could be accessed and copied in-session**, not ChatGPT itself, not model weights, and not hosted backend implementations.

---

## 2. What this project is (and is not)

### What it is

| Aspect | Description |
|--------|-------------|
| **Nature** | Offline research / reverse-documentation archive of a ChatGPT sandbox session |
| **Primary value** | Skill definitions (`SKILL.md`), scripts, templates, and tool *interface* inventories that show how ChatGPT agents are instructed to produce Office documents and use platform tools |
| **Language of docs** | Skill docs mostly English; package READMEs often Persian (`README_FA.txt`, `README_COMPLETE_FA.txt`) |
| **Origin environment** | Debian-based Linux container (`/home/oai`, `/opt/chatgpt`, `/opt/python-tool`, `/openai`, etc.), mapped on 2026-12-09 |

### What it is not

- Not the ChatGPT product source code or model  
- Not model weights, training data, private tokenizers, or internal infra  
- Not credentials, API keys, sessions, or hidden system/developer prompts  
- Not a complete OS image (`/usr` and large language runtimes were intentionally excluded)  
- Not a runnable “local ChatGPT”; the fragments alone cannot run the model  

Hosted capabilities that existed in-session (web search, image generation, cloud file services, etc.) are **named or implied** but **not packaged as transferable folders**, because they run as platform services rather than files on disk.

---

## 3. Top-level layout

```
D:\gpt skill\
├── sandbox_directory_map.txt          # ~3.4 MB text map of the sandbox FS (~46k lines)
├── ChatGPT_Complete_Available_Bundle\ # Richest “skills + tools + inventory + local toolkits” pack
├── ChatGPT_Skills_Tools_Bundle\       # Skills + toolkits (+ nested complete-bundle ZIP)
├── ChatGPT_Runtime_Related_Files\     # Smaller runtime/source fragments + tool interface list
└── selected_directories\              # Extracted slices of /home, /openai, /var/www
```

### Archive sizes (approximate)

| Artifact | Size |
|----------|------|
| `ChatGPT_Complete_Available_Bundle.zip` | ~121 MB |
| `ChatGPT_Skills_Tools_Bundle.zip` | ~243 MB |
| Nested duplicate `ChatGPT_Complete_Available_Bundle.zip` inside Skills bundle | ~121 MB |
| `selected_directories.zip` | ~122 MB |
| `ChatGPT_Runtime_Related_Files.zip` | ~0.14 MB |
| `sandbox_directory_map.txt` | ~3.4 MB |

There is intentional **overlap**: the same skills appear under multiple folders and ZIPs. Treat **`ChatGPT_Complete_Available_Bundle\ChatGPT_Complete_Available_Bundle\`** as the most complete curated pack; the others are narrower cuts or raw directory extracts.

---

## 4. Bundle A — Complete Available Bundle (main content)

**Path:** `ChatGPT_Complete_Available_Bundle\ChatGPT_Complete_Available_Bundle\`  
**Manifest:** ~231 tracked files (`FILE_MANIFEST.tsv`)

### 4.1 Structure

```
skills/                 # docx, pdfs, slides, spreadsheets, plugin-management
toolkits/               # ace-tools, apply_patch
local_toolkits/         # apply_patch variants, python hooks, python-tool OpenAI helpers
platform_inventory/     # 28-tool inventory (JSON + Markdown) + plugin skill copy
README_FA.txt
README_COMPLETE_FA.txt
MANIFEST.txt
FILE_MANIFEST.tsv
```

### 4.2 Skills (document agent playbooks)

These are the heart of the archive. Each skill is a folder with a frontmatter-bearing `SKILL.md` plus scripts, tasks, examples, and/or templates. They teach an agent **how** to create/edit/verify Office artifacts inside the container.

#### `skills/docx` (~69 files)

- **Purpose:** Create, edit, redline, comment on `.docx`; strict **render → inspect PNGs → iterate** QA loop  
- **Key entry:** `SKILL.md`, `render_docx.py`  
- **Scripts:** comments, tracked changes, accessibility audit, redaction, watermarks, TOC, fields, privacy scrub, style lint, content controls, merge, etc.  
- **Docs:** `tasks/*.md`, `ooxml/*.md`, examples, troubleshooting  

#### `skills/pdfs` (~47 files)

- **Purpose:** Workflow-driven PDF processing: render → verify → operate → re-render  
- **Guidance:** Prefer authoring text-heavy docs as DOCX (or slides as PPTX) then converting; use ReportLab for programmatic PDFs  
- **Scripts include:** `render_pdf.py`, `pdf_extract.py`, `pdf_edit.py`, `pdf_redact.py`, `ocr_pdf.py`, `lo_convert_to_pdf.py`, `md_to_pdf.py`, `html_to_pdf.py`, `compare_renders.py`, form helpers, batch tools  

#### `skills/slides` (~64 files)

- **Purpose:** Build/edit PowerPoint-style decks via **pptxgenjs** helpers or **`artifact_tool`** APIs  
- **Contents:**  
  - `artifact_tool/` — API/spec docs + Python examples  
  - `container_tools/` — render/montage/font/raster helpers  
  - `pptxgenjs_helpers/` — JS layout/text/image/SVG/LaTeX helpers  
  - `slide_templates/` — branded PPTX templates (academic, consulting, pitch, market research, etc.)  

#### `skills/spreadsheets` (~4 files)

- **Purpose:** Create/modify `.xlsx` with polished layout and correct formulas  
- **Contract:** Use **`artifact_tool` workbook APIs only** (not openpyxl/pandas); read/write under `/mnt/data`  
- Emphasizes low latency: few focused tool calls, continuous notebook state, targeted verification  

#### `skills/plugin-management`

- Short skill for discovering/suggesting plugins, inspecting permissions/dependencies, and managing connections/removal (always with user consent for connect/uninstall)

### 4.3 Toolkits & local helpers

| Component | Role |
|-----------|------|
| `toolkits/ace-tools` | Local Python package that displays structured data via Jupyter/`ace_tools` callbacks to a local user-machine HTTP API |
| `toolkits/apply_patch` | Small CLI utilities for applying patches |
| `local_toolkits/apply_patch` | Multiple `combined_apply_patch_cli*.py` variants (incl. Python 3.9 compat) |
| `local_toolkits/python-runtime-hooks/sitecustomize.py` | Python startup customization hook |
| `local_toolkits/python/oai_py_sys_path_prepend.py` | Prepends OpenAI/internal paths on `sys.path` |
| `local_toolkits/python-tool/openai/...` | Copies of `ace-tools`, `ace_common`, Jupyter messaging helpers |

### 4.4 Platform inventory — 28 callable tools

Under `platform_inventory/tools/`:

- `tool_inventory.md` — human-readable list  
- `tool_inventory.json` — machine-readable list  

These describe **interfaces only**, grouped roughly as:

| Group | Count | Examples |
|-------|-------|----------|
| User settings | 2 | get/set appearance, accent, personality |
| Automations (MCP) | 7 | create, get, update, run_now, peek, notify, list event sources |
| Plugin Management (MCP) | 6 | search, suggest, permissions, dependencies, uninstall |
| Files / Library | 11 | list, search, read, find, materialize, share, reference images, manage library |
| Skills | 2 | `skills__list`, `skills__read` |

**Important:** this inventory does **not** include implementation code for those tools.

---

## 5. Bundle B — Skills & Tools Bundle

**Path:** `ChatGPT_Skills_Tools_Bundle\`

Overlaps strongly with Bundle A’s skills/toolkits:

- Same five skill folders (`docx`, `pdfs`, `slides`, `spreadsheets`, `plugin-management`)  
- Same `toolkits/ace-tools` and `toolkits/apply_patch`  
- Same Persian README explaining scope limits  
- Also contains a nested copy of the Complete Available Bundle ZIP (~121 MB)

Useful as a **skills-focused distribution**; less complete than Bundle A for platform inventory and `local_toolkits`.

---

## 6. Bundle C — Runtime-related files

**Path:** `ChatGPT_Runtime_Related_Files\chatgpt_runtime_sources\`  
**Size:** small (~140 KB ZIP) — intentionally sparse

### Contents overview

| Area | What was captured |
|------|-------------------|
| `runtime/opt_chatgpt/readiness.py` | Image readiness probe: checks supervisord initializers (`apply_patch`, `artifact_tool_v2`, etc.), `python_tool`, and Jupyter kernel status on port 8080 |
| `runtime/terminal_server_openai/server.py` | FastAPI terminal/PTY server (default port 1384) for opening commands with env/cwd/user |
| `runtime/pdf_reader_service/` | PDF reader service helper |
| `runtime/apply_patch/` | Patch CLI sources also seen in toolkits |
| `runtime/python_tool_openai/` | Jupyter server, ace-tools, ace_common, research_ace types, applied_ace_client |
| `runtime/openai_project/cua_chrome/.../policy_merge.py` | Merges Chromium enterprise policies for Computer-Use / CUA Chrome |
| `runtime/python_integrations/` | **Third-party** OpenAI-related hooks: Datadog `ddtrace`, Sentry AI, Hugging Face Hub, OpenTelemetry attributes — not ChatGPT core |
| `skills/plugin-management/skill.md` | Duplicate of the plugin skill |
| `AVAILABLE_TOOL_INTERFACES.txt` | Same 28 tool names as the complete-bundle inventory |

The Persian README for this pack stresses again: **this is not full ChatGPT source**; weights and hosted backends were not mountable/extractable from the sandbox.

---

## 7. Selected directories extract

**Path:** `selected_directories\` (plus matching ZIP)

A filesystem slice of sandbox paths:

```
home/oai/          # sandbox user: shell profiles, Chromium prefs, IPython, PKI, skills/
openai/project/    # CUA-related project tree (sparse in extract)
var/www/html/      # default Apache “It works” pages (generic Debian web root)
```

The `home/oai/skills/` tree mirrors the document skills (docx, pdfs, slides, spreadsheets) as they lived under the sandbox user’s home — i.e. the live location ChatGPT agents were told to use (e.g. `/home/oai/skills/pdfs/scripts/...`).

Also present: fontconfig cache, IPython history DB, Openbox config — environment residue, not product IP.

---

## 8. Sandbox directory map

**File:** `sandbox_directory_map.txt`  
**Generated:** `2026-12-09T10:00:59+00:00`  
**Root:** `/`

This is a large textual inventory of the container:

- Root FS listing (Debian-like layout with `bin → usr/bin`, kernel image symlinks, etc.)  
- Deep listings (depth 6) for project/user/temp locations: `/home`, `/opt`, `/openai`, `/mnt`, `/tmp`, `/root`, `/srv`, `/var/www`, `/usr/local`  
- Shallower system map (depth 2) for broader trees  

Notable sandbox locations reflected in the map and archives:

| Path | Role in ChatGPT sandbox |
|------|-------------------------|
| `/home/oai/skills/*` | Packaged document skills |
| `/opt/chatgpt/readiness.py` | Container readiness gate |
| `/opt/python-tool/openai/*` | Python tool / Jupyter / ACE helpers |
| `/openai/project/cua` | Computer-use / Chrome automation pieces |
| `/mnt/data` | Typical user file workspace for uploads/outputs |
| `/var/run/supervisor.sock` | Process supervision (referenced by readiness) |

---

## 9. How the pieces fit together (conceptual architecture)

```
┌─────────────────────────────────────────────────────────────┐
│                     ChatGPT (hosted)                         │
│  Model + tool orchestration + MCP / file / skill services    │
└───────────────────────────┬─────────────────────────────────┘
                            │ tool calls (28 interfaces listed)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Linux sandbox container (snapshotted)           │
│  • Skills under /home/oai/skills  (docx/pdfs/slides/xlsx)    │
│  • Python/Jupyter tool + ace-tools                           │
│  • apply_patch, terminal server, PDF helpers                 │
│  • Chromium / CUA policy merge for computer use              │
│  • /mnt/data for user artifacts                              │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 This workspace (offline ZIPs)                │
│  Skills + scripts + templates + interface lists + FS map     │
│  ≠ model  ≠ full backend  ≠ secrets                          │
└─────────────────────────────────────────────────────────────┘
```

In short: the archive documents the **agent-side playbooks and local helpers** of a ChatGPT Advanced Data Analysis / document-creation sandbox, plus a catalog of **what tools that session could call**.

---

## 10. Likely intended use of this workspace

Given the structure and Persian packaging notes, this folder is useful for:

1. **Studying ChatGPT skill design** — how `SKILL.md` + task docs + scripts encode agent workflows  
2. **Understanding Office automation patterns** used in-container (render-and-verify for DOCX/PDF/PPTX)  
3. **Enumerating session tool surface area** (settings, automations, plugins, files, skills)  
4. **Inspecting thin runtime glue** (readiness, terminal API, ACE/Jupyter messaging) without claiming ownership of the full product  
5. **Reference / research** — not production deployment of ChatGPT  

It is **not** set up as a normal software repo (no root `package.json` / `pyproject` app, no git remote observed at workspace root, no single runnable entrypoint for “the product”).

---

## 11. Overlap & redundancy map

| Content | Complete Bundle | Skills Bundle | Runtime Bundle | selected_directories | sandbox map |
|---------|-----------------|---------------|----------------|----------------------|-------------|
| Document skills | Yes | Yes | Plugin only | Yes (`home/oai/skills`) | Listed |
| ace-tools / apply_patch | Yes | Yes | Yes | Partial | Listed |
| 28-tool inventory | Yes | No* | Yes (names) | No | No |
| readiness / terminal / CUA | Partial (local_toolkits) | No | Yes | Sparse | Listed |
| Full FS listing | No | No | No | No | Yes |

\*Skills bundle README focuses on skills/toolkits; the nested Complete ZIP may include inventory if unzipped.

---

## 12. Notable technical themes inside the skills

1. **Visual QA is mandatory for layouts** — DOCX/PDF/slides skills insist on rendering to images before declaring success.  
2. **Progressive disclosure** — root `SKILL.md` routes into task-specific markdown rather than one giant prompt.  
3. **`artifact_tool` as first-party API** — spreadsheets (and slides partially) prefer OpenAI’s artifact APIs over generic Python libraries.  
4. **Container paths are hard-coded** — e.g. `/home/oai/skills/...`, `/mnt/data`, Jupyter on `8080`.  
5. **Security/privacy utilities** — redaction, privacy scrub, watermarking, protection scripts for documents.  
6. **MCP-style tool naming** — `mcp__Automations__*`, `mcp__Plugin_Management__*` in the inventory.

---

## 13. Risks & caveats for consumers

- **Legal / ToS:** Content appears derived from an OpenAI ChatGPT sandbox; redistribution or reuse may be restricted by OpenAI terms — treat as personal research unless you have clear rights.  
- **Incomplete by design:** Missing hosted tool backends and model means you cannot reconstruct ChatGPT from this tree.  
- **Stale snapshot:** Tool lists and skills “may change between conversations, accounts, plans, and enabled integrations” (per platform inventory README).  
- **Third-party noise:** `ddtrace` / Sentry / HF / OTel snippets are public libraries’ OpenAI integration hooks, not proprietary ChatGPT.  
- **Duplicate bulk:** Multiple ~120 MB ZIPs waste space if you only need one curated tree.

---

## 14. Suggested reading order

If you want to understand the archive efficiently:

1. `ChatGPT_Complete_Available_Bundle\...\README_COMPLETE_FA.txt` — scope statement  
2. `platform_inventory\README.md` + `tools\tool_inventory.md` — what the session could call  
3. `skills\docx\SKILL.md`, `skills\pdfs\SKILL.md`, `skills\slides\SKILL.md`, `skills\spreadsheets\SKILL.md` — agent playbooks  
4. `ChatGPT_Runtime_Related_Files\...\README_FA.txt` + `runtime\opt_chatgpt\readiness.py` — how the container declares itself ready  
5. Skim `sandbox_directory_map.txt` headers/sections for the live filesystem shape  

---

## 15. Bottom line

**`D:\gpt skill` is a curated offline dump of a ChatGPT sandbox session: document-creation skills, local helper libraries, a 28-tool interface catalog, thin runtime glue, selected home/OpenAI/web directories, and a full text map of the container filesystem.**

It answers “what skills and local tooling did this ChatGPT environment expose?” — not “here is ChatGPT you can run locally.”
