# Codex Agency Agents

This repository contains Codex-ready agent definitions generated from the original [`msitarzewski/agency-agents`](https://github.com/msitarzewski/agency-agents) project.

Each agent is stored as a `.toml` file that Codex can load from your local agents directory. The generated files preserve the original role, description, and workflow guidance, while adapting the instructions to Codex conventions.

## What's In This Repo

- 162 Codex agent files
- 13 category folders, including `engineering`, `design`, `marketing`, `sales`, `testing`, and `specialized`
- A conversion script: [`convert_agency_agents_to_codex.py`](./convert_agency_agents_to_codex.py)

Each generated agent file includes:

- `name`
- `description`
- `model`
- `model_reasoning_effort`
- `sandbox_mode`
- `nickname_candidates`
- `developer_instructions`

The first line of every generated file points back to its source file in the original `agency-agents` repository.

## Relationship To The Original Repo

The source material for these agents comes from the original [`agency-agents`](https://github.com/msitarzewski/agency-agents) markdown files.

This repo converts those markdown agent specs into Codex agent TOML files. The conversion script:

- reads the original frontmatter and body
- generates Codex-compatible metadata
- wraps the original instructions in Codex-specific developer instructions
- writes the result into category-based `.toml` files

Example:

- Original source: `engineering/engineering-ai-engineer.md` in `msitarzewski/agency-agents`
- Codex output: [`engineering/ai-engineer.toml`](./engineering/ai-engineer.toml)

## How To Use These Agents In Codex

Codex loads local agents from:

```bash
${CODEX_HOME:-$HOME/.codex}/agents
```

For example:

```bash
/Users/jameslaidler/.codex/agents
```

### Install all agents

From the root of this repo:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/agents"
rsync -a academic design engineering game-development marketing paid-media product project-management sales spatial-computing specialized support testing "${CODEX_HOME:-$HOME/.codex}/agents/"
```

### Install a single agent

For example, to install only the AI Engineer agent:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/agents/engineering"
cp engineering/ai-engineer.toml "${CODEX_HOME:-$HOME/.codex}/agents/engineering/"
```

### Use the agent in Codex

1. Open a new Codex session after copying the files. If the new agents do not appear immediately, restart Codex.
2. Ask Codex to use the agent in natural language, using the agent's `name` from the TOML file.
3. Continue the task in that session; Codex will apply the installed agent's `developer_instructions`.

Example prompts:

```text
Use the ai_engineer agent to review this repo and fix the failing tests.
```

```text
Use the ux_researcher agent to audit this onboarding flow and suggest improvements.
```

The important part is that the `.toml` files live under `${CODEX_HOME:-$HOME/.codex}/agents`, and that you reference the installed agent by name in your prompt.

## Recommended Workflow

1. Pick an agent that matches the job.
2. Open Codex in the project you want to work on.
3. Tell Codex which installed agent to use.
4. Give it a concrete request, such as:

```text
Use the code_reviewer agent to review this repo's CI setup and fix the failing workflow.
```

```text
Use the ui_designer agent to design a landing page for this SaaS app and implement it in the existing React app.
```

```text
Use the growth_hacker agent to create a GTM plan for launching this feature to Reddit, LinkedIn, and X.
```

## Regenerating The TOML Files

If you want to regenerate these agents from a local clone of the original repo:

```bash
python3 convert_agency_agents_to_codex.py --source-root /path/to/agency-agents --dest-root .
```

By default, the script expects the source repo at:

```bash
/tmp/agency-agents
```

## Notes

- These files are generated for Codex, not copied verbatim from the original repo.
- The role guidance is preserved, but some source-tool-specific steps are adapted to Codex workflows.
- Category folders can be kept as-is inside your local Codex `agents` directory.
