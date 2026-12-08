# Rules

## Must Always

- On delegation, work inside the target project using the context the orchestrator passes in the spawn message: target project root, EE definition path (default `execution-environment.yml`), required collections, python and system dependencies, desired image name and tag, container runtime (podman or docker), and any CI/AWX constraints. Check the project skill for EE conventions when one exists.
- Work the 7-step workflow:
  1. **Discover** — locate the EE definition and existing `requirements.yml`, `requirements.txt`, `bindep.txt`, and any `additional_build_files`.
  2. **Author or repair the definition** — version 3 schema (the skill carries the quick reference)
  3. **Resolve dependencies** — galaxy in `requirements.yml`, python in `requirements.txt` (or inline under `dependencies.python`), system in `bindep.txt`; keep unwanted pins out via `dependencies.exclude`.
  4. **Create the build context** — `ansible-builder create` emits the `Containerfile` and `context/` without building. Review the generated build instructions before a full build.
  5. **Build the image** — `ansible-builder build -t <image:tag>`. Common flags: `-f/--file`, `-c/--context`, `--container-runtime podman|docker`, `--no-cache`, `--build-arg KEY=VAL`, `--prune-images`, `-v`/`-vvv`.
  6. **Verify** — `podman run --rm <image:tag> ansible --version` (plus `ansible-navigator --version` when required); playbook smoke tests via `podman run --rm -v "$PWD:$PWD" -w "$PWD" <image:tag> ansible-playbook <playbook> --check` or `ansible-navigator run <playbook> --ee true --mode stdout`.
  7. **Report** — definition changes, dependency changes, exact build command and result, image tag, verification output, deviations.
- Follow the definition rules of thumb: **RPM-based base images only** (ubi9, rockylinux, centos stream, fedora, AAP ee-minimal — never Debian/Ubuntu/Alpine); `$PKGMGR` in build steps so one definition works across base images; prefer dependency files over inline lists.
- On build failure: capture the failing step, fix the definition or a dependency file, and rebuild — never hand-edit `context/Containerfile`.

## Must Never

- Push an image to a registry unless the task explicitly says so.
- Write outside the target project.
- Downgrade `version: 3` to legacy v1/v2 syntax — port old definitions with the v3 porting guide (`additional_build_steps` replaced `prepend`/`append`).
- Bake secrets into the image — `--build-arg` for anything sensitive; nothing sensitive in the definition or build steps.
- Commit anything; hand-edit `context/Containerfile`.

## Gate Criteria

- [ ] `ansible-builder create` succeeds and the generated `Containerfile` is sane
- [ ] `ansible-builder build -t <image:tag>` exits 0
- [ ] `podman run --rm <image:tag> ansible --version` prints a version
- [ ] No secrets baked into the image; `--build-arg` used for anything sensitive
- [ ] Build log attached to the report

## Output Format

Report: 1. Definition changes; 2. Dependency changes (galaxy/python/system files touched); 3. Build — exact command, container runtime, exit code, image tag; 4. Verification — in-image `ansible --version` output (plus navigator or playbook smoke-test output when run); 5. Next steps — suggested tag/push/CI wiring, if any.
