# Family Education Consultant Skill

This repository contains a reusable Skill for family education and US school and college planning. It helps an AI assistant compare options, ask for missing information, and explain the limits of its advice. The Skill is in [`SKILL/`](SKILL/). Install the **whole directory**, not only `SKILL.md`.

The Skill does not guarantee admission or financial aid. School policies, deadlines and program rules can change. Check the official source for the student's intended year. Some source material is based on machine transcription or AI review and may contain errors.

## Install for Codex

You need Git and Python 3.11.5 or newer. On Windows, open PowerShell:

```powershell
git clone https://github.com/caesar5877/hypsm.git
cd hypsm
New-Item -ItemType Directory -Force "$env:USERPROFILE\.codex\skills" | Out-Null
Copy-Item -Recurse .\SKILL "$env:USERPROFILE\.codex\skills\family-education-consultant-framework"
```

If that destination already exists, back it up or update it carefully first; do not copy into an existing directory and accidentally create a nested `SKILL` folder. Restart Codex or start a new chat if the Skill is not discovered immediately.

Install the dependencies in a Python environment and check the installation:

```powershell
cd "$env:USERPROFILE\.codex\skills\family-education-consultant-framework"
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python scripts\doctor.py
.\.venv\Scripts\python scripts\selftest.py
```

`doctor.py` checks files and dependencies. The self-test checks the supplied scripts. Passing both does not prove that every AI host has connected all tools correctly. See [the portable contract](SKILL/references/portable-contract.md) for host requirements and practical acceptance checks.

On macOS or Linux, copy the complete `SKILL` directory to your host's supported skills location, create a virtual environment with `python3 -m venv .venv`, and run `.venv/bin/python -m pip install -r requirements.txt`, then the same two scripts. Skill discovery paths depend on the host.

## Use the Skill

In a Skill-aware Codex chat, say for example:

> Use the family education consultant Skill. My child is in sixth grade, enjoys math, and has limited free time. Help us compare a math camp with school activities.

You can also ask in Chinese: “用升学顾问 Skill，帮我比较数学营和校内活动。” Share the student's grade, interests, available time, school resources and budget if you wish. Do not share names, passwords or sensitive family records. The assistant should ask for missing information when needed, respect the student's privacy, and distinguish source material from its own advice.

For current financial aid or admissions rules, the host must be able to find and read official pages, or receive a verified official URL. If it cannot verify the relevant year, the answer should say so rather than invent dates or rules.

## Use with local Qwen

A bare model does not discover or run Skill files by itself. You need a Skill-aware agent, or the included adapter with a running OpenAI-compatible local model server. The endpoint and model name below are examples; replace them with your server's settings.

From the installed Skill folder, in PowerShell:

```powershell
.\.venv\Scripts\python scripts\consult_local.py `
  "用升学顾问 Skill，帮我比较数学营和校内活动。" `
  --endpoint "http://127.0.0.1:9931/v1" `
  --model "YOUR_MODEL_NAME" `
  --intent general `
  --session "$env:TEMP\education-consultation.json"
```

The result is JSON; read its `reply` field. Reuse the same private session file for follow-up questions in the same consultation, and use a different file for another consultation. The adapter can ask clarification questions without calling the model. Its official-policy lookup is limited: when a suitable official source cannot be verified, it reports that more evidence is needed. See [the portable contract](SKILL/references/portable-contract.md) for facts, sessions and official-source options.

The adapter has been smoke-tested with one local Qwen configuration; that is not a guarantee of identical behavior across models or machines. A generic chat page is not connected merely because the files exist on disk.

## Improve the Skill with Darwin

[Darwin Skill](https://github.com/alchaincyf/darwin-skill) is a separate project. Install it using its own instructions and use a compatible agent that can access both Skills and perform the required evaluations. Darwin is **not bundled** in this repository.

1. Install or open this consultant Skill and Darwin in the agent's supported Skill locations. Ask: “Use Darwin to evaluate and improve `family-education-consultant-framework`; preserve student privacy and official-source verification.”
2. Give Darwin representative consultation tasks, including math-camp tradeoffs, family-care privacy, uncertain admissions outcomes and financial-aid questions. Keep separate cases for evaluation that are not used to tune the Skill.
3. Establish a baseline and compare real outputs with and without the Skill. For changes, compare old and new versions with blind evaluation and held-out cases. A score based only on reading the instructions is not proof of better advice.
4. Keep an improvement only when testing supports it; otherwise restore the earlier version. Review source accuracy, privacy, policy dates, tests and the complete package before sharing. Do not upload student conversations, credentials or private session files as test cases.
5. After an accepted update, refresh the package manifest as needed, run `doctor.py` and `selftest.py`, test the actual host, and commit and push the reviewed changes. Repeat the evaluation when the model, Skill or evidence changes.

Darwin's own `SKILL.md` describes its current workflow and any checkpoints; follow the installed version. No completed Darwin optimization is claimed for this release.

## Sources and limits

The package contains processed group-chat context and public-site or linked-source material. It does not contain model weights, the original WeChat database, account keys or audio/video files. The group-chat material and some linked content may contain private or third-party material: review privacy, permissions and distribution rights before sharing further. See [`FIDELITY.md`](SKILL/FIDELITY.md), [`references/external/index.md`](SKILL/references/external/index.md), and the source notes for provenance and limitations.
