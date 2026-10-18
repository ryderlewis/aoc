"""Run isolated AoC projects and create only blank scaffolding (stdlib only)."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = ("python", "go", "rust", "c")


def read_manifest(root=ROOT):
    data = json.loads((root / "solutions.json").read_text())
    if data.get("version") != 1:
        raise ValueError("Unsupported solutions.json version")
    return data


def write_manifest(data, root=ROOT):
    data["projects"].sort(key=lambda p: (p["lang"], p["year"]))
    (root / "solutions.json").write_text(json.dumps(data, indent=2) + "\n")


def projects_for(args, root=ROOT):
    return [p for p in read_manifest(root)["projects"]
            if (not args.lang or p["lang"] == args.lang)
            and (not args.year or p["year"] == args.year)]


def entries(project):
    days = set(project["days"]) | set(project.get("skipped", {}))
    for day in sorted(days):
        for part in project["days"].get(day, []):
            yield int(day), str(part), None
        for part, reason in project.get("skipped", {}).get(day, {}).items():
            yield int(day), str(part), reason


def entry_id(project, day, part):
    return f"{project['lang']}/{project['year']}/{day:02}/{part}"


def select_input(project, day, custom, root=ROOT):
    directory = root / project["path"]
    path = Path(custom) if custom else Path(f"data/day{day:02}")
    return path.resolve() if path.is_absolute() else (directory / path).resolve()


def uv_executable(root=ROOT):
    found = shutil.which("uv")
    if found:
        return found
    local = root / ".tools/bin/uv"
    if not local.exists():
        subprocess.run([sys.executable, "-m", "venv", str(root / ".tools")], check=True)
        subprocess.run([str(root / ".tools/bin/python"), "-m", "pip", "install", "uv"], check=True)
    return str(local)


def python_executable(project, install=False, root=ROOT):
    version = project["python"]
    found = shutil.which(f"python{version}")
    if found:
        return found
    if not install:
        raise ValueError(f"Python {version} is unavailable; run ./aoc setup")
    uv = uv_executable(root)
    subprocess.run([uv, "python", "install", version], check=True)
    return subprocess.check_output([uv, "python", "find", version], text=True).strip()


def setup_project(project, root=ROOT):
    directory = root / project["path"]
    if project["lang"] != "python":
        tool = {"go": "go", "rust": "cargo", "c": "cc"}[project["lang"]]
        if not shutil.which(tool):
            raise ValueError(f"Install {tool} before running {project['path']}")
        print(f"Ready: {project['path']} ({tool})", flush=True)
        return
    env = directory / ".venv"
    if not (env / "bin/python").exists():
        interpreter = python_executable(project, install=True, root=root)
        subprocess.run([interpreter, "-m", "venv", str(env)], check=True)
    interpreter = str(env / "bin/python")
    actual = subprocess.check_output([interpreter, "-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"], text=True).strip()
    if actual != project["python"]:
        raise ValueError(f"{env} uses {actual}; expected {project['python']}. Recreate this environment.")
    lock = directory / "requirements.lock"
    requirements = lock if lock.exists() else directory / "requirements.txt"
    if requirements.exists() and requirements.read_text().strip():
        subprocess.run([interpreter, "-m", "pip", "install", "--disable-pip-version-check", "-r", str(requirements)], check=True)
    if not lock.exists():
        lock.write_text(subprocess.check_output([interpreter, "-m", "pip", "freeze"], text=True))
    print(f"Ready: {project['path']} (Python {actual})", flush=True)


def command_context(project, day, part, custom_input=None, root=ROOT):
    if part == "native" and custom_input is not None:
        raise ValueError("This native entry point has fixed embedded input; --input is unsupported")
    context = {"repo": str(root), "project": str(root / project["path"]),
               "day": str(day), "day02": f"{day:02}", "part": str(part),
               "build": str(root / ".build")}
    if part != "native":
        path = select_input(project, day, custom_input, root)
        if not path.is_file():
            raise ValueError(f"Input file does not exist: {path}")
        context["input"] = str(path)
    if project["lang"] == "python":
        interpreter = root / project["path"] / ".venv/bin/python"
        if not interpreter.exists():
            raise ValueError(f"Run ./aoc setup --lang python --year {project['year']} first")
        context["python"] = str(interpreter)
    return context


def expand(command, context):
    return [word.format_map(context) for word in command]


def execute(command, cwd, stdout, stderr, timeout):
    """Log without buffering solution output in memory; kill the whole process group."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1"}
    with stdout.open("wb") as out, stderr.open("wb") as err:
        process = subprocess.Popen(command, cwd=cwd, stdout=out, stderr=err,
                                   env=env, start_new_session=True)
        try:
            code = process.wait(timeout=timeout or None)
            return ("ok" if code == 0 else "failed"), code
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            return "timeout", process.returncode
        except BaseException:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            raise


