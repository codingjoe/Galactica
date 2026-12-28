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
  schedule:
    - cron: "*/15 * * * *"
  workflow_dispatch:

jobs:
  select:
    name: Select pull requests
    runs-on: ubuntu-latest
    outputs:
      pull-request-numbers: ${{ steps.select.outputs.pull-request-numbers }}
    permissions:
      contents: read
      issues: read
      pull-requests: read
    steps:
      - name: Galactica Select
        id: select
        uses: codingjoe/Galactica/select@v2
        with:
          pull-request-limit: "25"

  compliance:
    name: AI guard
    needs: select
    if: needs.select.outputs.pull-request-numbers != '[]'
    concurrency:
      group: ${{ github.workflow }}-${{ matrix.pull-request-number }}
      cancel-in-progress: true
    strategy:
      fail-fast: false
      max-parallel: 4
      matrix:
        pull-request-number: ${{ fromJSON(needs.select.outputs.pull-request-numbers) }}
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: read
      pull-requests: write
      issues: write
      copilot-requests: write
    steps:
      - name: Galactica
        uses: codingjoe/Galactica@v2
        with:
          pull-request-number: ${{ matrix.pull-request-number }}
```

The workflow needs no checkout, build step, or PAT. The select job filters open pull requests by verdict label, draft state, bots, and exemptions. The compliance job runs Galactica for each selected pull request.

Remove a label to check a pull request again. Exempt pull requests stay unlabeled. Galactica filters them in the select step before it calls the model.

The select and compliance steps share label and exemption inputs. Set the same values on both steps when you override the defaults.

Open a pull request to test it. Use **Actions → Compliance → Run workflow** to run a sweep by hand.

## Read the result

Galactica picks one verdict and applies the matching label:

- `human` adds `🧬 human` to clean pull requests. The pull request stays open.
- `hybrid` adds `🦾 hybrid` to AI-looking code or an inhuman process. The pull request stays open.
- `toaster` adds `🤖 toaster` to AI copy or author comments. By default, Galactica closes the pull request.

Galactica skips drafts, bots, exempt roles, and authors with enough commits on the default branch. It leaves skipped pull requests unlabeled.

Galactica comments findings only on closed pull requests. A toaster pull request gets one report comment. When a pull request stays open, only the verdict goes to the workflow summary. Galactica removes stale report comments.

## Tune the policy

Set inputs under `with:` in your workflow.

Keep toaster pull requests open but still label them:

```yaml
with:
  close-pull-request: false
```

Fail the job for a verdict. Both flags default to `false`:

```yaml
with:
  fail-on-ai: true
  fail-on-slop: true
```

Change the labels. Add these inputs under `with:` on both Galactica steps:

```yaml
label-human: "✅ human"
label-ai: "🦾 hybrid"
label-slop: "🤖 toaster"
```

By default, admins, organization members, collaborators, and authors with 5 or more commits on the default branch are exempt. Add these inputs under `with:` on both Galactica steps to change exemptions:

```yaml
exempt-roles: "admin"
exempt-commit-threshold: "10"
```

Set `exempt-roles` to an empty string to disable role exemptions. Set `exempt-commit-threshold` to `0` or an empty value to disable the commit threshold.

Check up to 25 unlabeled pull requests per schedule run. Set `pull-request-limit` on the select step to change the batch size. Empty or `0` selects all:

```yaml
with:
  pull-request-limit: "50"
```

For event-triggered runs, limit workflow runs in the last 24 hours. Scheduled sweeps skip this limit. The limit does not apply to owners, organization members, and collaborators. Set `0` or an empty value to disable it. Give the workflow `actions: read` to enforce it:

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

Scheduled runs use the default branch and receive repository secrets, so BYOK works for fork pull requests.

```yaml
      - name: Galactica
        uses: codingjoe/Galactica@v2
        with:
          pull-request-number: ${{ matrix.pull-request-number }}
          api-key: ${{ secrets.OLLAMA_API_KEY }}
          base-url: https://ollama.com/v1
          model: mimo-v2.6-flash:cloud
```
