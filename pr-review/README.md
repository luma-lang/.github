# Pull request review

Open a draft PR to run the repository tests and the patch preview together.
The preview lists changed paths and line counts, flags possible merge
conflicts and identifies files for which GitHub returned no patch.
Read the Copilot review and the test results before requesting a human
review. The final check does not request reviewers, approve code or merge.

The action uses a read-only token to query the pull request. It runs
no code from the patch. It checks the numeric identity of GitHub's
Copilot reviewer, the submitted state and the exact head commit.
A submitted review may include suggestions or skip files. If a review
takes more than ten minutes, rerun the failed job after it arrives.
An unavailable review, API failure or stale commit cannot pass the check.

## Maintainer setup

1. Check [Copilot review availability and billing](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/configure-code-review)
   for organization members and outside contributors. Automated reviews
   can consume credits, including on drafts and subsequent pushes.
   Turn off Copilot auto-approval and the option to count its approvals
   toward merge requirements. Verify a PR with green checks and no
   human approval still cannot merge after protection is enabled.
2. Land the shared action in `luma-lang/.github` first. Replace the
   initial `@main` references in the consuming workflows with its reviewed
   commit ID when available. The first bootstrap PR requires manual review
   if the action is not yet on the default branch.
3. In each repository, enable automatic Copilot review for drafts and
   new pushes on all branches accepting PRs. Test a draft and a second
   push. Confirm the preview and tests run and only the new review counts.
   Confirm fork reviews are available before requiring this check.
4. Review [the proposed ruleset](ruleset.json) against existing protection.
   The file describes the GitHub repository ruleset API and does nothing
   by itself. Apply it to the default branch only after verifying the
   check name and GitHub Actions integration. Use the existing Copilot
   rule if already enabled. The proposed policy also requires a current
   branch, resolved discussions and one approval. For additional
   protected branches, extend the target list as needed.

Run `python3 -B -m unittest discover -s pr-review` from the repository
root to check the preview, review identity, pagination, stale commits
and timeout behavior without an API connection.