def run_entry(project, day, part, reason, logs, timeout=0, custom_input=None, root=ROOT):
    ident = entry_id(project, day, part)
    result = {"id": ident, "status": "skipped" if reason else "pending", "reason": reason}
    if reason:
        return result
    start = time.monotonic()
    stem = ident.replace("/", "-")
    stdout, stderr = logs / (stem + ".stdout"), logs / (stem + ".stderr")
    result.update(stdout=str(stdout.relative_to(root)), stderr=str(stderr.relative_to(root)))
    try:
        context = command_context(project, day, part, custom_input, root)
        cwd = root / project["path"]
        if project.get("build"):
            (root / ".build" / project["lang"] / str(project["year"])).mkdir(parents=True, exist_ok=True)
            build_stdout, build_stderr = logs / (stem + ".build.stdout"), logs / (stem + ".build.stderr")
            build_command = expand(project["build"], context)
            status, code = execute(build_command, cwd, build_stdout, build_stderr, 60)
            result.update(build_command=build_command, build_stdout=str(build_stdout.relative_to(root)),
                          build_stderr=str(build_stderr.relative_to(root)))
            if status != "ok":
                result.update(status=status, exit_code=code, reason="Build failed or exceeded 60 seconds")
                return result
        command = expand(project["command"], context)
        result["command"] = command
        status, code = execute(command, cwd, stdout, stderr, timeout)
        result.update(status=status, exit_code=code)
    except (OSError, ValueError, KeyError) as exc:
        result.update(status="failed", reason=str(exc))
        stderr.write_text(str(exc) + "\n")
    finally:
        result["seconds"] = round(time.monotonic() - start, 3)
    return result


def run_selected(args, root=ROOT):
    selected = []
    for project in projects_for(args, root):
        for day, part, reason in entries(project):
            if args.command == "run" and day != args.day:
                continue
            if args.part and part != args.part:
                continue
            selected.append((project, day, part, reason))
    if not selected:
        raise ValueError("No matching entries. Use ./aoc list; fixed native entries do not accept --part.")
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
    logs = root / "reports" / stamp
    logs.mkdir(parents=True)
    results = []
    try:
        for project, day, part, reason in selected:
            ident = entry_id(project, day, part)
            print(f"Running {ident} ..." if not reason else f"Skipping {ident}: {reason}", flush=True)
            result = run_entry(project, day, part, reason, logs, args.timeout,
                               getattr(args, "input", None), root)
            results.append(result)
            if not reason:
                print(f"{result['status']:7} {ident} ({result['seconds']:.3f}s)" +
                      (f" — {result['reason']}" if result.get("reason") else ""), flush=True)
            if args.command == "run":
                for key, stream in (("stdout", sys.stdout), ("stderr", sys.stderr), ("build_stderr", sys.stderr)):
                    path = root / result[key] if key in result else None
                    if path and path.exists():
                        with path.open(errors="replace") as file:
                            shutil.copyfileobj(file, stream)
    except KeyboardInterrupt:
        print("Interrupted; completed entries are saved in the report.", file=sys.stderr)
        return 130
    finally:
        (logs / "report.json").write_text(json.dumps({"created_utc": stamp, "results": results}, indent=2) + "\n")
        print(f"Report: {logs / 'report.json'}", flush=True)
    counts = {status: sum(r["status"] == status for r in results) for status in ("ok", "failed", "timeout", "skipped")}
    print(", ".join(f"{count} {status}" for status, count in counts.items()))
    return int(bool(counts["failed"] or counts["timeout"]))


