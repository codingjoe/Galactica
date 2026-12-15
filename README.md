# Galactica

![Galactica and the Colonial Fleet in battle](assets/galactica.jpg)

Frack AI slop. So say we all.

Battlestar Galactica guards humanity against the Cylon invasion. Humans pass. Toasters get labeled. Slop goes out the airlock. Comment the findings only on closed pull requests. Save maintainer time and sanity.

## Usage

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

No checkout. No build step. No PAT. `pull_request_target` is required for fork PRs.

Public repositories must allow `pull_request_target`.

In the repository, open **Settings → Actions → Policies** and create a policy for `.github/workflows/compliance.yml` that allows `pull_request_target`. See [Governing workflow execution](https://docs.github.com/en/actions/how-tos/administer/control-workflow-execution). Private and internal repositories can skip this.

Or create it with `gh`:

```bash
gh api repos/OWNER/REPO/actions/policies -X POST --input - <<'JSON'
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

Galactica installs Copilot CLI and gives it one prompt. Copilot inspects the pull request with the read-only public GitHub MCP server and returns a verdict and report. The action applies one label, closes slop pull requests, and posts the report. It comments the verdict and evidence only after closing. For every other verdict, the action writes the verdict to the workflow summary. The model gets only read-only GitHub MCP tools. Shell, file, web, and write tools are disabled. The action applies labels, close, and report comments only to the target pull request.

Galactica counts runs of this workflow in the last 24 hours through the GitHub Actions API. It fails the job when the count reaches `throttle-per-day` without running the model. The limit does not apply to authors whose association maps to an exempt role. The default is `10`. Set it to `0` or an empty string to disable the check. This needs the `actions: read` permission. If the API call fails, the action fails.

GitHub-hosted Copilot is the default. To use your own model key, see [BYOK](#byok).

Set `close-pr: false` to add the slop label without closing. The verdict then appears in the workflow summary. Set `fail-on-ai` or `fail-on-slop` to fail the workflow for that verdict. The flags work with or without closing.

Drafts and bots are skipped. Admins, organization members, repo collaborators, and authors with 5 or more commits on the default branch are skipped by default. Change this with `exempt-roles` and `exempt-min-commits`. Set `exempt-roles` to an empty string to disable role exemptions. Set `exempt-min-commits` to `0` or an empty string to disable the commit exemption.

## Configuration

### Inputs

| Input                     | Default                     | Use                                                                |
| ------------------------- | --------------------------- | ------------------------------------------------------------------ |
| `model`                   | empty                       | Choose a model. Required with `api-key`                            |
| `api-key`                 | empty                       | Use your own provider key                                          |
| `provider`                | `openai`                    | Select `openai`, `azure`, or `anthropic`                           |
| `base-url`                | empty                       | Set the provider endpoint. Required with `api-key`                 |
| `human-label`             | `🧬 human`                  | Label clean PRs                                                    |
| `ai-label`                | `🤖 toaster`                | Label AI-looking code                                              |
| `slop-label`              | `💩 slop`                   | Label AI copy or author comments                                   |
| `close-pr`                | `true`                      | Set `false` to add the slop label without closing                  |
| `fail-on-ai`              | `false`                     | Fail the workflow for the AI label                                 |
| `fail-on-slop`            | `false`                     | Fail the workflow for the slop label                               |
| `exempt-roles`            | `admin,member,collaborator` | List roles to skip. Empty disables                                 |
| `exempt-min-commits`      | `5`                         | Set the commit count that exempts an author. Empty or `0` disables |
| `additional-instructions` | empty                       | Append extra policy to the built-in prompt                         |
| `throttle-per-day`        | `10`                        | Max workflow runs in the last 24 hours. Empty or `0` disables      |

### BYOK

Use your own provider key:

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

Supported providers are `openai`, `azure`, and `anthropic`.
