#!/usr/bin/env python3

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace

def run_command(command, *, cwd=None, log_dir=None, log_name=None, check=False):
    start_time = datetime.now()

    stdout_file = None
    stderr_file = None

    if log_dir:
        stdout_path = log_dir / "stdout.log"
        stderr_path = log_dir / "stderr.log"
        if log_name:
            stdout_path = log_dir / f"{log_name}.stdout.log"
            stderr_path = log_dir / f"{log_name}.stderr.log"
        stdout = stdout_file = stdout_path.open("a", encoding="utf-8")
        stderr = stderr_file = stderr_path.open("a", encoding="utf-8")
    else:
        stdout = subprocess.PIPE
        stderr = subprocess.PIPE

    try:
        process = subprocess.run(
            command,
            cwd=cwd,
            stdout=stdout,
            stderr=stderr,
            text=True,
            check=check,
        )
        if stdout_file:
            stdout_file.write(f"\n[exit code: {process.returncode}]\n")
    finally:
        end_time = datetime.now()
        delta = end_time - start_time

        if stdout_file:
            stdout_file.write(f"[delta time: {delta}]\n\n")
            stdout_file.close()
        if stderr_file:
            stderr_file.close()

    return process

def get_git_info(repository_dir):
    commit_hash_run = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repository_dir, capture_output=True, text=True)
    branch_run = subprocess.run(["git", "branch", "--show-current"], cwd=repository_dir, capture_output=True, text=True)
    dirty_run = subprocess.run(["git", "describe", "--always", "--dirty"], cwd=repository_dir, capture_output=True, text=True)

    return SimpleNamespace(
        commit=commit_hash_run.stdout.strip(),
        branch=branch_run.stdout.strip(),
        dirty="dirty" in dirty_run.stdout.strip()
    )

def get_cache(repo_name):
    cache_dir = os.environ.get("XDG_CACHE_HOME")
    if not cache_dir:
        cache_dir = Path.home() / ".cache"
    else:
        cache_dir = Path(cache_dir)

    return cache_dir / "arkanjo" / repo_name

def run_process(url, workdir, repo_name, log_dir):
    repository_dir = workdir / repo_name

    log_dir_repo = log_dir / repo_name
    log_dir_repo.mkdir(parents=True, exist_ok=True)

    start_time = datetime.now()

    if not repository_dir.is_dir():
        try:
            run_command(["git", "clone", "--progress", "--depth", "1", url, repository_dir], check=True, log_dir=log_dir_repo)
        except subprocess.CalledProcessError as e:
            print(f"An error occurred while cloning: {e}")
            sys.exit(2)

    process_preprocessor = run_command([
        "arkanjo", "preprocessor", "build",
        "--verbose",
        "--minimum-lines", "3",
        "-S100.0",
        "--path", workdir / repo_name,
        "--method", "ast",
        "--no-color",
        "--name", repo_name
    ], log_dir=log_dir_repo)

    run_command([
        "arkanjo", "explorer",
        "--sort",
        "--limiter", "10",
        "-S100.0",
        "--no-color",
        "--name", repo_name
    ], log_dir=log_dir_repo)

    run_command([
        "arkanjo", "duplication",
        "--no-color",
        "--name", repo_name
    ], log_dir=log_dir_repo)

    end_time = datetime.now()
    delta = end_time - start_time

    git_info = get_git_info(repository_dir)

    metadata = {
        "repository": url,
        "commit": git_info.commit,
        "branch": git_info.branch,
        "dirty": git_info.dirty,
        "exit_code": process_preprocessor.returncode,
        "started_at": str(start_time),
        "finished_at": str(end_time),
        "duration": delta.total_seconds()
    }

    with open(log_dir_repo / "metadata.json", "w", encoding="utf-8") as arquivo:
        json.dump(metadata, arquivo, indent=4, ensure_ascii=False)

    cache_dir = get_cache(repo_name)

    if cache_dir.is_dir():
        zip_file_path = shutil.make_archive("cache", "zip", cache_dir)
        shutil.move(zip_file_path, log_dir_repo)

    run_command(["arkanjo", "preprocessor", "clean", "--name", repo_name])

    return process_preprocessor.returncode, delta

def get_repositories_urls(repositories_file):
    repositories_urls = []

    with open(repositories_file, "r", encoding="utf-8") as file:
        for line in file:
            clean_line = line.strip()
            if clean_line.startswith("#") or not clean_line:
                continue
            repositories_urls.append(clean_line)

    return repositories_urls

def main__run(args: argparse.Namespace, parser):
    config = SimpleNamespace(
        repositories=Path(args.repositories),
        workdir=Path("repositories")
    )
    config.workdir.mkdir(parents=True, exist_ok=True)

    if not config.repositories.is_file():
        print(f"Error: The file '{config.repositories}' was not found.", file=sys.stderr)
        sys.exit(2)

    repositories_urls = get_repositories_urls(config.repositories)

    log_dir = config.workdir / str(datetime.now().strftime("%Y-%m-%d_%H-%M"))

    success_counter = 0
    for url in repositories_urls:
        repo_name = url.rsplit("/", 1)[-1].split(".")[0]

        return_code, delta = run_process(url, config.workdir, repo_name, log_dir)

        if return_code == 0:
            detail = "SUCCESS"
            success_counter += 1
        else:
            detail = "FAILED"
        print(f"{detail:<10} {repo_name:<10} {str(delta):>10}")

    print("")
    print(f"Total: {len(repositories_urls)}")
    print(f"Success: {success_counter}")
    print(f"Failed: {len(repositories_urls) - success_counter}")

    return len(repositories_urls) == success_counter
