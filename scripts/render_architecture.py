# SPDX-FileCopyrightText: 2026 HouHackathon-CHP
# SPDX-License-Identifier: Apache-2.0
"""Render bilingual architecture SVGs from one editable layout (stdlib only)."""

import argparse
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

COPY = {
    "vi": {
        "title": "Một nền tảng. Hai cách xây ứng dụng.",
        "subtitle": "Kiến trúc logic của DX-OS Core, OpenCity và ProcureFlow",
        "city_tag": "ỨNG DỤNG CÓ BACKEND RIÊNG", "city_sub": "Dịch vụ đô thị cho công dân và cán bộ",
        "city_lines": ["Web React · Android Kotlin / Compose", "Backend FastAPI · SQLite nghiệp vụ", "Phản ánh · bản đồ · AQI · giao thông"],
        "proc_tag": "GÓI NGHIỆP VỤ ĐỘC LẬP", "proc_sub": "Đề nghị mua sắm và phê duyệt nội bộ",
        "proc_lines": ["Portal riêng · manifest · form · role · BPMN", "Ngân sách → duyệt → mua → nghiệm thu", "Chạy với Core, không phụ thuộc OpenCity"],
        "city_edge": "UI ↔ Gateway ↔ backend", "city_edge2": "Backend → Core theo scope", "proc_edge": "Cài gói + tạo hồ sơ / task",
        "core_sub": "API & runtime dùng chung", "gateway_sub": "JWT · tenant · role · scope · public allowlist",
        "identity": "Định danh", "identity_lines": ["Keycloak · SSO / RBAC", "OIDC + PKCE", "Tenant từ danh tính"],
        "data": "Data Service", "data_lines": ["Records · objects", "Registry · audit", "Archive · analytics"],
        "workflow": "Workflow & Packages", "workflow_lines": ["Form · hồ sơ · task", "Flowable BPMN", "JSON legacy"],
        "intelligence": "Năng lực AI", "intelligence_lines": ["Phân loại dùng chung", "Hợp đồng chuẩn hóa", "Audit input / output"],
        "storage": "LƯU TRỮ VÀ KIỂM CHỨNG", "pg_lines": ["Identity · Data · Workflow", "Dữ liệu tác nghiệp theo tenant"],
        "s3_lines": ["API tương thích S3", "ClamAV quét trước khi lưu"],
        "archive_lines": ["Truy vấn bằng DuckDB", "SHA-256 + chữ ký Ed25519"],
        "provider": "PROVIDER NGOÀI CORE", "provider_sub": "Dịch vụ suy luận tách repo",
        "e5": ["Phân loại dùng chung", "và phân luồng phản ánh"],
        "asr": ["Nhận dạng tiếng Việt"], "tts": ["Đọc biên nhận", "tùy cấu hình model"],
        "provider_note": ["Core gọi API phân loại.", "OpenCity còn dùng", "các API AI chuyên biệt."],
        "auth_note": "Web / Android / portal đăng nhập trực tiếp Keycloak; các mũi tên trên mô tả luồng API chính.",
        "ops": "VẬN HÀNH", "ops_body": "Docker Compose · GitHub Actions · backup / restore · SPDX / SBOM",
        "foot": "Khối thể hiện trách nhiệm kiến trúc; không tương ứng một-một với repository hoặc container.",
        "desc": "OpenCity kết nối API và ProcureFlow cài gói dùng chung Gateway, Keycloak, Data, Workflow và AI capability. Core dùng PostgreSQL, SeaweedFS/ClamAV và kho Parquet/DuckDB; AI provider chạy ngoài Core.",
    },
    "en": {
        "title": "One platform. Two integration models.",
        "subtitle": "Logical architecture of DX-OS Core, OpenCity and ProcureFlow",
        "city_tag": "APPLICATION WITH ITS OWN BACKEND", "city_sub": "Urban services for citizens and operators",
        "city_lines": ["React web · Kotlin / Compose Android", "FastAPI backend · domain SQLite stores", "Reports · maps · air quality · transport"],
        "proc_tag": "INDEPENDENT BUSINESS PACKAGE", "proc_sub": "Internal purchase requests and approvals",
        "proc_lines": ["Own portal · manifest · forms · roles · BPMN", "Budget → approve → purchase → accept", "Runs on Core without OpenCity"],
        "city_edge": "UI ↔ Gateway ↔ backend", "city_edge2": "Backend → Core with scopes", "proc_edge": "Install package + cases / tasks",
        "core_sub": "Shared APIs & runtime", "gateway_sub": "JWT · tenant · role · scope · public allowlist",
        "identity": "Identity", "identity_lines": ["Keycloak · SSO / RBAC", "OIDC + PKCE", "Identity-bound tenant"],
        "data": "Data Service", "data_lines": ["Records · objects", "Registry · audit", "Archive · analytics"],
        "workflow": "Workflow & Packages", "workflow_lines": ["Forms · cases · tasks", "Flowable BPMN", "Legacy JSON"],
        "intelligence": "AI capability", "intelligence_lines": ["Reusable classification", "Common contract", "Input / output audit"],
        "storage": "PERSISTENCE AND VERIFICATION", "pg_lines": ["Identity · Data · Workflow", "Tenant-scoped operational data"],
        "s3_lines": ["S3-compatible object API", "ClamAV scans before storage"],
        "archive_lines": ["Queried with DuckDB", "SHA-256 + Ed25519 signatures"],
        "provider": "EXTERNAL AI PROVIDER", "provider_sub": "Inference in a separate repo",
        "e5": ["Shared classification", "and civic report triage"],
        "asr": ["Vietnamese speech to text"], "tts": ["Receipt read-back", "when models are configured"],
        "provider_note": ["Core calls classification.", "OpenCity also uses", "domain-specific AI APIs."],
        "auth_note": "Web, Android and the portal authenticate directly with Keycloak; arrows show the main API paths.",
        "ops": "OPERATIONS", "ops_body": "Docker Compose · GitHub Actions · backup / restore · SPDX / SBOM",
        "foot": "Boxes represent responsibilities; they do not map one-to-one to repositories or containers.",
        "desc": "OpenCity API integration and the independent ProcureFlow package share Gateway, Keycloak, Data, Workflow and AI capability APIs. Core uses PostgreSQL, SeaweedFS/ClamAV and Parquet/DuckDB; AI inference stays outside Core.",
    },
}


