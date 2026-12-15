![Galactica and the Colonial Fleet in battle](assets/galactica.jpg)

# Galactica

**_Frack AI slop. So say we all._**

Battlestar Galactica guards humanity against the Cylon invasion. Humans pass. Hybrids get the side-eye. Toasters go out the airlock.

## Set up Galactica

Add one workflow to your repository:

```yaml
# .github/workflows/compliance.yml
name: Compliance

on:
  pull_request_target:
    types: [opened, synchronize, reopened, edited, ready_for_review]

concurrency:
  group: compliance-${{ github.event.pull_request.number }}
  cancel-in-progress: true

jobs:
  compliance:
    name: AI guard
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: read
      actions: read
      pull-requests: write
      issues: write
      copilot-requests: write
    steps:
      - uses: codingjoe/Galactica@main
```

The workflow needs no checkout, build step, or PAT. Use `pull_request_target` to inspect fork pull requests.

If the repository is public, allow `pull_request_target` for this workflow. Open **Settings → Actions → Policies**, add a policy for `.github/workflows/compliance.yml`, and see [Governing workflow execution](https://docs.github.com/en/actions/how-tos/administer/control-workflow-execution). Private and internal repositories can skip this step.

Or run this in the repository to create the policy with `gh`:

```bash
gh api repos/{owner}/{repo}/actions/policies -X POST --input - <<'JSON'
{
  "name": "Allow Galactica pull_request_target",
  "enforcement": "active",
  "conditions": {
    "workflow_path": {
      "include": [".github/workflows/compliance.yml"],
      "exclude": []
    }
  },
  "rules": [
    {
      "type": "restrict_action_events",
      "parameters": {
        "allowed_events": ["pull_request_target"]
      }
    }
  ]
}
JSON
```

Open a pull request to test it. Galactica runs on every matching event and writes the verdict to the workflow summary.

## Read the result

Galactica picks one verdict and applies the matching label:

- `human` adds `🧬 human` to clean pull requests. The pull request stays open.
- `hybrid` adds `🦾 hybrid` to AI-looking code or an inhuman process. The pull request stays open.
- `toaster` adds `🤖 toaster` to AI copy or author comments. By default, Galactica closes the pull request.

Galactica skips drafts, bots, exempt roles, and authors with enough commits on the default branch. It leaves skipped pull requests unlabeled.

Galactica also checks the author's public profile age, recent activity, and repository connection for signals.

Galactica comments findings only on closed pull requests. A toaster pull request gets one report comment. When a pull request stays open, only the verdict goes to the workflow summary. Galactica removes stale report comments.

## Tune the policy

Set inputs under `with:` in your workflow.

Keep toaster pull requests open but still label them:

```yaml
with:
  close-pr: false
```

Fail the job for a verdict. Both flags default to `false`:

```yaml
with:
  fail-on-ai: true
  fail-on-slop: true
```

Change the labels:

```yaml
with:
  label-human: "✅ human"
  label-ai: "🦾 hybrid"
  label-slop: "🤖 toaster"
```

By default, admins, organization members, collaborators, and authors with 5 or more commits on the default branch are exempt. Exempt only admins:

```yaml
with:
  exempt-roles: "admin"
```

Set `exempt-roles` to an empty string to disable role exemptions.

Change the default-branch commit threshold. Set `0` or an empty value to disable it:

```yaml
with:
  exempt-min-commits: "10"
```

Cap workflow runs in the last 24 hours. Galactica allows 25 runs by default. The limit does not apply to owners, organization members, and collaborators. Set `0` or an empty value to disable the cap. Keep `actions: read` in the workflow permissions to enforce it:

```yaml
with:
  throttle-per-day: "10"
```

Append repository rules to the built-in prompt:

```yaml
with:
  additional-instructions: |
    Treat documentation-only changes as human.
    Do not use vendored files as evidence.
```

## Use your own model

GitHub-hosted Copilot is the default. To use your own provider key, set `api-key`, `base-url`, and `model`. Pick `openai`, `azure`, or `anthropic` for `provider`. The default provider is `openai`. To choose a different GitHub-hosted Copilot model, set `model` without `api-key`.

```yaml
# .github/workflows/compliance.yml
name: Compliance

on:
  pull_request_target:
    types: [opened, synchronize, reopened, edited, ready_for_review]

jobs:
  compliance:
    name: AI guard
    runs-on: ubuntu-latest
    permissions:
      contents: read
      actions: read
      pull-requests: write
      issues: write
    steps:
      - uses: codingjoe/Galactica@main
        with:
          api-key: ${{ secrets.OLLAMA_API_KEY }}
          base-url: https://ollama.com/v1
          model: mimo-v2.6-flash:cloud
```
