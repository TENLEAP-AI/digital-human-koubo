"""Need -> existing open-source project -> licence -> room to commercialise."""
import datetime as dt

from . import sources
from .http import SourceError

LICENSE_CLASS = {
    "permissive": {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "Unlicense", "0BSD",
                   "CC0-1.0", "Zlib", "BSL-1.0", "MIT-0", "PostgreSQL"},
    "weak_copyleft": {"MPL-2.0", "LGPL-2.1", "LGPL-3.0", "EPL-1.0", "EPL-2.0", "CDDL-1.0"},
    "copyleft": {"GPL-2.0", "GPL-3.0", "CC-BY-SA-4.0", "EUPL-1.2", "OSL-3.0"},
    "network_copyleft": {"AGPL-3.0", "SSPL-1.0"},
    "restricted": {"BUSL-1.1", "Elastic-2.0", "CC-BY-NC-4.0", "CC-BY-NC-SA-4.0", "CC-BY-NC-ND-4.0",
                   "CC-BY-ND-4.0"},
}
HINTS = {
    "permissive": "可 fork、改造、闭源商用；差异化要靠托管、集成、体验或支持，代码本身不是壁垒。",
    "weak_copyleft": "可商用；改动到该项目自身文件时需开源这些文件，作为依赖调用通常不影响你的代码。",
    "copyleft": "分发衍生作品必须同样开源；做成不分发代码的托管服务通常可行，嵌入闭源产品不行。",
    "network_copyleft": "作为未修改的独立服务调用通常可行；修改后对外提供网络服务就要公开源码，或向作者买商业授权。",
    "restricted": "许可证限制商用或竞争性托管，只能参考思路，或联系作者谈授权。",
    "none": "没有许可证 = 作者保留所有权利，只能阅读思路后自己重写。",
    "unknown": "GitHub 没识别出许可证，需人工读 LICENSE 文件（可用 licensee 或 scancode）。",
}


def classify_license(spdx):
    if not spdx:
        return "none"
    base = spdx.replace("-only", "").replace("-or-later", "")
    for cls, ids in LICENSE_CLASS.items():
        if base in ids:
            return cls
    return "unknown"


def activity(pushed_at, archived=False, today=None):
    if archived:
        return "archived"
    if not pushed_at:
        return "unknown"
    today = today or dt.datetime.now(dt.timezone.utc)
    days = (today - dt.datetime.strptime(pushed_at[:10], "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)).days
    return "active" if days <= 90 else "slowing" if days <= 270 else "stale"


def assess(repo, today=None):
    cls = classify_license(repo.get("license"))
    act = activity(repo.get("pushed_at"), repo.get("archived"), today)
    notes = [HINTS[cls]]
    if act in ("stale", "archived"):
        notes.append("项目已停更：需求可能仍在而供给空缺，也可能是需求本身消失，要回到证据里核对。")
    if repo.get("stars", 0) >= 1000 and act == "active" and cls in ("permissive", "weak_copyleft"):
        notes.append("成熟且活跃：自建意义不大，机会在托管版、垂直场景封装或迁移工具。")
    if repo.get("open_issues", 0) >= 200:
        notes.append("未关闭 issue 很多：值得读高赞 issue，找维护者没满足的需求。")
    return repo | {"license_class": cls, "activity": act, "commercial_use": cls in ("permissive", "weak_copyleft"),
                   "notes": notes}


def check(queries, limit=8, npm=None, pypi=None):
    """Search GitHub for each query, merge, assess. Returns (candidates, downloads, errors)."""
    seen, errors = {}, []
    for q in queries:
        try:
            for r in sources.github_search_repos(q, limit=limit):
                seen.setdefault(r["full_name"], r | {"matched_query": q})
        except SourceError as e:
            errors.append(e.as_dict() | {"query": q})
    cands = sorted((assess(r) for r in seen.values()), key=lambda c: -c["stars"])
    downloads = {}
    for kind, pkgs, fn in (("npm", npm or [], sources.npm_downloads), ("pypi", pypi or [], sources.pypi_downloads)):
        for p in pkgs:
            try:
                downloads[f"{kind}:{p}"] = fn(p)
            except SourceError as e:
                errors.append(e.as_dict() | {"query": f"{kind}:{p}"})
    return cands, downloads, errors