def workspace_for_year(year, root=ROOT):
    projects = [p for p in read_manifest(root)["projects"] if p["year"] == year]
    folders = [{"name": f"{p['lang']} {year}", "path": "../" + p["path"]} for p in projects]
    path = root / "workspaces" / f"{year}.code-workspace"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({"folders": folders, "settings": {"editor.formatOnSave": False}}, indent=2) + "\n")
    all_projects = read_manifest(root)["projects"]
    (root / "workspaces/all.code-workspace").write_text(json.dumps({
        "folders": [{"name": p["path"], "path": "../" + p["path"]} for p in all_projects],
        "settings": {"editor.formatOnSave": False}}, indent=2) + "\n")


def editor_files(project, root=ROOT):
    directory = root / project["path"] / ".vscode"
    directory.mkdir(parents=True, exist_ok=True)
    lang, year = project["lang"], project["year"]
    recommended = {"python": ["ms-python.python", "ms-python.debugpy"],
                   "go": ["golang.go"], "rust": ["rust-lang.rust-analyzer"],
                   "c": ["ms-vscode.cpptools"]}[lang]
    settings = {"editor.formatOnSave": False, "editor.formatOnPaste": False,
                "editor.codeActionsOnSave": {"source.fixAll": "never", "source.organizeImports": "never"}}
    if lang == "python":
        settings["python.defaultInterpreterPath"] = "${workspaceFolder}/.venv/bin/python"
    (directory / "settings.json").write_text(json.dumps(settings, indent=2) + "\n")
    (directory / "extensions.json").write_text(json.dumps({"recommendations": recommended}, indent=2) + "\n")
    relative_runner = "../../aoc"
    task_args = ["run", str(year), "${input:day}", "--lang", lang]
    inputs = [{"id": "day", "type": "promptString", "description": "AoC day", "default": next(iter(project["days"]), "1")}]
    fixed = project.get("fixed", False)
    if not fixed:
        task_args += ["--part", "${input:part}", "--input", "${input:input}"]
        inputs += [{"id": "part", "type": "pickString", "description": "Part", "options": ["1", "2"], "default": "1"},
                   {"id": "input", "type": "promptString", "description": "Input path relative to this year (match the selected day)", "default": "data/day01"}]
    tasks = {"version": "2.0.0", "tasks": [
        {"label": "AoC: setup year", "type": "process", "command": "${workspaceFolder}/" + relative_runner,
         "args": ["setup", "--lang", lang, "--year", str(year)], "options": {"cwd": "${workspaceFolder}"}, "problemMatcher": []},
        {"label": "AoC: run day", "type": "process", "command": "${workspaceFolder}/" + relative_runner,
         "args": task_args, "options": {"cwd": "${workspaceFolder}"}, "problemMatcher": []}], "inputs": inputs}
    if project.get("build"):
        # Root runner builds before executing; this task builds without running the puzzle.
        tasks["tasks"].append({"label": "AoC: build day", "type": "process", "command": "${workspaceFolder}/" + relative_runner,
                               "args": ["build", str(year), "${input:day}", "--lang", lang],
                               "options": {"cwd": "${workspaceFolder}"}, "problemMatcher": []})
    elif lang in ("go", "rust"):
        tasks["tasks"].append({"label": "AoC: build year", "type": "process", "command": "go" if lang == "go" else "cargo",
                               "args": ["build", "./..."] if lang == "go" else ["build", "--bins"],
                               "options": {"cwd": "${workspaceFolder}"}, "problemMatcher": []})
    (directory / "tasks.json").write_text(json.dumps(tasks, indent=2) + "\n")
    if lang == "python":
        launch = {"version": "0.2.0", "configurations": [{"name": "AoC: debug day", "type": "debugpy", "request": "launch",
                  "program": "${workspaceFolder}/main.py", "cwd": "${workspaceFolder}",
                  "python": "${workspaceFolder}/.venv/bin/python", "console": "integratedTerminal",
                  "args": ["${input:day}", "${input:part}", "${input:input}"]}], "inputs": inputs}
        (directory / "launch.json").write_text(json.dumps(launch, indent=2) + "\n")


