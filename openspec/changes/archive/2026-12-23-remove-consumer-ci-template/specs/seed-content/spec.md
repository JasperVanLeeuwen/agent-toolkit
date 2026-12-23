# Spec Delta

## REMOVED Requirements

### Requirement: Consumer CI template
**Reason**: The owner doesn't use GitHub Actions, and the template is a GitHub Actions workflow.
It would never run in the owner's repositories, and it can't fetch the private toolkit without a
token.
**Migration**: Run `agent-toolkit check` before merging, by hand or in a git hook. A repository
that copied the template may delete `.github/workflows/agent-toolkit.yml`.
