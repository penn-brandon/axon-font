# Releasing

Releases are built by GitHub Actions from a tag. Nothing built on a developer's machine is uploaded.

1. Set `VERSION` in `build.py` and add the version to `CHANGELOG.md`. Merge to `main`.
2. Rehearse: on the **Actions** tab, run the **Release** workflow on `main`. It builds, tests, and packages the font, and uploads the package as a workflow artifact without creating a release.
3. Tag the commit and push the tag. The tag must be `v` followed by `VERSION`.

   ```sh
   git tag -a v1.0.0 -m "v1.0.0"
   git push origin v1.0.0
   ```

4. The workflow runs again for the tag and creates a **draft** release with `Axon-v<version>.zip`, `Axon.woff2`, `Axon.ttf`, and `SHA256SUMS`.
5. Download the draft's files, check them against `SHA256SUMS`, and publish the release.

The font's internal version follows the Google Fonts form: release `1.0.0` is font version `1.000`, and `1.2.3` would be `1.023`. Keep the minor version below 100 and the patch version below 10 so the two forms stay in step.

If a tag build fails after the draft was created, delete the draft release before you run it again.
