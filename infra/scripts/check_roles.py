"""Every IAM role goes through the landing zone's app-role module, inside the vended boundary (decision 0080).

Run by `just check`, so a pull request fails before anything is planned. Exit 0 clean, 1 a rule is broken,
2 the check couldn't run. The landing zone enforces the same at apply: its deploy role can't make any other role.
"""

import re
import sys
from pathlib import Path

GUIDE = "See 'Adding an IAM role' in infra/README.md, or run `just new-role <name> <service>`"
APP_ROLE = "github.com/euginevd/landing-zones.git//modules/aws/app-role?ref="
ADMIN = re.compile(
    r"arn:aws:iam::aws:policy/(AdministratorAccess[\w-]*|PowerUserAccess|IAMFullAccess|job-function/[\w-]+)"
)
STAR_ACTION = re.compile(r'Action\s*=\s*\[?\s*"\*(:\*)?"\s*\]?')
STAR_RESOURCE = re.compile(r'Resource\s*=\s*\[?\s*"\*"\s*\]?')
SKIP = "#checkov:skip=CKV_LZ_5:"


def blocks(text: str, kind: str, label: str) -> list[tuple[int, str, str]]:
    """(line, name, body) for each top-level `kind "label" "name" {` or `module "name" {` block."""
    found = []
    head = re.compile(rf'^{kind} "{label}" "(\w+)" \{{$' if label else rf'^{kind} "(\w+)" \{{$', re.M)
    for m in head.finditer(text):
        end = text.find("\n}\n", m.end())
        body = text[m.end() : end if end >= 0 else len(text)]
        found.append((text.count("\n", 0, m.start()) + 1, m.group(1), body))
    return found


def statements(text: str) -> list[tuple[int, str]]:
    """Each `{ ... }` holding an Effect = "Allow", with its line, flattened enough to read Action and Resource."""
    out = []
    for m in re.finditer(r'Effect\s*=\s*"Allow"', text):
        start = text.rfind("{", 0, m.start())
        end = text.find("}", m.end())
        out.append((text.count("\n", 0, start) + 1, text[start : end + 1]))
    return out


def check(infra: Path) -> list[str]:
    problems = []
    refs = set()
    files = sorted(p for p in infra.rglob("*.tf") if ".terraform" not in p.parts)
    if not files:
        raise FileNotFoundError(f"no Terraform under {infra}")
    for path in files:
        text = path.read_text()
        rel = path.relative_to(infra.parent)
        for line, name, body in blocks(text, "resource", "aws_iam_role"):
            if SKIP not in body:
                problems.append(
                    f"{rel}:{line} aws_iam_role.{name} is a raw role. Make it with the app-role module, which names "
                    "it amla-<env>-* and attaches the vended boundary; the deploy role can't create any other kind. "
                    + GUIDE
                )
        for line, name, body in blocks(text, "module", ""):
            if APP_ROLE not in body:
                continue
            refs.add(re.search(r"\?ref=([0-9a-f]+)", body).group(1))  # type: ignore[union-attr]
            if not re.search(
                r"^\s*permissions_boundary_arn\s*=\s*module\.vended\.permissions_boundary_arn\s*$", body, re.M
            ):
                problems.append(
                    f"{rel}:{line} module.{name} must set "
                    f"permissions_boundary_arn = module.vended.permissions_boundary_arn, the vended boundary. {GUIDE}"
                )
            if not re.search(r"^\s*prefix\s*=\s*local\.name\s*$", body, re.M):
                problems.append(
                    f"{rel}:{line} module.{name} must set prefix = local.name, so the role is named amla-<env>-*. "
                    + GUIDE
                )
        for m in ADMIN.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            problems.append(
                f"{rel}:{line} {m.group(1)} is refused for app roles. "
                "Write a policy with only the actions the role needs (decision 0080)."
            )
        for line, st in statements(text):
            if STAR_ACTION.search(st) and STAR_RESOURCE.search(st):
                problems.append(
                    f"{rel}:{line} a policy allows every action on every resource. "
                    "Name the actions and resources the role needs (decision 0080)."
                )
    if len(refs) > 1:
        problems.append(
            f"The app-role module is pinned at more than one landing-zones commit ({', '.join(sorted(refs))}). "
            "Pin every call to the same one."
        )
    return problems


def main() -> int:
    infra = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    try:
        problems = check(infra)
    except (OSError, UnicodeDecodeError, AttributeError) as e:
        print(f"ERROR the role check couldn't run: {e}", file=sys.stderr)
        return 2
    for p in problems:
        print(p, file=sys.stderr)
    if not problems:
        print("roles: every IAM role goes through the app-role module, inside the vended boundary")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
