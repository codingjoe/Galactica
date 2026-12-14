# Heimdall

Guard your repo against AI slop.

Label AI-generated code. Comment the findings. Close sloppy PRs. Save maintainer time, and sanity.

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
      pull-requests: write
      issues: write
      copilot-requests: write
    steps:
      - uses: codingjoe/heimdall@v1
```

No checkout. No build step. No PAT. `pull_request_target` is required for fork PRs.

Public repositories must allow `pull_request_target`.

In the repository, open **Settings → Actions → Policies** and create a policy for `.github/workflows/compliance.yml` that allows `pull_request_target`. See [Governing workflow execution](https://docs.github.com/en/actions/how-tos/administer/control-workflow-execution). Private and internal repositories can skip this.

Or create it with `gh`:

```bash
gh api repos/OWNER/REPO/actions/policies -X POST --input - <<'JSON'
{
  "name": "Allow Heimdall pull_request_target",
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

Heimdall installs Copilot CLI and gives it one prompt. Copilot inspects the pull request with `gh`, comments its verdict and evidence, applies one label, and closes slop pull requests. There is no data collector and no JSON parsing.

GitHub-hosted Copilot is the default. To use your own model key, see [BYOK](#byok).

Set `close-pr: false` to add the slop label without closing.

Drafts and bots are skipped. Admins, organization members, repo collaborators, and authors with 5 or more commits on the default branch are skipped by default. Change this with `exempt-roles` and `exempt-min-commits`.

## Configuration

### Inputs

| Input                     | Default                     | Use                                                        |
| ------------------------- | --------------------------- | ---------------------------------------------------------- |
| `model`                   | empty                       | Choose a model. Required with `api-key`                    |
| `api-key`                 | empty                       | Use your own provider key                                  |
| `provider`                | `openai`                    | Select `openai`, `azure`, or `anthropic`                   |
| `base-url`                | empty                       | Set the provider endpoint. Required with `api-key`         |
| `human-label`             | `🧬 human`                  | Label clean PRs                                            |
| `ai-label`                | `🤖 toaster`                | Label AI-looking code                                      |
| `slop-label`              | `💩 slop`                   | Label AI copy or author comments                           |
| `close-pr`                | `true`                      | Set `false` to add the slop label without closing          |
| `exempt-roles`            | `admin,member,collaborator` | List roles to skip                                         |
| `exempt-min-commits`      | `5`                         | Set the default-branch commit count that exempts an author |
| `additional-instructions` | empty                       | Append extra policy to the built-in prompt                 |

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
      pull-requests: write
      issues: write
    steps:
      - uses: codingjoe/heimdall@v1
        with:
          api-key: ${{ secrets.OLLAMA_API_KEY }}
          base-url: https://ollama.com/v1
          model: gemma4:31b
```

Supported providers are `openai`, `azure`, and `anthropic`.
