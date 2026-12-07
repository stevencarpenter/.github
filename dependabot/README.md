# Grouped Dependabot version updates

GitHub reads `.github/dependabot.yml` from each repository's default branch. It does not inherit this template. The generator lists candidate directories in a Git tree. It renders only the directories you select. It never pushes changes, opens PRs, or enables auto-merge.

1. Run `python3 dependabot/render.py /path/to/repo` to list candidate entries. Use `--ref origin/main` to inspect a fetched default branch instead of `HEAD`.
2. Review existing updater configuration, workspace membership, and release policy. Detection is a convenience, not a complete inventory. Do not include examples, legacy directories, or workspace members just because they appear in the list.
3. Render the selected entries to a temporary file. For example:

   ```sh
   python3 dependabot/render.py /path/to/repo --entry cargo:/ --entry github-actions:/ > /tmp/dependabot.yml
   ```

4. Review the result before copying it into a repository. Preserve deliberate exceptions and avoid running two version updaters for the same dependencies.

The configuration requests one weekly group for routine version updates and excludes semantic major updates. The limit does not cap security PRs. Major updates need separate review. Keep manual merge unless the repository has been approved for auto-merge and enforces the required checks.

A schema check cannot prove that GitHub can resolve dependencies or create a grouped PR. Before expanding a rollout, check the first Dependabot job on the pilot's default branch. Verify that it processes each selected ecosystem without configuration or registry errors. If eligible updates exist, inspect the grouped PR and its required CI checks.