def render(language):
    words = COPY[language]
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="1136" viewBox="0 0 1280 1136" role="img" aria-labelledby="title desc" lang="{language}">
<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
<title id="title">{escape(words['subtitle'])}</title><desc id="desc">{escape(words['desc'])}</desc>
<defs>
 <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#64748b"/></marker>
 <marker id="blue-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="#2563eb"/></marker>
</defs>
<style>text{{font-family:Inter,"Segoe UI",Arial,sans-serif;fill:#172b43}}.muted{{fill:#53657e}}.mono{{font-family:ui-monospace,"Cascadia Code",Consolas,monospace}}.edge{{fill:none;stroke:#64748b;stroke-width:2;marker-end:url(#arrow)}}.provider-edge{{fill:none;stroke:#2563eb;stroke-width:2;stroke-dasharray:5 4;marker-end:url(#blue-arrow)}}</style>
<rect width="1280" height="1136" rx="24" fill="#fff"/>''']

    def rect(x, y, w, h, fill, stroke=None, radius=14, dash=None):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"'
                   + (f' stroke="{stroke}" stroke-width="1.3"' if stroke else '')
                   + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')

    def text(x, y, value, size=16, weight=400, color=None, cls=None, anchor=None):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}"'
                   + (f' style="fill:{color}"' if color else '') + (f' class="{cls}"' if cls else '')
                   + (f' text-anchor="{anchor}"' if anchor else '') + f'>{escape(value)}</text>')

    def lines(x, y, values, size=16, gap=25, color="#53657e"):
        for index, value in enumerate(values):
            text(x, y + gap * index, value, size=size, color=color)

    def path(value, cls="edge", double=False):
        out.append(f'<path d="{value}" class="{cls}"' + (' marker-start="url(#arrow)"' if double else '') + '/>')

    text(32, 58, words["title"], 34, 700)
    text(32, 91, words["subtitle"], 18, color="#64748b")
    for x, title, category, subtitle, body, fill, border, accent in (
        (32, "OpenCity", words["city_tag"], words["city_sub"], words["city_lines"], "#f0f6ff", "#c5d8f4", "#1d4ed8"),
        (524, "ProcureFlow", words["proc_tag"], words["proc_sub"], words["proc_lines"], "#eef8f3", "#bdded1", "#146c50"),
    ):
        rect(x, 140, 472 if x == 524 else 468, 202, fill, border)
        text(x + 22, 169, category, 12, 700, accent)
        text(x + 22, 205, title, 28, 700)
        text(x + 22, 232, subtitle, 17, 500)
        lines(x + 22, 263, body, 16, 25)

    # The provider is explicitly outside the Core boundary.
    rect(1020, 140, 228, 588, "#f4f1fc", "#d6c9ee", dash="6 4")
    text(1038, 169, words["provider"], 12, 700, "#7052a0")
    text(1038, 205, "opencity-ai", 25, 700)
    text(1038, 232, words["provider_sub"], 13.5, color="#675e7c")
    for y, name, body in ((284, "E5 Small", words["e5"]), (401, "PhoWhisper Tiny", words["asr"]), (492, "VieNeu-TTS", words["tts"])):
        out.append(f'<path d="M1038 {y-27}H1230" stroke="#ddd4eb"/>')
        text(1038, y, name, 19, 650)
        lines(1038, y + 28, body, 14.5, 23, "#675e7c")
    lines(1038, 644, words["provider_note"], 14, 23, "#675e7c")

    rect(32, 390, 964, 568, "#f7f9fc", "#d4deea", 20)
    text(56, 422, "DX-OS CORE", 22, 750)
    text(972, 421, words["core_sub"], 15, 500, "#64748b", anchor="end")
    path("M266 342V446", double=True)
    path("M760 342V446")
    text(280, 370, words["city_edge"], 13, 500, "#1d4ed8")
    text(280, 390, words["city_edge2"], 12, 400, "#53657e")
    text(774, 373, words["proc_edge"], 13, 500, "#146c50")
    rect(56, 446, 916, 80, "#172b43", radius=12)
    text(78, 477, "API GATEWAY", 20, 750, "#fff")
    text(949, 477, words["gateway_sub"], 14, 400, "#cbd8e9", anchor="end")
    text(78, 505, "/api/opencity    /api/apps    /api/connections    /api/intelligence    /api/analytics", 12.5, 400, "#cfddf0", cls="mono")

    for x, heading, body, footer in (
        (56, words["identity"], words["identity_lines"], "Keycloak :8081"),
        (290, words["data"], words["data_lines"], "/api/data"),
        (524, words["workflow"], words["workflow_lines"], "/api/apps · /api/workflow"),
        (758, words["intelligence"], words["intelligence_lines"], "/api/intelligence"),
    ):
        path(f"M{x+107} 526V574", double=x == 56)
        if x == 56:
            text(x + 118, 555, "JWKS", 11, 500, "#64748b")
        rect(x, 574, 214, 154, "#fff", "#d5dfeb", 12)
        text(x + 16, 605, heading, 17, 700)
        lines(x + 16, 635, body, 15.5, 25)
        text(x + 16, 712, footer, 10.5, 400, "#64748b", cls="mono")
    path("M972 650H1020", cls="provider-edge")

    text(56, 774, words["storage"], 12, 750, "#64748b")
    # Shared persistence band: responsibilities, not additional service containers.
    for x, heading, body in (
        (56, "PostgreSQL 16", words["pg_lines"]),
        (368, "SeaweedFS · S3", words["s3_lines"]),
        (680, "Parquet", words["archive_lines"]),
    ):
        rect(x, 792, 292, 126, "#edf2f8", "#d5dfeb", 12)
        text(x + 18, 826, heading, 22, 650)
        lines(x + 18, 856, body, 15, 25)
    text(56, 944, "Data / Workflow → audit → Parquet → DuckDB", 14, 500, "#53657e", cls="mono")
    text(32, 990, words["auth_note"], 14, color="#53657e")
    rect(32, 1014, 1216, 64, "#f6f3eb", "#e4ddcd", 12)
    text(54, 1053, words["ops"], 13, 750, "#7e6537")
    text(1230, 1053, words["ops_body"], 16, 450, "#665a43", anchor="end")
    text(32, 1110, words["foot"], 13, color="#64748b")
    out.append("</svg>\n")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail when a committed SVG differs from its source")
    args = parser.parse_args()
    for language in COPY:
        path = ROOT / f"profile/assets/architecture-{language}.svg"
        generated = render(language)
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != generated:
                raise SystemExit(f"Regenerate {path.name}: python scripts/render_architecture.py")
        else:
            path.write_text(generated, encoding="utf-8", newline="\n")
    print("PASS: bilingual architecture SVGs match the shared layout" if args.check else "Rendered Vietnamese and English architecture SVGs")


if __name__ == "__main__":
    main()
