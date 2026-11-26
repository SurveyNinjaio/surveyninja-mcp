#!/usr/bin/env python3
"""Checks the repository before a commit and in CI: skill headers, tools, manifests, stray secrets.

Run: python3 scripts/check.py. Python 3.11+, standard library only.
"""
import json
import re
import struct
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = "https://mcp.surveyninja.io/mcp/v1"
errors = []


def front_matter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None
    fm, key = {}, None
    for line in m.group(1).splitlines():
        km = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if km:
            key = km.group(1)
            fm[key] = km.group(2).strip()
        elif key and line.startswith("  "):
            fm[key] += " " + line.strip()
    return fm


known_tools = set(re.findall(r"^\| `([a-z0-9_]+)` \|", (ROOT / "docs/tools.md").read_text(encoding="utf-8"), re.M))
if len(known_tools) < 100:
    errors.append(f"docs/tools.md lists only {len(known_tools)} tools")

skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
for d in skills:
    skill = d / "SKILL.md"
    if not skill.exists():
        errors.append(f"skills/{d.name}: no SKILL.md")
        continue
    fm = front_matter(skill.read_text(encoding="utf-8"))
    if fm is None:
        errors.append(f"skills/{d.name}: no front matter")
        continue
    extra = set(fm) - {"name", "description"}
    if extra:
        errors.append(f"skills/{d.name}: extra keys in front matter: {', '.join(sorted(extra))}")
    name, desc = fm.get("name", ""), fm.get("description", "")
    if not re.fullmatch(r'"[^"\\]+"', desc):
        errors.append(f"skills/{d.name}: the description must be in double quotes, with no \" or \\ inside")
    desc = desc.strip('"')
    if name != d.name:
        errors.append(f"skills/{d.name}: name {name!r} differs from the folder")
    if not re.fullmatch(r"surveyninja-[a-z0-9-]{1,52}", name):
        errors.append(f"skills/{d.name}: the name must be surveyninja- plus lowercase letters, digits and hyphens")
    if not 40 <= len(desc) <= 1024:
        errors.append(f"skills/{d.name}: the description must be 40 to 1024 characters, it is {len(desc)}")
    if not (d / "README.md").exists():
        errors.append(f"skills/{d.name}: no README.md, run scripts/sync.py")
    if (d / "skill.json").exists():
        errors.append(f"skills/{d.name}: skill.json belongs to the site, run scripts/sync.py")
    yaml = d / "agents/openai.yaml"
    if yaml.exists():
        for tool in re.findall(r'value:\s*"([a-z0-9_]+)"', yaml.read_text(encoding="utf-8")):
            if tool not in known_tools:
                errors.append(f"skills/{d.name}: tool {tool} is not in docs/tools.md")

if len(skills) < 1:
    errors.append("skills/ is empty, run scripts/sync.py")

for f in [ROOT / ".claude-plugin/marketplace.json", ROOT / "plugin/.claude-plugin/plugin.json", ROOT / "server.json",
          ROOT / "gemini-extension.json", ROOT / "mcp_config.json", *sorted((ROOT / "clients").glob("*.json"))]:
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except Exception as e:
        errors.append(f"{f.relative_to(ROOT)}: {e}")
        continue
    if SERVER not in json.dumps(data) and f.name != "marketplace.json":
        errors.append(f"{f.relative_to(ROOT)}: no {SERVER}")

try:
    tomllib.loads((ROOT / "clients/codex.toml").read_text(encoding="utf-8"))
except Exception as e:
    errors.append(f"clients/codex.toml: {e}")

versions = set()
for p in ("plugin/.claude-plugin/plugin.json", ".antigravity-plugin/plugin.json", "gemini-extension.json", "server.json"):
    try:
        versions.add(json.loads((ROOT / p).read_text(encoding="utf-8"))["version"])
    except Exception:
        pass  # a missing or broken manifest is reported above
if len(versions) > 1:
    errors.append(f"the plugin manifests, gemini-extension.json and server.json have different versions: {sorted(versions)}")

# The Antigravity plugin is the repository root: its manifest, mcp_config.json, skills/ and the logo.
# The Marketplace lists a plugin only with these manifest fields and a bundled square logo.
try:
    ag = json.loads((ROOT / ".antigravity-plugin/plugin.json").read_text(encoding="utf-8"))
except Exception as e:
    ag = {}
    errors.append(f".antigravity-plugin/plugin.json: {e}")
missing = [k for k in ("name", "displayName", "description", "version", "logo", "suggestedPrompts", "author") if not ag.get(k)]
if ag and missing:
    errors.append(f".antigravity-plugin/plugin.json: the Marketplace needs {', '.join(missing)}")
if ag and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(ag.get("name", ""))):
    errors.append(".antigravity-plugin/plugin.json: the name must be lowercase kebab-case")
