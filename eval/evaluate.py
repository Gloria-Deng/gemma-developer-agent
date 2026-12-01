#!/usr/bin/env python3
"""Run the official swegemma CLI with isolated task commands.

Use: python evaluate.py eval [swegemma options] [--reference-patch]
HPXG_EVAL_DEPS lists read-only Python dependency directories.
HPXG_EVAL_WHEELS lists read-only wheel directories. Separate paths with colons.
HPXG_EVAL_MODEL_TIMEOUT_SECONDS sets the HTTP wait time for a model response.
G4DA_APPTAINER_IMAGE selects the Apptainer task runtime instead of bubblewrap.
G4DA_APPTAINER_GIT is the directory of the offline Git installation.
"""

import os
import shutil
import sys
from functools import partial
from pathlib import Path


def apptainer_launcher(image, runtime_paths):
    apptainer = shutil.which("apptainer")
    if apptainer is None:
        raise SystemExit("apptainer is required when G4DA_APPTAINER_IMAGE is set.")
    git_root = Path(os.environ["G4DA_APPTAINER_GIT"]).resolve(strict=True)
    prefix = [
        apptainer, "--quiet", "exec", "--cleanenv", "--containall", "--no-home",
        "--no-mount", "hostfs,cwd,bind-paths", "--net", "--network", "none",
        "--bind", f"{git_root}:/opt/g4da-git:ro",
    ]
    for path in runtime_paths:
        prefix.extend(("--bind", f"{path}:{path}:ro"))
    return prefix, str(Path(image).resolve(strict=True))


def main():
    from swegemma import cli, evaluate
    from swegemma.sandbox import subprocess as task_subprocess

    args = sys.argv[1:]
    reference_patch = "--reference-patch" in args
    args = [arg for arg in args if arg != "--reference-patch"]
    if not args or args in (["-h"], ["--help"]):
        print(__doc__)
        return cli.main(args)

    if model_timeout := os.environ.get("HPXG_EVAL_MODEL_TIMEOUT_SECONDS"):
        cli.LiteLlm = partial(cli.LiteLlm, timeout=float(model_timeout))

    runtime_dirs = [Path(sys.base_prefix)]
    if sys.prefix != sys.base_prefix:
        runtime_dirs.extend(Path(sys.prefix) / name for name in ("bin", "lib", "lib64"))
    dependency_dirs = [path for path in os.environ.get("HPXG_EVAL_DEPS", "").split(os.pathsep) if path]
    wheel_dirs = [path for path in os.environ.get("HPXG_EVAL_WHEELS", "").split(os.pathsep) if path]
    extra_dirs = [Path(path) for path in dependency_dirs + wheel_dirs]
    for path in extra_dirs:
        if not path.is_absolute() or not path.is_dir():
            raise SystemExit(f"Read-only task mount must be an existing absolute directory: {path}")
    runtime_paths = [
        path for path in dict.fromkeys(runtime_dirs + extra_dirs)
        if path.is_dir() and not path.is_relative_to("/usr")
    ]

    image = os.environ.get("G4DA_APPTAINER_IMAGE")
    if image:
        apptainer, image = apptainer_launcher(image, runtime_paths)
    else:
        bwrap = shutil.which("bwrap")
        if bwrap is None:
            raise SystemExit("bwrap is required to run task commands.")
        mounts = [
            "--ro-bind", "/usr", "/usr",
            "--ro-bind-try", "/etc/ld.so.cache", "/etc/ld.so.cache",
        ]
        for path in map(Path, ("/bin", "/lib", "/lib64")):
            if path.is_symlink():
                mounts.extend(("--symlink", os.readlink(path), str(path)))
            elif path.is_dir():
                mounts.extend(("--ro-bind", str(path), str(path)))
        for path in runtime_paths:
            mounts.extend(("--ro-bind", str(path), str(path)))

    execute = task_subprocess.execute_subprocess_command

    def execute_isolated(*, command, cwd, env, timeout, shell):
        source_dir = cwd / "src"
        python_paths = [env["PYTHONPATH"]]
        if source_dir.is_dir():
            python_paths.append(str(source_dir))
        python_paths.extend(dependency_dirs)
        env = {**env, "PYTHONPATH": os.pathsep.join(python_paths)}
        if image:
            isolated_command = [
                *apptainer,
                "--bind", f"{cwd.parent}:{cwd.parent}:rw",
                "--bind", f"{cwd}:/workspace:rw",
                "--pwd", str(cwd), image, *command,
            ]
            for name in ("HOME", "TMPDIR", "TEST_TMPDIR", "VIRTUAL_ENV", "PYTHONPATH", "PYTHONNOUSERSITE"):
                env[f"APPTAINERENV_{name}"] = env[name]
            env["APPTAINERENV_PREPEND_PATH"] = os.pathsep.join(
                (str(Path(env["VIRTUAL_ENV"]) / "bin"), str(Path(sys.base_prefix) / "bin"), "/opt/g4da-git/bin")
            )
            return execute(command=isolated_command, cwd=cwd, env=env, timeout=timeout, shell=False)

        isolated_command = [
            bwrap, "--unshare-all", "--die-with-parent", "--dev", "/dev", "--proc", "/proc",
            "--dir", "/tmp", *mounts,
            "--bind", str(cwd.parent), str(cwd.parent),
            "--symlink", str(cwd), "/workspace",
            "--chdir", str(cwd), "--", *command,
        ]
        return execute(command=isolated_command, cwd=cwd, env=env, timeout=timeout, shell=shell)

    task_subprocess.execute_subprocess_command = execute_isolated

    if reference_patch:
        verify_task = evaluate.verify_task

        async def verify_reference(docker, config, task, snapshot_path, **kwargs):
            if not task.patch:
                raise ValueError(f"Task {task.instance_id} has no reference patch.")
            kwargs["agent_patch"] = task.patch
            return await verify_task(docker, config, task, snapshot_path, **kwargs)

        evaluate.verify_task = verify_reference
        args.append("--skip-agent-patch")

    return cli.main([*args, "--sandbox", "subprocess"])


if __name__ == "__main__":
    sys.exit(main())