def scaffold_year(args, root=ROOT):
    data = read_manifest(root)
    directory = root / args.lang / str(args.year)
    if directory.exists() or any(p["lang"] == args.lang and p["year"] == args.year for p in data["projects"]):
        raise ValueError(f"Refusing to overwrite existing year: {directory}")
    project = {"lang": args.lang, "year": args.year, "path": f"{args.lang}/{args.year}", "days": {}, "skipped": {}, "scaffold": True}
    if args.lang == "python":
        project.update(python="3.14", command=["{python}", "-u", "-B", "main.py", "{day}", "{part}", "{input}"])
    elif args.lang == "go":
        project["command"] = ["go", "run", "./day{day02}", "{part}", "{input}"]
    elif args.lang == "rust":
        project["command"] = ["cargo", "run", "--quiet", "--bin", "day{day02}", "--", "{part}", "{input}"]
    else:
        project.update(build=["cc", "day{day02}/main.c", "-o", "{build}/c/" + str(args.year) + "/day{day02}"],
                       command=["{build}/c/" + str(args.year) + "/day{day02}", "{part}", "{input}"])
    source = root / "templates" / args.lang / "year"
    for path in source.rglob("*"):
        if path.is_file():
            target = directory / path.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(path.read_text().replace("@YEAR@", str(args.year)))
    (directory / "data").mkdir(parents=True, exist_ok=True)
    (directory / "data/.gitkeep").touch()
    data["projects"].append(project)
    write_manifest(data, root)
    editor_files(project, root)
    workspace_for_year(args.year, root)
    print(f"Created blank {project['path']}; add a day with ./aoc new-day {args.year} 1 --lang {args.lang}")


def scaffold_day(args, root=ROOT):
    data = read_manifest(root)
    matches = [p for p in data["projects"] if p["lang"] == args.lang and p["year"] == args.year]
    if not matches:
        raise ValueError("Create the year first with ./aoc new-year")
    project = matches[0]
    if not project.get("scaffold"):
        raise ValueError("Imported years already contain their original day files; add to those by hand")
    day = f"{args.day:02}"
    paths = {"python": f"days/day{day}.py", "go": f"day{day}/main.go",
             "rust": f"src/bin/day{day}.rs", "c": f"day{day}/main.c"}
    extensions = {"python": "py", "go": "go", "rust": "rs", "c": "c"}
    target = root / project["path"] / paths[args.lang]
    input_path = root / project["path"] / f"data/day{day}"
    if target.exists() or input_path.exists() or day in project["days"] or day in project["skipped"]:
        raise ValueError(f"Refusing to overwrite day {day}")
    text = (root / "templates" / args.lang / ("day." + extensions[args.lang])).read_text()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text.replace("@DAY@", day).replace("@YEAR@", str(args.year)))
    input_path.parent.mkdir(parents=True, exist_ok=True)
    input_path.touch()
    project["skipped"][day] = {"1": "Unimplemented placeholder", "2": "Unimplemented placeholder"}
    write_manifest(data, root)
    print(f"Created {target}; write it by hand, then use ./aoc enable {args.year} {args.day} --lang {args.lang} --part 1")


def enable_part(args, root=ROOT):
    data = read_manifest(root)
    project = next((p for p in data["projects"] if p["lang"] == args.lang and p["year"] == args.year), None)
    day = f"{args.day:02}"
    if project is None or args.part not in project.get("skipped", {}).get(day, {}):
        raise ValueError("No matching skipped part to enable")
    project["skipped"][day].pop(args.part)
    if not project["skipped"][day]:
        del project["skipped"][day]
    project["days"].setdefault(day, []).append(int(args.part))
    project["days"][day].sort()
    write_manifest(data, root)
    print("Enabled in the run catalog. This does not certify the answer.")