if len(ag.get("suggestedPrompts") or []) > 3:
    errors.append(".antigravity-plugin/plugin.json: at most 3 suggestedPrompts")
logo_path = ag.get("logo") if isinstance(ag.get("logo"), str) else ""
logo = (ROOT / logo_path).resolve() if logo_path else None
inside = logo is not None and logo.is_relative_to(ROOT) and logo.is_file()
logo_data = logo.read_bytes() if inside else b""
if ag.get("logo") and (logo_data[:8] != b"\x89PNG\r\n\x1a\n" or len(logo_data) < 24):
    errors.append(f".antigravity-plugin/plugin.json: the logo {ag['logo']} must be a PNG inside the repository")
elif logo_data:
    w, h = struct.unpack(">II", logo_data[16:24])
    if w != h or w < 128:
        errors.append(f"{ag['logo']}: the Marketplace needs a square logo of 128 px or more, it is {w}x{h}")
if not (ROOT / ".antigravity-plugin/README.md").is_file():
    errors.append(".antigravity-plugin/README.md: the Marketplace shows it on the plugin page")

# The plugin folder is what Claude Code installs and what the plugin directory reviews: only what the plugin needs.
PLUGIN = ROOT / "plugin"
if not (PLUGIN / ".claude-plugin/plugin.json").is_file() or not (PLUGIN / "skills").is_dir():
    errors.append("plugin/ needs .claude-plugin/plugin.json and skills/, run scripts/sync.py")
extra = sorted(p.name for p in PLUGIN.iterdir() if p.name not in {".claude-plugin", "skills", "README.md", "LICENSE"}) if PLUGIN.is_dir() else []
if extra:
    errors.append(f"plugin/ holds files the plugin does not need: {', '.join(extra)}")
if (ROOT / ".claude-plugin/plugin.json").exists():
    errors.append(".claude-plugin/plugin.json: the plugin manifest belongs in plugin/.claude-plugin/")
try:
    sources = [p.get("source") for p in json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["plugins"]]
except Exception:
    sources = []
if sources != ["./plugin"]:
    errors.append(f".claude-plugin/marketplace.json: the plugin source must be ./plugin, it is {sources}")
readme_words = len(re.sub(r"```.*?```", "", (PLUGIN / "README.md").read_text(encoding="utf-8") if (PLUGIN / "README.md").exists() else "", flags=re.S).split())
if readme_words < 40:
    errors.append(f"plugin/README.md: the plugin directory needs at least 40 words outside code blocks, it has {readme_words}")
if not (PLUGIN / "LICENSE").exists() or (PLUGIN / "LICENSE").read_bytes() != (ROOT / "LICENSE").read_bytes():
    errors.append("plugin/LICENSE differs from LICENSE, run scripts/sync.py")
# The directory takes the listing icon from this file once, when the plugin is first saved or submitted
icon = PLUGIN / ".claude-plugin/icon.png"
icon_data = icon.read_bytes() if icon.is_file() else b""
if icon_data[:8] != b"\x89PNG\r\n\x1a\n":
    errors.append("plugin/.claude-plugin/icon.png: the plugin directory needs a PNG icon")
else:
    w, h = struct.unpack(">II", icon_data[16:24])
    if w != h or not 512 <= w <= 2048 or len(icon_data) >= 2 * 1024 * 1024:
        errors.append(f"plugin/.claude-plugin/icon.png: needs a square PNG of 512 to 2048 px under 2 MB, it is {w}x{h}, "
                      f"{len(icon_data) // 1024} KB")
# The plugin's copy of the skills is the skills/ folder without the per-skill READMEs
def skill_files(base):
    return {p.relative_to(base).as_posix(): p.read_bytes() for p in base.rglob("*")
            if p.is_file() and p.parent != base and p.name != "README.md"}
if skill_files(ROOT / "skills") != skill_files(PLUGIN / "skills"):
    errors.append("plugin/skills differs from skills/, run scripts/sync.py")

for f in sorted(ROOT.rglob("*")):
    if not f.is_file() or ".git" in f.parts or f.suffix not in {".md", ".json", ".toml", ".yaml", ".yml", ".py"}:
        continue
    text = f.read_text(encoding="utf-8")
    if re.search(r"[\u0400-\u04FF]", text):
        errors.append(f"{f.relative_to(ROOT)}: has Cyrillic text")
    if re.search(r"(?<![A-Z_])(sk|pk)_live_|Bearer [0-9]+\|[A-Za-z0-9]{20,}", text):
        errors.append(f"{f.relative_to(ROOT)}: looks like a real key")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
for region in ("badges", "glance", "skills"):
    m = re.search(r"<!-- generated:" + region + r" -->\n(.*?)<!-- /generated:" + region + r" -->", readme, re.S)
    if not m or not m.group(1).strip():
        errors.append(f"README.md: the generated:{region} region is empty, run scripts/sync.py")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"ok: {len(skills)} skills, {len(known_tools)} tools, manifests read")
