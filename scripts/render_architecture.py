# SPDX-FileCopyrightText: 2026 HouHackathon-CHP
# SPDX-License-Identifier: Apache-2.0
"""Build bilingual architecture posters and GIFs from a single scene."""

import argparse
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image

from diagram_scene import INK, MUTED, Scene, save_animation

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1600, 1104
BLUE, TEAL, AMBER, PURPLE = "#4e80b3", "#318e83", "#be8732", "#8c6cba"

COPY = {
    "vi": {
        "title": "DX-OS · Kiến trúc hệ sinh thái",
        "subtitle": "Một lõi dùng chung — ứng dụng kết nối API & gói nghiệp vụ Plug & Play",
        "actors": "NGƯỜI DÙNG & CLIENT",
        "actor_cards": [
            ["Công dân", "Web · Android", "OpenCity"],
            ["Cán bộ / admin", "Web theo vai trò", "OpenCity"],
            ["Nhân sự nội bộ", "Portal ProcureFlow", "Đề nghị · phê duyệt"],
            ["Ứng dụng / CLI", "JWT / app credential", "Tích hợp theo scope"],
        ],
        "auth_hint": ["Web / Android / portal:", "đăng nhập Keycloak", "bằng OIDC + PKCE."],
        "client_hint": ["Các API nghiệp vụ", "đi qua Gateway."],
        "boundary": "KIẾN TRÚC LOGIC · RANH GIỚI TRÁCH NHIỆM",
        "layer3": "TẦNG 3  /  ỨNG DỤNG & NGHIỆP VỤ",
        "city": ["FastAPI backend · SQLite nghiệp vụ", "dxos.connection.v1 · kết nối API"],
        "proc": ["Manifest · form · role · BPMN", "dxos.bizapp.v1 · không có backend riêng"],
        "layer2": "TẦNG 2  /  NĂNG LỰC DÙNG CHUNG",
        "shared": [("H", "Portal · vai trò"), ("P", "Form · hồ sơ · task"), ("D", "Audit · analytics"), ("I", "Phân loại tư vấn")],
        "layer2_note": "Giao diện ở client; API và runtime ở Core",
        "core": "TẦNG 1  /  DX-OS CORE · HEADLESS",
        "runtime": "API & BỘ THỰC THI DÙNG CHUNG",
        "data": ["Records · registry", "Objects · audit"],
        "workflow": ["Gói · hồ sơ · task", "Revision theo hồ sơ"],
        "ai": ["Adapter trong Data", "Phân loại dùng chung"],
        "identity": ["SSO · RBAC · OIDC / PKCE", "Tenant gắn với danh tính · JWKS", "Cổng đăng nhập :8081"],
        "pg": ["Identity · Data · Workflow", "Dữ liệu tác nghiệp theo tenant"],
        "s3": ["Object API tương thích S3", "Tệp đính kèm & hồ sơ"],
        "scan": "Quét trước khi lưu tệp",
        "archive": ["Snapshot lịch sử · truy vấn phân tích", "Chuỗi băm · manifest ký Ed25519"],
        "package": "Cài gói / metadata",
        "provider": "AI PROVIDER NGOÀI CORE",
        "provider_sub": "Suy luận ở repo riêng",
        "e5": "Phân loại · phân luồng",
        "asr": "Giọng nói → văn bản",
        "tts": "Đọc biên nhận (tùy cấu hình)",
        "provider_note": ["Core: API phân loại", "OpenCity: thêm API", "giọng nói & phản ánh"],
        "sources": "DỮ LIỆU CHO OPENCITY",
        "source_lines": ["WAQI · chất lượng không khí", "OSM · địa điểm / xe buýt", "SUMO · mô phỏng của nhóm"],
        "source_note": ["Backend OpenCity tích hợp;", "không phải dịch vụ Core."],
        "ai_edge": "I · gọi provider qua API",
        "ops": "VẬN HÀNH",
        "ops_body": "Docker Compose   ·   GitHub Actions   ·   Backup / restore   ·   SPDX / SBOM",
        "legend_api": "Luồng API / dữ liệu", "legend_package": "Khai báo gói nghiệp vụ",
        "foot": "Sơ đồ logic: một khối không đồng nghĩa một container hoặc repository. Chuyển động minh họa luồng, không phải telemetry thời gian thực.",
    },
    "en": {
        "title": "DX-OS · Ecosystem architecture",
        "subtitle": "One shared core — API-connected applications & Plug & Play business packages",
        "actors": "PEOPLE & CLIENTS",
        "actor_cards": [
            ["Citizens", "Web · Android", "OpenCity"],
            ["Operators / admin", "Role-based web UI", "OpenCity"],
            ["Internal staff", "ProcureFlow portal", "Request · approve"],
            ["Apps / CLI", "JWT / app credential", "Scoped integrations"],
        ],
        "auth_hint": ["Web / Android / portal:", "sign in to Keycloak", "with OIDC + PKCE."],
        "client_hint": ["Business API requests", "pass through Gateway."],
        "boundary": "LOGICAL ARCHITECTURE · RESPONSIBILITY BOUNDARIES",
        "layer3": "LAYER 3  /  APPLICATIONS & BUSINESS PACKAGES",
        "city": ["FastAPI backend · domain SQLite stores", "dxos.connection.v1 · API integration"],
        "proc": ["Manifest · forms · roles · BPMN", "dxos.bizapp.v1 · no separate backend"],
        "layer2": "LAYER 2  /  SHARED CAPABILITIES",
        "shared": [("H", "Portal · roles"), ("P", "Forms · cases · tasks"), ("D", "Audit · analytics"), ("I", "Advisory classification")],
        "layer2_note": "UI in clients; shared APIs and runtime in Core",
        "core": "LAYER 1  /  DX-OS CORE · HEADLESS",
        "runtime": "SHARED APIs & EXECUTION RUNTIME",
        "data": ["Records · registry", "Objects · audit"],
        "workflow": ["Packages · cases · tasks", "Pinned case revisions"],
        "ai": ["Adapter in Data", "Shared classification"],
        "identity": ["SSO · RBAC · OIDC / PKCE", "Identity-bound tenant · JWKS", "Sign-in endpoint :8081"],
        "pg": ["Identity · Data · Workflow", "Tenant-scoped operational data"],
        "s3": ["S3-compatible object API", "Attachments & case files"],
        "scan": "Scan before storing files",
        "archive": ["Historical snapshots · analytics queries", "Hash chains · Ed25519-signed manifests"],
        "package": "Package / metadata install",
        "provider": "AI PROVIDER OUTSIDE CORE",
        "provider_sub": "Inference in a separate repo",
        "e5": "Classification · report triage",
        "asr": "Vietnamese speech to text",
        "tts": "Receipt read-back (if configured)",
        "provider_note": ["Core: classification API", "OpenCity: also speech", "and report-specific APIs"],
        "sources": "OPENCITY DATA SOURCES",
        "source_lines": ["WAQI · air quality", "OSM · places / bus services", "SUMO · team simulation"],
        "source_note": ["Integrated by OpenCity;", "outside Core services."],
        "ai_edge": "I · provider API call",
        "ops": "OPERATIONS",
        "ops_body": "Docker Compose   ·   GitHub Actions   ·   Backup / restore   ·   SPDX / SBOM",
        "legend_api": "API / data flow", "legend_package": "Declarative business package",
        "foot": "Logical diagram: boxes do not map one-to-one to containers or repositories. Motion illustrates paths; it is not live telemetry.",
    },
}