def verify(root=ROOT):
    data = json.loads((root / "docs/migration/files.json").read_text())
    errors = []
    for file in data["preserved"]:
        path = root / file["destination"]
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != file["sha256"]:
            errors.append(file["destination"])
    for source in json.loads((root / "docs/migration/sources.json").read_text()):
        present = subprocess.run(["git", "cat-file", "-e", source["imported_head"] + "^{commit}"], cwd=root, capture_output=True)
        if present.returncode:
            errors.append("Missing imported history: " + source["source"])
    if errors:
        print("Preservation differences:\n" + "\n".join(errors), file=sys.stderr)
        return 1
    print(f"Verified {len(data['preserved'])} imported files and all 9 imported history tips")
    return 0


def build_day(args, root=ROOT):
    matches = projects_for(args, root)
    if len(matches) != 1 or not matches[0].get("build"):
        raise ValueError("This project has no separate build command; use its native build task")
    project = matches[0]
    if f"{args.day:02}" not in project["days"] and f"{args.day:02}" not in project.get("skipped", {}):
        raise ValueError("Unknown day")
    context = {"repo": str(root), "project": str(root / project["path"]), "day": str(args.day),
               "day02": f"{args.day:02}", "build": str(root / ".build")}
    (root / ".build" / project["lang"] / str(project["year"])).mkdir(parents=True, exist_ok=True)
    subprocess.run(expand(project["build"], context), cwd=root / project["path"], check=True, timeout=60)
    return 0


def year(value):
    number = int(value)
    if not 2015 <= number <= 9999:
        raise argparse.ArgumentTypeError("Year must be 2015..9999")
    return number


def day(value):
    number = int(value)
    if not 1 <= number <= 25:
        raise argparse.ArgumentTypeError("Day must be 1..25")
    return number


def nonnegative(value):
    number = float(value)
    if number < 0 or not number < float("inf"):
        raise argparse.ArgumentTypeError("Timeout must be finite and nonnegative (0 = unlimited)")
    return number


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("list", "setup", "all"):
        item = sub.add_parser(command)
        item.add_argument("--lang", choices=LANGUAGES)
        item.add_argument("--year", type=year)
        if command == "all":
            item.add_argument("--timeout", type=nonnegative, default=120)
            item.add_argument("--part", choices=("1", "2"))
    for command in ("run", "new-day", "enable", "build"):
        item = sub.add_parser(command)
        item.add_argument("year", type=year)
        item.add_argument("day", type=day)
        item.add_argument("--lang", choices=LANGUAGES, required=True)
        if command == "run":
            item.add_argument("--part", choices=("1", "2"))
            item.add_argument("--input")
            item.add_argument("--timeout", type=nonnegative, default=0)
        if command == "enable":
            item.add_argument("--part", choices=("1", "2"), required=True)
    item = sub.add_parser("new-year")
    item.add_argument("year", type=year)
    item.add_argument("--lang", choices=LANGUAGES, required=True)
    sub.add_parser("verify")
    args = parser.parse_args(argv)
    try:
        if args.command == "verify":
            return verify(root)
        if args.command == "new-year":
            scaffold_year(args, root)
        elif args.command == "new-day":
            scaffold_day(args, root)
        elif args.command == "enable":
            enable_part(args, root)
        elif args.command == "build":
            return build_day(args, root)
        elif args.command in ("run", "all"):
            return run_selected(args, root)
        else:
            projects = projects_for(args, root)
            if not projects:
                raise ValueError("No matching projects")
            for project in projects:
                if args.command == "setup":
                    setup_project(project, root)
                else:
                    ready = [f"{d:02}/{p}" for d, p, why in entries(project) if not why]
                    skipped = sum(bool(why) for _, _, why in entries(project))
                    print(f"{project['path']}: {', '.join(ready) or 'no runnable parts'}; {skipped} skipped")
        return 0
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"aoc: {exc}", file=sys.stderr)
        return 1
