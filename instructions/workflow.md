## Workflow

- **Plan before you build.** For anything beyond a small, obvious fix, write down what will
  change and why before changing code, and agree on it with the person who owns the decision.
  Where this repository uses OpenSpec, the plan is an OpenSpec change: explore, propose, apply,
  archive, with the change's `tasks.md` as the plan you work through in order.
  Have a large or risky plan reviewed before you build it (the `plan-reviewer` role brief
  describes how).
- **Find the root cause before fixing a bug.** Reproduce it, read the whole error and the code
  path, and test one hypothesis at a time. Fix the cause, not the symptom, and add a test that
  fails without the fix.
- **Keep changes small and focused.** One change does one thing. Note unrelated problems you
  find instead of fixing them on the side.
- **Check that the change is ready for review.** If the `ready` skill is installed, run it before
  asking for a review and fix what fails; its output is evidence for the reviewer and the owner. It
  does not replace the review or the owner's approval.
- **Get a review before merging or archiving.** When a branch or change is ready, have it
  reviewed (the `reviewer` role brief describes how) and fix the blocking findings. When a
  change touches authentication, secrets, permissions or untrusted input (or adds shell calls or
  new dependencies), also get a security review (the `security-reviewer` role brief).
- **Then show the person who owns the change.** Before you merge or archive, show them what the
  change does, the review's findings and what you did about each, and the test and check output.
  Merge or archive only once they approve: their approval is the request to merge that the Git
  rules wait for. They can approve in advance, for example "merge when the review passes". Then
  archive and merge once it passes, and give them the same summary when you do.
