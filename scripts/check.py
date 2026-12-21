#!/usr/bin/env python3
"""網站上線前檢查。用法：python3 scripts/check.py

錯誤（ERROR）要先修好才能 commit；警告（WARN）是已知問題或需要人判斷的事。
只用 Python 標準函式庫；有安裝 node 時，會順便檢查 JS 語法。
"""
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 其他網站（同一個 cwkuo99.github.io 來源：歷史站、課程站）已使用的前綴，本站不可使用
RESERVED_PREFIXES = ("hrv-", "hre-", "pc-")
# 已知的舊問題：只發警告，不擋 commit
LEGACY_KEYS = {"periodic_game_scores", "sciUltraS"}

errors, warns = [], []


def load_prefix_registry():
    """讀 CLAUDE.md 的 localStorage 前綴登記表，回傳 {前綴: 頁面說明}。"""
    path = ROOT / "CLAUDE.md"
    if not path.exists():
        return {}
    registry = {}
    row_pat = re.compile(r"^\s*\|\s*(`[^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$")
    for line in path.read_text(encoding="utf-8").splitlines():
        m = row_pat.match(line)
        if not m:
            continue
        for prefix in re.findall(r"`([^`]+)`", m.group(1)):
            registry[prefix.rstrip("…*")] = m.group(2)
    return registry


PREFIX_REGISTRY = load_prefix_registry()


def err(msg):
    errors.append(msg)


def warn(msg):
    warns.append(msg)


def html_files():
    return sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)


def rel(p):
    return p.relative_to(ROOT).as_posix()


# 1. 首頁連結與檔案是否一致
index = (ROOT / "index.html").read_text(encoding="utf-8")
links = set(re.findall(r'href="([^"#:]+\.html)"', index))
for link in sorted(links):
    if not (ROOT / link).exists():
        err(f"index.html 連到不存在的檔案：{link}")
for p in html_files():
    r = rel(p)
    if r != "index.html" and r not in links:
        warn(f"{r} 沒有出現在 index.html（孤兒頁面：要加卡片，還是刪除？）")

# 2. localStorage 鍵與前綴
# 靜態掃描可辨認字串常數、簡單字串前綴組合與 localStorage[...]。
# 經 helper function 傳遞或更複雜運算形成的 key，仍需人工核對。
def resolve_storage_key(expression, string_vars, seen=None):
    expression = expression.strip()
    seen = seen or set()
    tick = chr(96)
    template_open = chr(36) + "{"

    if expression.startswith(tick) and expression.endswith(tick):
        value = expression[1:-1]
        if template_open not in value:
            return value
        prefix = value.split(template_open, 1)[0]
        if prefix:
            return prefix + "*"
        if value.startswith(template_open):
            close = value.find("}", len(template_open))
            if close > len(template_open):
                name = value[len(template_open):close]
                base = resolve_storage_key(name, string_vars, seen)
                if base is not None:
                    suffix = value[close + 1:].split(template_open, 1)[0]
                    return base.rstrip("*") + suffix + "*"
        return None

    if len(expression) >= 2 and expression[0] in "'\"" and expression[-1] == expression[0]:
        return expression[1:-1]

    if re.fullmatch(r"[A-Za-z_$][\w$]*", expression):
        if expression in seen or expression not in string_vars:
            return None
        return resolve_storage_key(string_vars[expression], string_vars, seen | {expression})

    parts = re.split(r"\s*\+\s*", expression, maxsplit=1)
    if len(parts) == 2:
        left = resolve_storage_key(parts[0], string_vars, seen)
        right = resolve_storage_key(parts[1], string_vars, seen)
        if left is not None and left.endswith("*"):
            return left
        if left is not None and right is not None:
            return left + right
        if left is not None:
            return left + "*"
    return None


def storage_keys(text):
    string_vars = {}
    literal_decl_pat = re.compile(
        r"""\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(['"])(.*?)\2""",
        re.S,
    )
    for match in literal_decl_pat.finditer(text):
        # 保留引號，解析時才會被當成字串而不是變數名稱
        string_vars[match.group(1)] = match.group(2) + match.group(3) + match.group(2)

    tick = chr(96)
    template_decl_pat = re.compile(
        r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*" + tick + r"([^" + tick + r"]*)" + tick,
        re.S,
    )
    for match in template_decl_pat.finditer(text):
        string_vars[match.group(1)] = tick + match.group(2) + tick

    keys, unresolved = set(), set()
    call_pat = re.compile(
        r"""\blocalStorage\s*\.\s*(?:getItem|setItem|removeItem)\s*\(\s*([^,)\n]+)""",
        re.I,
    )
    bracket_pat = re.compile(r"""\blocalStorage\s*\[\s*([^]\n]+)\s*\]""", re.I)
    for pattern in (call_pat, bracket_pat):
        for match in pattern.finditer(text):
            key = resolve_storage_key(match.group(1), string_vars)
            if key:
                keys.add(key)
            else:
                unresolved.add(match.group(1).strip())
    return keys, unresolved