def build_scene(language):
    t = COPY[language]
    s = Scene(WIDTH, HEIGHT, t["title"], t["subtitle"] + ". " + t["foot"], language)
    s.rect(0, 0, WIDTH, HEIGHT, "#ffffff", radius=0)
    s.text(24, 29, "HOUHACKATHON–CHP  /  SYSTEM OVERVIEW", 13, True, MUTED)
    s.text(24, 69, t["title"], 31, True)
    s.text(24, 94, t["subtitle"], 16, color=MUTED)
    for index, (letter, color, fill) in enumerate((("H", BLUE, "#e9f2fc"), ("P", TEAL, "#e6f5ef"), ("D", AMBER, "#fff5dc"), ("I", PURPLE, "#f2ecfb"))):
        x = 1370 + 52*index
        s.rect(x, 29, 42, 42, fill, radius=12)
        s.text(x+21, 57, letter, 22, True, color, "middle")

    # Left-side clients. Authentication and business API routes are distinct.
    s.rect(14, 110, 208, 528, "#fafbfd", "#c6d1df", dash=True)
    s.text(28, 135, t["actors"], 13, True, MUTED, max_width=180)
    for index, card in enumerate(t["actor_cards"]):
        y = 150 + 122*index
        s.rect(26, y, 184, 100, "#ffffff", "#c6d4e2", radius=10)
        s.rect(26, y+12, 4, 30, (BLUE, BLUE, TEAL, MUTED)[index], radius=2)
        s.text(40, y+29, card[0], 17, True, max_width=158)
        s.lines(40, y+56, card[1:], 14, 23, max_width=158)
        s.line(((210, y+50), (248, y+50)), (BLUE, BLUE, TEAL, MUTED)[index], arrow=True, animate=True)
    s.lines(26, 683, t["auth_hint"], 15, 25, max_width=188)
    s.lines(26, 788, t["client_hint"], 15, 25, max_width=188)
    s.line(((118, 638), (228, 638), (228, 946), (418, 946), (418, 894), (470, 894)), PURPLE, dash=True, arrow=True, animate=True)
    s.text(265, 973, "OIDC + PKCE", 13, True, PURPLE)

    # Tall API gateway, inspired by a conventional edge-column architecture layout.
    s.rect(248, 144, 144, 792, "#e3f3f1", "#6faaa3", radius=13)
    s.ellipse(301, 175, 38, 38, "#ffffff", "#79aba6")
    s.text(320, 201, "↔", 24, True, TEAL, "middle")
    s.text(320, 247, "API", 25, True, TEAL, "middle")
    s.text(320, 276, "GATEWAY", 21, True, TEAL, "middle")
    s.text(320, 304, "FastAPI", 16, color=TEAL, anchor="middle")
    for y, heading, detail in ((344, "JWT / JWKS", "Authentication"), (420, "RBAC · tenant", "Authorization"), (496, "App scopes", "Credentials"), (572, "Public GET", "Allowlist")):
        s.rect(261, y, 118, 60, "#f8fdfc", "#c2deda", radius=8)
        s.text(320, y+25, heading, 14.5, True, TEAL, "middle", max_width=110)
        s.text(320, y+46, detail, 12, color=MUTED, anchor="middle")
    s.lines(263, 700, ["/api/opencity", "/api/apps", "/api/data", "/api/…"], 14.5, 28, TEAL, max_width=118)
    s.line(((264, 840), (376, 840)), "#aacfc9")
    s.text(320, 873, "API endpoint", 13, color=TEAL, anchor="middle")
    s.text(320, 902, ":8000", 22, True, TEAL, "middle")

    # Groups describe architectural layers, not physical deployment containers.
    s.rect(428, 110, 886, 852, "#ffffff", "#b6c7d4", dash=True)
    s.text(448, 133, t["boundary"], 13, True, MUTED, max_width=846)
    s.rect(450, 150, 842, 134, "#fff9e9", "#d9bd76")
    s.text(470, 176, t["layer3"], 15, True, "#92702a", max_width=800)
    for x, w, title, body, accent in ((470, 350, "OpenCity", t["city"], BLUE), (850, 422, "ProcureFlow", t["proc"], TEAL)):
        s.rect(x, 190, w, 78, "#ffffff", "#dccfae", radius=9)
        s.text(x+14, 214, title, 20, True, accent)
        s.lines(x+14, 237, body, 14, 21, max_width=w-28)
    s.line(((392, 228), (470, 228)), BLUE, arrow=True, animate=True)
    s.text(404, 216, "API", 12, True, BLUE)

    s.rect(450, 308, 842, 112, "#eaf3fd", "#a8c8e8")
    s.text(470, 334, t["layer2"], 15, True, "#426b9b", max_width=800)
    s.text(1272, 407, t["layer2_note"], 12, color="#5d7b9b", anchor="end")
    for index, (letter, label) in enumerate(t["shared"]):
        x = 470 + index*204
        s.rect(x, 347, 190, 40, "#ffffff", "#c4d9ee", radius=8)
        s.text(x+13, 373, letter, 18, True, BLUE)
        s.text(x+38, 372, label, 13, True, "#48688c", max_width=145)

    s.rect(450, 444, 842, 492, "#eaf6f0", "#91bea7")
    s.text(470, 472, t["core"], 17, True, "#38745b", max_width=800)
    s.rect(470, 494, 390, 264, "#fff9ed", "#dca855")
    s.text(486, 520, t["runtime"], 14, True, "#a57128", max_width=358)
    for x, y, w, h, title, body, fill, border, accent in (
        (486, 540, 174, 90, "Data Service", t["data"], "#ffffff", "#dbba86", INK),
        (676, 540, 168, 90, "Workflow", t["workflow"], "#ffffff", "#dbba86", INK),
        (486, 654, 174, 80, "AI capability", t["ai"], "#f7f1fc", "#c9b7e0", PURPLE),
        (676, 654, 168, 80, "Flowable", ["BPMN · SLA timer"], "#ffffff", "#dbba86", INK),
    ):
        s.rect(x, y, w, h, fill, border, radius=8)
        s.text(x+12, y+25, title, 17, True, accent, max_width=w-24)
        s.lines(x+12, y+49, body, 13, 21, max_width=w-24)

    # API routes and a distinct dashed package-install route.
    s.line(((392, 585), (486, 585)), TEAL, arrow=True, animate=True)
    s.line(((392, 642), (668, 642), (668, 585), (676, 585)), TEAL, arrow=True, animate=True)
    s.text(405, 629, "/api/apps", 12, True, TEAL)
    s.line(((392, 696), (486, 696)), PURPLE, arrow=True, animate=True)
    s.line(((760, 630), (760, 654)), AMBER, arrow=True, animate=True)
    s.line(((1272, 228), (1302, 228), (1302, 484), (878, 484), (878, 528), (760, 528), (760, 540)), AMBER, dash=True, arrow=True, animate=True)
    s.rect(1010, 462, 266, 20, "#eaf6f0", radius=0)
    s.text(1270, 477, t["package"], 12, True, AMBER, "end", max_width=258)

    # Storage is a separate visual column; these links aggregate runtime responsibilities.
    s.cylinder(906, 494, 366, 104, "PostgreSQL 16", t["pg"], "#fff2cb", "#c4a256")
    s.cylinder(906, 620, 366, 104, "SeaweedFS · S3", t["s3"], "#fff2cb", "#c4a256")
    s.line(((860, 546), (906, 546)), AMBER, arrow=True, animate=True)
    s.line(((860, 672), (906, 672)), AMBER, arrow=True, animate=True)
    s.rect(906, 748, 366, 58, "#fcebf0", "#d7a5b4", radius=9)
    s.text(923, 772, "ClamAV", 18, True, "#a34e69")
    s.text(923, 792, t["scan"], 14, color="#946277", max_width=330)
    s.line(((1089, 748), (1089, 724)), "#ae7185", arrow=True, animate=True)
    s.rect(906, 830, 366, 84, "#eff1f5", "#b4bfcc", radius=9)
    s.text(923, 857, "Parquet  →  DuckDB", 19, True)
    s.lines(923, 882, t["archive"], 14, 22, max_width=332)
    s.line(((860, 748), (884, 748), (884, 872), (906, 872)), MUTED, arrow=True, animate=True)

    s.rect(470, 782, 390, 128, "#f0eafa", "#b9a0d7")
    s.text(488, 813, "Keycloak", 23, True, "#78579f")
    s.lines(488, 842, t["identity"], 16, 25, "#76628e", max_width=352)
    s.line(((392, 846), (470, 846)), PURPLE, arrow=True, animate=True)
    s.text(404, 833, "JWKS", 12, True, PURPLE)

    # Sources belong to OpenCity, not to the headless Core.
    s.rect(1350, 150, 226, 222, "#f7f9fc", "#bac9d9", dash=True)
    s.text(1364, 178, t["sources"], 12, True, MUTED, max_width=198)
    s.lines(1364, 216, t["source_lines"], 14, 32, max_width=198)
    s.line(((1364, 299), (1562, 299)), "#d5deea")
    s.lines(1364, 326, t["source_note"], 13, 22, max_width=198)

    s.rect(1350, 448, 226, 330, "#f5f0fb", "#bfa6d8", dash=True)
    s.text(1364, 475, t["provider"], 11.8, True, PURPLE, max_width=198)
    s.text(1364, 508, "opencity-ai", 23, True, "#735497")
    s.text(1364, 531, t["provider_sub"], 13.5, color=MUTED, max_width=198)
    for y, title, detail in ((568, "E5 Small", t["e5"]), (629, "PhoWhisper Tiny", t["asr"]), (690, "VieNeu-TTS", t["tts"])):
        s.text(1364, y, title, 16, True, "#735497", max_width=198)
        s.text(1364, y+22, detail, 12.5, color=MUTED, max_width=198)
    s.lines(1364, 817, t["provider_note"], 14, 24, "#7c6a91", max_width=206)
    s.line(((660, 696), (668, 696), (668, 746), (874, 746), (874, 952), (1330, 952), (1330, 718), (1350, 718)), PURPLE, arrow=True, animate=True)
    s.rect(1016, 931, 246, 20, "#ffffff", radius=0)
    s.text(1256, 946, t["ai_edge"], 12, True, PURPLE, "end")

    # Static legend and operations; animated dots are illustrative, never monitoring data.
    s.line(((450, 984), (488, 984)), TEAL, arrow=True)
    s.text(500, 989, t["legend_api"], 13, color=MUTED)
    s.line(((790, 984), (828, 984)), AMBER, dash=True, arrow=True)
    s.text(840, 989, t["legend_package"], 13, color=MUTED)
    s.rect(24, 1006, 1552, 60, "#f5f7fa", "#d5dee8", radius=11)
    s.text(44, 1043, t["ops"], 14, True, MUTED)
    s.text(1552, 1043, t["ops_body"], 17, color=MUTED, anchor="end", max_width=1280)
    s.text(24, 1092, t["foot"], 12, color=MUTED, max_width=1550)
    return s


