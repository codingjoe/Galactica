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

concurrency:
  group: ${{ github.workflow }}
  cancel-in-progress: false

env:
  LABEL_HUMAN: "🧬 human"
  LABEL_AI: "🦾 hybrid"
  LABEL_SLOP: "🤖 toaster"
  EXEMPT_ROLES: "admin,member,collaborator"
  MAX_PRS: "25"

jobs:
  select:
    name: Select PRs
    runs-on: ubuntu-latest
    outputs:
      prs: ${{ steps.list.outputs.prs }}
    permissions:
      pull-requests: read
    steps:
      - id: list
        env:
          GH_TOKEN: ${{ github.token }}
          GH_REPO: ${{ github.repository }}
        run: |
          set -euo pipefail
          prs=$(gh api --paginate "repos/$GH_REPO/pulls?state=open&per_page=100" --slurp \
            | jq -c \
              --arg human "$LABEL_HUMAN" \
              --arg ai "$LABEL_AI" \
              --arg slop "$LABEL_SLOP" \
              --arg exempt "$EXEMPT_ROLES" \
              --argjson max "$MAX_PRS" '
                def exempt_role:
                  (.author_association // "" | ascii_downcase)
                  | if . == "owner" then "admin"
                    elif . == "member" then "member"
                    elif . == "collaborator" then "collaborator"
                    else "" end;
                [add[] | select(.draft == false)
                 | select((.user.login // "" | endswith("[bot]")) | not)
                 | select([.labels[].name] | any(. == $human or . == $ai or . == $slop) | not)
                 | select(exempt_role as $role | ($role == "") or (($exempt | ascii_downcase | split(",")) | index($role) | not))
                 | .number]
                | .[0:$max]
              ')
          echo "prs=$prs" >> "$GITHUB_OUTPUT"

  compliance:
    name: AI guard
    needs: select
    if: needs.select.outputs.prs != '[]'
    strategy:
      fail-fast: false
      max-parallel: 4
      matrix:
        pr: ${{ fromJSON(needs.select.outputs.prs) }}
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: read
      pull-requests: write
      issues: write
      copilot-requests: write
    steps:
      - uses: codingjoe/Galactica@main
        with:
          pr-number: ${{ matrix.pr }}
          label-human: ${{ env.LABEL_HUMAN }}
          label-ai: ${{ env.LABEL_AI }}
          label-slop: ${{ env.LABEL_SLOP }}
          exempt-roles: ${{ env.EXEMPT_ROLES }}
```

The workflow needs no checkout, build step, or PAT. It runs on a schedule and checks open pull requests that do not have a verdict label. Remove a label to check a pull request again.

Skipped pull requests stay unlabeled. Galactica checks exemptions before it calls the model, so skipped pull requests are cheap.

Open a pull request to test it. Use **Actions → Compliance → Run workflow** to run a sweep by hand.

For instant checks on every pull request event, use the `pull_request_target` trigger instead. Public repositories block it by default and need an Actions policy for the workflow.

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
  close-pr: false
```

Fail the job for a verdict. Both flags default to `false`:

```yaml
with:
  fail-on-ai: true
  fail-on-slop: true
```

Change the labels in the workflow environment:

```yaml
env:
  LABEL_HUMAN: "✅ human"
  LABEL_AI: "🦾 hybrid"
  LABEL_SLOP: "🤖 toaster"
```

By default, admins, organization members, collaborators, and authors with 5 or more commits on the default branch are exempt. Exempt only admins:

```yaml
env:
  EXEMPT_ROLES: "admin"
```

Set `EXEMPT_ROLES` to an empty string to disable role exemptions.

Change the default-branch commit threshold. Set `0` or an empty value to disable it:

```yaml
with:
  exempt-min-commits: "10"
```

For event-triggered runs, limit workflow runs in the last 24 hours. Scheduled sweeps skip this limit. The limit does not apply to owners, organization members, and collaborators. Set `0` or an empty value to disable it. Give the workflow `actions: read` to enforce it:

```yaml
with:
  throttle-per-day: "10"
```

Check up to 25 unlabeled pull requests per schedule run. Change `MAX_PRS` in the workflow environment to raise or lower the batch size.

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
      - uses: codingjoe/Galactica@main
        with:
          pr-number: ${{ matrix.pr }}
          label-human: ${{ env.LABEL_HUMAN }}
          label-ai: ${{ env.LABEL_AI }}
          label-slop: ${{ env.LABEL_SLOP }}
          exempt-roles: ${{ env.EXEMPT_ROLES }}
          api-key: ${{ secrets.OLLAMA_API_KEY }}
          base-url: https://ollama.com/v1
          model: mimo-v2.6-flash:cloud
```