key_owner = defaultdict(set)
for p in html_files():
    text = p.read_text(encoding="utf-8")
    keys, unresolved = storage_keys(text)
    for key in keys:
        key_owner[key].add(rel(p))
    for expr in sorted(unresolved):
        warn(f"{rel(p)} 的 localStorage 鍵無法靜態解析：{expr!r}（請人工確認前綴）")
for key, files in sorted(key_owner.items()):
    if key.startswith(RESERVED_PREFIXES):
        err(f"localStorage 鍵 {key!r} 使用了歷史站的前綴（{', '.join(sorted(files))}）")
    if len(files) > 1:
        msg = f"localStorage 鍵 {key!r} 被多個頁面共用：{', '.join(sorted(files))}"
        (warn if key in LEGACY_KEYS else err)(msg)
    if not re.search(r"[-_]", key):
        msg = f"localStorage 鍵 {key!r} 沒有前綴（{', '.join(sorted(files))}）"
        (warn if key in LEGACY_KEYS else err)(msg)
    # 前綴要登記在 CLAUDE.md，而且登記的頁面要對得上
    if PREFIX_REGISTRY and key not in LEGACY_KEYS and not key.startswith(RESERVED_PREFIXES):
        matched = [pre for pre in PREFIX_REGISTRY if pre and key.startswith(pre)]
        if not matched:
            err(f"localStorage 鍵 {key!r} 的前綴沒有登記在 CLAUDE.md 前綴表（{', '.join(sorted(files))}）")
        else:
            owner = PREFIX_REGISTRY[max(matched, key=len)]
            owner_files = set(re.findall(r"[\w./-]+\.html", owner))
            for f in sorted(files):
                if f not in owner_files:
                    err(f"localStorage 鍵 {key!r} 在 {f} 使用，但 CLAUDE.md 登記的頁面是：{owner}")

# 3. 教師版不可上線
teacher_marker_pat = re.compile(
    # 只比對完整標記，避免 { teacher: ... } 或說明文字裡的「teacher:」誤判
    r"""teacher:(?:start|end)\b|(?:<!--|/\*)\s*student:|:student\s*(?:-->|\*/)"""
    r"""|id\s*=\s*["']teacher-mode["']|class\s*=\s*["'][^"']*\bteacher-note\b|st\.teacher\b""",
    re.I,
)
for p in html_files():
    text = p.read_text(encoding="utf-8")
    title = re.search(r"<title>([^<]*)", text)
    if title and "教師" in title.group(1):
        err(f"{rel(p)} 的標題含「教師」，教師版不能放上公開網站")
    marker = teacher_marker_pat.search(text)
    if marker:
        err(f"{rel(p)} 殘留教師版或學生版標記：{marker.group(0)!r}")

# 4. 手機基本要求與重複 id
for p in html_files():
    text = p.read_text(encoding="utf-8")
    if 'name="viewport"' not in text:
        err(f"{rel(p)} 缺少 viewport meta，手機會縮成桌面版")
    ids = re.findall(r'\sid="([^"{}$]+)"', text)
    dups = sorted({i for i in ids if ids.count(i) > 1})
    if dups:
        warn(f"{rel(p)} 有重複的 id：{', '.join(dups[:5])}")

# 5. JS 語法（需要 node；略過 type="text/babel" 的 JSX）
node = shutil.which("node")
script_pat = re.compile(r"<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>", re.S)
if node:
    for p in html_files():
        for i, (attrs, body) in enumerate(script_pat.findall(p.read_text(encoding="utf-8"))):
            if "babel" in attrs or "json" in attrs or not body.strip():
                continue
            ext = ".mjs" if 'type="module"' in attrs else ".js"
            with tempfile.NamedTemporaryFile("w", suffix=ext, delete=False, encoding="utf-8") as f:
                f.write(body)
            res = subprocess.run([node, "--check", f.name], capture_output=True, text=True)
            Path(f.name).unlink()
            if res.returncode:
                first = next((l for l in res.stderr.splitlines() if "Error" in l), res.stderr.strip()[:200])
                err(f"{rel(p)} 第 {i + 1} 個 <script> 語法錯誤：{first}")
else:
    warn("找不到 node，略過 JS 語法檢查")

for m in warns:
    print("WARN ", m)
for m in errors:
    print("ERROR", m)
print(f"\n{len(errors)} 個錯誤，{len(warns)} 個警告")
sys.exit(1 if errors else 0)