def verify_gif(path, source_hash):
    with Image.open(path) as image:
        assert image.size == (WIDTH, HEIGHT), f"Incorrect dimensions: {path}"
        assert image.n_frames == 64 and image.info.get("loop") == 0, f"Not a looping animation: {path}"
        assert image.info.get("comment") == f"DX-OS source sha256:{source_hash}".encode("ascii"), f"Stale GIF: {path}"
        assert path.stat().st_size < 5_000_000, f"GIF is too large for README: {path}"
        for frame in range(image.n_frames):
            image.seek(frame)
            image.load()
            assert image.info["duration"] == 100


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify SVG sources and GIF integrity without regenerating")
    parser.add_argument("--preview-dir", type=Path, help="Also save PNG posters outside the repo")
    args = parser.parse_args()
    if args.preview_dir:
        args.preview_dir.mkdir(parents=True, exist_ok=True)
    for language in COPY:
        scene = build_scene(language)
        source = scene.svg()
        ET.fromstring(source)
        # Include renderer and layout sources so changing motion also invalidates the GIF.
        digest = hashlib.sha256(source.encode() + Path(__file__).read_bytes().replace(b"\r\n", b"\n") +
                                (ROOT / "scripts/diagram_scene.py").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        svg_path = ROOT / f"profile/assets/architecture-{language}.svg"
        gif_path = svg_path.with_suffix(".gif")
        if args.check:
            assert svg_path.read_text(encoding="utf-8") == source, f"Regenerate {svg_path.name}"
        else:
            svg_path.write_text(source, encoding="utf-8", newline="\n")
            preview = save_animation(scene, gif_path, digest)
            if args.preview_dir:
                preview.save(args.preview_dir / f"architecture-{language}.png")
        verify_gif(gif_path, digest)
        print(f"PASS {language}: SVG source, 64 GIF frames, 6.4s loop, {gif_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
