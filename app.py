from __future__ import annotations

import base64
import hashlib
import hmac
import json
import html
import re
import os
import shutil
import sqlite3
import sys
import tempfile
import uuid
import zipfile
from datetime import datetime, timedelta
from pathlib import Path, PurePosixPath
from tkinter import BooleanVar, Canvas, Label, StringVar, filedialog, messagebox

import customtkinter as ctk
from PIL import Image, ImageColor, ImageDraw, ImageTk


APP_BASE_DIR = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)
APP_RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", APP_BASE_DIR))
APP_CONFIG_PATH = APP_BASE_DIR / "dental_archive_settings.json"
APP_ICON_PATH = APP_RESOURCE_DIR / "assets" / "app_icon.ico"
APP_ICON_PNG_PATH = APP_RESOURCE_DIR / "assets" / "app_icon.png"
APP_NAME = "Dental Archive"
APP_VERSION = "1.0.0"
APP_RELEASE_DATE = "2026-06-23"
APP_TAGLINE = "치과 임상 지식을 위한 오프라인 개인 아카이브"
APP_COPYRIGHT = "Local-first dental knowledge archive"
APP_CHANGELOG = [
    {
        "version": "1.0.0",
        "date": "2026-06-23",
        "title": "브랜드 마무리 및 개인 기록 보호",
        "items": [
            "치아 아이콘, 앱 이름, About 화면, 버전 표시를 정리했습니다.",
            "앱 실행 시 비밀번호 잠금과 미사용 자동 잠금을 추가했습니다.",
            "다른 PC 이전 패키지, 설치 파일, 실행 파일 빌드 흐름을 정리했습니다.",
        ],
    },
    {
        "version": "0.9.0",
        "date": "2026-06-22",
        "title": "실사용 QA 및 검색/내보내기 강화",
        "items": [
            "검색 결과 미리보기, 최근 검색어, 필터 요약을 개선했습니다.",
            "PDF, Word, Markdown 내보내기와 첨부 이미지 포함 리포트를 추가했습니다.",
            "핵심 저장, 수정, 첨부, 검색, 백업 흐름 자동 점검을 추가했습니다.",
        ],
    },
    {
        "version": "0.8.0",
        "date": "2026-06-21",
        "title": "메인 화면과 입력 편의성 정리",
        "items": [
            "메인 대시보드, 기록 현황, 학습 현황을 추가했습니다.",
            "템플릿, 자주 쓰는 문구, 자동 임시저장, 제목 자동 생성을 추가했습니다.",
            "기록 화면과 상세 화면을 분리하고 첨부/본문 이미지를 개선했습니다.",
        ],
    },
]
DEFAULT_ARCHIVE_DIR = Path(r"C:\Dental_Archive")
DEFAULT_IMAGES_DIR = DEFAULT_ARCHIVE_DIR / "Images"
DEFAULT_ATTACHMENTS_DIR = DEFAULT_ARCHIVE_DIR / "Attachments"
DEFAULT_EXPORTS_DIR = DEFAULT_ARCHIVE_DIR / "Exports"
DEFAULT_DB_PATH = DEFAULT_ARCHIVE_DIR / "dental_archive.db"
DEFAULT_AUTO_SAVE_INTERVAL_SECONDS = 30
DEFAULT_AUTO_BACKUP_INTERVAL_DAYS = 0
DEFAULT_AUTO_LOCK_MINUTES = 10
PASSWORD_HASH_ITERATIONS = 260_000
PASSWORD_LOCK_ENABLED_SETTING_KEY = "security_password_lock_enabled"
PASSWORD_HASH_SETTING_KEY = "security_password_hash"
AUTO_LOCK_SECONDS_SETTING_KEY = "security_auto_lock_seconds"
SEARCH_DEBOUNCE_MS = 450

ARCHIVE_DIR = DEFAULT_ARCHIVE_DIR
IMAGES_DIR = DEFAULT_IMAGES_DIR
ATTACHMENTS_DIR = DEFAULT_ATTACHMENTS_DIR
EXPORTS_DIR = DEFAULT_EXPORTS_DIR
DB_PATH = DEFAULT_DB_PATH

MAIN_CATEGORIES = [
    (1, "임상증례", "clinical"),
    (2, "전신질환", "disease"),
    (3, "병원경영", "management"),
]

CLINICAL_SUBCATEGORIES = [
    "소치",
    "보존",
    "보철",
    "교정",
    "외과",
    "내과",
    "치주",
    "영상",
]

LEARNING_STAGES = ["작성중", "공부중", "체화 완료"]
ALL_STAGE_FILTER = "전체"
SYSTEM_CATEGORY_KINDS = {"clinical", "disease", "management"}
DEFAULT_KNOWLEDGE_SUBCATEGORY = "기본"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}
DOCUMENT_EXTENSIONS = {
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    ".txt",
    ".hwp",
}
PDF_EXTENSIONS = {".pdf"}
ATTACHMENT_FILTERS = ["전체", "이미지", "PDF", "문서", "기타"]
ALL_FILTER = "전체"
SORT_OPTIONS = ["최근 수정순", "최근 생성순", "제목순"]
TEMPLATE_PLACEHOLDER = "템플릿 선택"
PHRASE_PLACEHOLDER = "문구 선택"
SAVED_SEARCH_PLACEHOLDER = "저장 검색 선택"
AUTO_SAVE_INTERVAL_MS = DEFAULT_AUTO_SAVE_INTERVAL_SECONDS * 1000
AUTO_BACKUP_INTERVAL_DAYS = DEFAULT_AUTO_BACKUP_INTERVAL_DAYS

UI_BG = ("#f8fafc", "#020617")
UI_SURFACE = ("#ffffff", "#0f172a")
UI_PANEL = ("#f1f5f9", "#111827")
UI_INPUT = ("#ffffff", "#020617")
UI_BORDER = ("#e2e8f0", "#334155")
UI_PRIMARY = ("#2563eb", "#2563eb")
UI_PRIMARY_HOVER = ("#1d4ed8", "#3b82f6")
UI_SECONDARY = ("#334155", "#334155")
UI_SECONDARY_HOVER = ("#1e293b", "#475569")
UI_NAV_HOVER = ("#e2e8f0", "#1e293b")
UI_MUTED = ("#64748b", "#475569")
UI_MUTED_HOVER = ("#475569", "#64748b")
UI_DANGER = ("#dc2626", "#dc2626")
UI_DANGER_HOVER = ("#b91c1c", "#ef4444")
UI_SUCCESS = ("#16a34a", "#22c55e")
UI_WARNING = ("#d97706", "#f59e0b")
UI_TEXT = ("#0f172a", "#e2e8f0")
UI_SUBTLE_TEXT = ("#64748b", "#94a3b8")
UI_LINK = ("#2563eb", "#93c5fd")

MARKUP_COLOR_OPTIONS = {
    "빨강": "#ff2d2d",
    "노랑": "#facc15",
    "초록": "#22c55e",
    "파랑": "#3b82f6",
    "흰색": "#f8fafc",
}
MARKUP_WIDTH_OPTIONS = ["얇게", "보통", "굵게"]
MARKUP_WIDTH_PIXELS = {
    "얇게": 2,
    "보통": 4,
    "굵게": 7,
}
DETAIL_INLINE_IMAGE_SIZES = {
    "작게": (320, 220),
    "보통": (520, 360),
    "크게": (820, 580),
}
DETAIL_IMAGE_SIZE_OPTIONS = list(DETAIL_INLINE_IMAGE_SIZES.keys())
DETAIL_CLINICAL_SECTIONS = [
    ("cc", "환자 CC", "cc"),
    ("diagnosis", "진단명", "diagnosis"),
    ("treatment_plan", "치료 계획", "treatment_plan"),
    ("other_notes", "기타", "other_notes"),
]
CLINICAL_SECTION_ALIASES = {
    "환자 cc": "cc",
    "cc": "cc",
    "chief complaint": "cc",
    "진단명": "diagnosis",
    "진단": "diagnosis",
    "diagnosis": "diagnosis",
    "치료 계획": "treatment_plan",
    "치료계획": "treatment_plan",
    "treatment plan": "treatment_plan",
    "plan": "treatment_plan",
    "기타": "other_notes",
    "기타 메모": "other_notes",
    "other": "other_notes",
    "notes": "other_notes",
}


def load_app_config() -> dict:
    if not APP_CONFIG_PATH.exists():
        return {}
    try:
        loaded = json.loads(APP_CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return loaded if isinstance(loaded, dict) else {}


def save_app_config(config: dict) -> None:
    APP_CONFIG_PATH.write_text(
        json.dumps(config, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def get_int_setting(config: dict, key: str, default: int, minimum: int = 0) -> int:
    try:
        value = int(config.get(key, default))
    except (TypeError, ValueError):
        value = default
    return max(minimum, value)


def configure_storage_paths(config: dict) -> None:
    global ARCHIVE_DIR, IMAGES_DIR, ATTACHMENTS_DIR, EXPORTS_DIR, DB_PATH
    global AUTO_SAVE_INTERVAL_MS, AUTO_BACKUP_INTERVAL_DAYS

    DB_PATH = Path(str(config.get("db_path") or DEFAULT_DB_PATH)).expanduser()
    ARCHIVE_DIR = DB_PATH.parent
    IMAGES_DIR = Path(str(config.get("images_dir") or DEFAULT_IMAGES_DIR)).expanduser()
    ATTACHMENTS_DIR = Path(
        str(config.get("attachments_dir") or DEFAULT_ATTACHMENTS_DIR)
    ).expanduser()
    EXPORTS_DIR = Path(
        str(config.get("exports_dir") or (ARCHIVE_DIR / "Exports"))
    ).expanduser()
    AUTO_SAVE_INTERVAL_MS = (
        get_int_setting(
            config,
            "auto_save_seconds",
            DEFAULT_AUTO_SAVE_INTERVAL_SECONDS,
            minimum=10,
        )
        * 1000
    )
    AUTO_BACKUP_INTERVAL_DAYS = get_int_setting(
        config,
        "auto_backup_days",
        DEFAULT_AUTO_BACKUP_INTERVAL_DAYS,
        minimum=0,
    )


APP_CONFIG = load_app_config()
configure_storage_paths(APP_CONFIG)


class ArchiveDatabase:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.search_fts_available = False
        self.search_index_dirty = True
        self.create_tables()
        self.migrate_tables()
        self.seed_categories()

    def create_tables(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS main_categories (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                kind TEXT NOT NULL DEFAULT 'custom'
            );

            CREATE TABLE IF NOT EXISTS clinical_subcategories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS knowledge_subcategories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                main_category_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                UNIQUE (main_category_id, name),
                FOREIGN KEY (main_category_id) REFERENCES main_categories(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS clinical_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                main_category_id INTEGER NOT NULL DEFAULT 1,
                subcategory_id INTEGER NOT NULL,
                title TEXT NOT NULL DEFAULT '',
                cc TEXT NOT NULL,
                diagnosis TEXT NOT NULL,
                treatment_plan TEXT NOT NULL,
                other_notes TEXT NOT NULL DEFAULT '',
                learning_stage TEXT NOT NULL DEFAULT '작성중',
                is_favorite INTEGER NOT NULL DEFAULT 0,
                last_viewed_at TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                deleted_at TEXT,
                FOREIGN KEY (main_category_id) REFERENCES main_categories(id),
                FOREIGN KEY (subcategory_id) REFERENCES clinical_subcategories(id)
            );

            CREATE TABLE IF NOT EXISTS case_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER NOT NULL,
                file_path TEXT NOT NULL,
                original_filename TEXT,
                caption TEXT NOT NULL DEFAULT '',
                rotation INTEGER NOT NULL DEFAULT 0,
                markup_path TEXT,
                uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (case_id) REFERENCES clinical_cases(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS systemic_diseases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                main_category_id INTEGER NOT NULL DEFAULT 2,
                subcategory_id INTEGER,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                learning_stage TEXT NOT NULL DEFAULT '작성중',
                is_favorite INTEGER NOT NULL DEFAULT 0,
                last_viewed_at TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                deleted_at TEXT,
                FOREIGN KEY (main_category_id) REFERENCES main_categories(id)
            );

            CREATE TABLE IF NOT EXISTS hospital_management (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                main_category_id INTEGER NOT NULL DEFAULT 3,
                subcategory_id INTEGER,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                learning_stage TEXT NOT NULL DEFAULT '작성중',
                is_favorite INTEGER NOT NULL DEFAULT 0,
                last_viewed_at TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                deleted_at TEXT,
                FOREIGN KEY (main_category_id) REFERENCES main_categories(id)
            );

            CREATE TABLE IF NOT EXISTS custom_knowledge_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                main_category_id INTEGER NOT NULL,
                subcategory_id INTEGER,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                learning_stage TEXT NOT NULL DEFAULT '작성중',
                is_favorite INTEGER NOT NULL DEFAULT 0,
                last_viewed_at TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                deleted_at TEXT,
                FOREIGN KEY (main_category_id) REFERENCES main_categories(id),
                FOREIGN KEY (subcategory_id) REFERENCES knowledge_subcategories(id)
            );

            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS item_tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_kind TEXT NOT NULL,
                item_id INTEGER NOT NULL,
                tag_id INTEGER NOT NULL,
                UNIQUE (item_kind, item_id, tag_id),
                FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS item_attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_kind TEXT NOT NULL,
                item_id INTEGER NOT NULL,
                file_path TEXT NOT NULL,
                original_filename TEXT,
                file_category TEXT NOT NULL DEFAULT 'file',
                inline_token TEXT,
                inline_field TEXT,
                caption TEXT NOT NULL DEFAULT '',
                rotation INTEGER NOT NULL DEFAULT 0,
                markup_path TEXT,
                uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS learning_stage_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_kind TEXT NOT NULL,
                item_id INTEGER NOT NULL,
                category_name TEXT NOT NULL,
                item_title TEXT NOT NULL,
                old_stage TEXT,
                new_stage TEXT NOT NULL,
                changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS input_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_kind TEXT NOT NULL,
                name TEXT NOT NULL,
                subcategory_name TEXT,
                title TEXT,
                cc TEXT,
                diagnosis TEXT,
                treatment_plan TEXT,
                other_notes TEXT,
                content TEXT,
                tags TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (target_kind, name)
            );

            CREATE TABLE IF NOT EXISTS quick_phrases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                phrase TEXT NOT NULL,
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS form_drafts (
                draft_key TEXT PRIMARY KEY,
                item_kind TEXT NOT NULL,
                payload TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS saved_searches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                keyword TEXT NOT NULL DEFAULT '',
                learning_stage TEXT NOT NULL DEFAULT '',
                category_filter TEXT NOT NULL DEFAULT '',
                subcategory_filter TEXT NOT NULL DEFAULT '',
                tag_filter TEXT NOT NULL DEFAULT '',
                favorites_only INTEGER NOT NULL DEFAULT 0,
                sort_option TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        try:
            self.conn.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS search_index
                USING fts5(
                    kind UNINDEXED,
                    item_id UNINDEXED,
                    title,
                    body,
                    category,
                    subcategory,
                    tags,
                    attachments,
                    tokenize='unicode61'
                )
                """
            )
            self.search_fts_available = True
        except sqlite3.OperationalError:
            self.search_fts_available = False
        self.conn.commit()

    def migrate_tables(self) -> None:
        main_category_columns = {
            row["name"]
            for row in self.conn.execute("PRAGMA table_info(main_categories)").fetchall()
        }
        if "kind" not in main_category_columns:
            self.conn.execute(
                "ALTER TABLE main_categories ADD COLUMN kind TEXT NOT NULL DEFAULT 'custom'"
            )
        self.conn.execute("UPDATE main_categories SET kind = 'clinical' WHERE id = 1")
        self.conn.execute("UPDATE main_categories SET kind = 'disease' WHERE id = 2")
        self.conn.execute("UPDATE main_categories SET kind = 'management' WHERE id = 3")

        for table_name in (
            "clinical_cases",
            "systemic_diseases",
            "hospital_management",
            "custom_knowledge_items",
        ):
            columns = {
                row["name"]
                for row in self.conn.execute(f"PRAGMA table_info({table_name})").fetchall()
            }
            if "learning_stage" not in columns:
                self.conn.execute(
                    f"""
                    ALTER TABLE {table_name}
                    ADD COLUMN learning_stage TEXT NOT NULL DEFAULT '작성중'
                    """
                )
            if table_name == "clinical_cases" and "other_notes" not in columns:
                self.conn.execute(
                    """
                    ALTER TABLE clinical_cases
                    ADD COLUMN other_notes TEXT NOT NULL DEFAULT ''
                    """
                )
            if table_name == "clinical_cases" and "title" not in columns:
                self.conn.execute(
                    """
                    ALTER TABLE clinical_cases
                    ADD COLUMN title TEXT NOT NULL DEFAULT ''
                    """
                )
            if (
                table_name in {"systemic_diseases", "hospital_management"}
                and "subcategory_id" not in columns
            ):
                self.conn.execute(
                    f"ALTER TABLE {table_name} ADD COLUMN subcategory_id INTEGER"
                )
            if (
                table_name == "custom_knowledge_items"
                and "subcategory_id" not in columns
            ):
                self.conn.execute(
                    "ALTER TABLE custom_knowledge_items ADD COLUMN subcategory_id INTEGER"
                )
            if "deleted_at" not in columns:
                self.conn.execute(f"ALTER TABLE {table_name} ADD COLUMN deleted_at TEXT")
            if "is_favorite" not in columns:
                self.conn.execute(
                    f"ALTER TABLE {table_name} ADD COLUMN is_favorite INTEGER NOT NULL DEFAULT 0"
                )
            if "last_viewed_at" not in columns:
                self.conn.execute(f"ALTER TABLE {table_name} ADD COLUMN last_viewed_at TEXT")

        attachment_columns = {
            row["name"]
            for row in self.conn.execute("PRAGMA table_info(item_attachments)").fetchall()
        }
        if "inline_token" not in attachment_columns:
            self.conn.execute("ALTER TABLE item_attachments ADD COLUMN inline_token TEXT")
        if "inline_field" not in attachment_columns:
            self.conn.execute("ALTER TABLE item_attachments ADD COLUMN inline_field TEXT")
        if "caption" not in attachment_columns:
            self.conn.execute(
                "ALTER TABLE item_attachments ADD COLUMN caption TEXT NOT NULL DEFAULT ''"
            )
        if "rotation" not in attachment_columns:
            self.conn.execute(
                "ALTER TABLE item_attachments ADD COLUMN rotation INTEGER NOT NULL DEFAULT 0"
            )
        if "markup_path" not in attachment_columns:
            self.conn.execute("ALTER TABLE item_attachments ADD COLUMN markup_path TEXT")

        case_image_columns = {
            row["name"]
            for row in self.conn.execute("PRAGMA table_info(case_images)").fetchall()
        }
        if "caption" not in case_image_columns:
            self.conn.execute(
                "ALTER TABLE case_images ADD COLUMN caption TEXT NOT NULL DEFAULT ''"
            )
        if "rotation" not in case_image_columns:
            self.conn.execute(
                "ALTER TABLE case_images ADD COLUMN rotation INTEGER NOT NULL DEFAULT 0"
            )
        if "markup_path" not in case_image_columns:
            self.conn.execute("ALTER TABLE case_images ADD COLUMN markup_path TEXT")
        self.conn.commit()

    def seed_categories(self) -> None:
        self.conn.executemany(
            "INSERT OR IGNORE INTO main_categories (id, name, kind) VALUES (?, ?, ?)",
            MAIN_CATEGORIES,
        )
        self.conn.executemany(
            "INSERT OR IGNORE INTO clinical_subcategories (name) VALUES (?)",
            [(name,) for name in CLINICAL_SUBCATEGORIES],
        )
        for category_id in (2, 3):
            self.conn.execute(
                """
                INSERT OR IGNORE INTO knowledge_subcategories (main_category_id, name)
                VALUES (?, ?)
                """,
                (category_id, DEFAULT_KNOWLEDGE_SUBCATEGORY),
            )
        self.conn.commit()
        self.assign_default_knowledge_subcategories()
        self.seed_input_helpers()
        self.conn.commit()

    def assign_default_knowledge_subcategories(self) -> None:
        for table_name, category_id in (
            ("systemic_diseases", 2),
            ("hospital_management", 3),
        ):
            default_row = self.conn.execute(
                """
                SELECT id
                FROM knowledge_subcategories
                WHERE main_category_id = ? AND name = ?
                """,
                (category_id, DEFAULT_KNOWLEDGE_SUBCATEGORY),
            ).fetchone()
            if default_row is None:
                continue
            self.conn.execute(
                f"""
                UPDATE {table_name}
                   SET subcategory_id = ?
                 WHERE subcategory_id IS NULL
                """,
                (int(default_row["id"]),),
            )
        self.conn.commit()

    def seed_input_helpers(self) -> None:
        seeded = self.conn.execute(
            "SELECT value FROM app_settings WHERE key = 'input_helpers_seeded'"
        ).fetchone()
        if seeded and seeded["value"] == "1":
            return

        templates = [
            {
                "target_kind": "clinical",
                "name": "임플란트 증례 템플릿",
                "subcategory_name": "보철",
                "title": "",
                "cc": (
                    "주소:\n"
                    "- \n\n"
                    "확인사항:\n"
                    "- 전신질환:\n"
                    "- 복용약:\n"
                    "- 흡연:"
                ),
                "diagnosis": (
                    "결손 부위:\n"
                    "- \n\n"
                    "골 상태:\n"
                    "- \n\n"
                    "보철 공간 및 교합:\n"
                    "- "
                ),
                "treatment_plan": (
                    "1. 파노라마/CBCT 및 구강스캔 확인\n"
                    "2. 임플란트 식립 위치와 직경/길이 계획\n"
                    "3. 필요 시 GBR 또는 상악동 처치 검토\n"
                    "4. 임시 보철 및 최종 보철 계획\n"
                    "5. 유지관리 주기 설정"
                ),
                "other_notes": (
                    "설명/동의:\n"
                    "- 수술 과정, 부작용, 예후 설명\n\n"
                    "다음 내원:\n"
                    "- "
                ),
                "content": "",
                "tags": "임플란트, 보철",
            },
            {
                "target_kind": "clinical",
                "name": "근관치료 템플릿",
                "subcategory_name": "보존",
                "title": "",
                "cc": (
                    "주소:\n"
                    "- 통증 양상:\n"
                    "- 냉/온 자극:\n"
                    "- 타진/교합통:"
                ),
                "diagnosis": (
                    "치아 번호:\n"
                    "- \n\n"
                    "진단:\n"
                    "- \n\n"
                    "방사선 소견:\n"
                    "- "
                ),
                "treatment_plan": (
                    "1. 러버댐 방습\n"
                    "2. 근관장 측정 및 근관 성형\n"
                    "3. NaOCl/EDTA 세척\n"
                    "4. 근관 충전\n"
                    "5. 최종 수복 계획 수립"
                ),
                "other_notes": (
                    "주의사항:\n"
                    "- 치료 중 통증 가능성 설명\n"
                    "- 필요 시 약 처방 검토\n\n"
                    "다음 내원:\n"
                    "- "
                ),
                "content": "",
                "tags": "근관치료, 보존",
            },
            {
                "target_kind": "knowledge",
                "name": "지식 노트 기본 템플릿",
                "subcategory_name": DEFAULT_KNOWLEDGE_SUBCATEGORY,
                "title": "",
                "cc": "",
                "diagnosis": "",
                "treatment_plan": "",
                "other_notes": "",
                "content": (
                    "핵심 요약:\n"
                    "- \n\n"
                    "임상/업무 적용:\n"
                    "- \n\n"
                    "주의할 점:\n"
                    "- \n\n"
                    "추가로 확인할 자료:\n"
                    "- "
                ),
                "tags": "",
            },
        ]

        for template in templates:
            self.conn.execute(
                """
                INSERT OR IGNORE INTO input_templates
                    (
                        target_kind, name, subcategory_name, title, cc,
                        diagnosis, treatment_plan, other_notes, content, tags
                    )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    template["target_kind"],
                    template["name"],
                    template["subcategory_name"],
                    template["title"],
                    template["cc"],
                    template["diagnosis"],
                    template["treatment_plan"],
                    template["other_notes"],
                    template["content"],
                    template["tags"],
                ),
            )

        phrases = [
            (10, "치료 설명 완료", "환자에게 치료 과정, 대안, 예후 및 주의사항을 설명함."),
            (20, "전신질환 확인", "전신질환, 복용약, 알레르기 여부 확인 필요."),
            (30, "방사선 재평가", "방사선 사진과 임상 소견을 함께 재평가하기로 함."),
            (40, "구강위생 교육", "구강위생관리 방법을 설명하고 자가관리 필요성을 교육함."),
            (50, "다음 내원 확인", "다음 내원 시 증상 변화와 치료 반응을 확인하기로 함."),
        ]
        self.conn.executemany(
            """
            INSERT OR IGNORE INTO quick_phrases (sort_order, name, phrase)
            VALUES (?, ?, ?)
            """,
            phrases,
        )
        self.conn.execute(
            """
            INSERT OR REPLACE INTO app_settings (key, value)
            VALUES ('input_helpers_seeded', '1')
            """
        )

    def get_app_setting(self, key: str, default: str = "") -> str:
        row = self.conn.execute(
            "SELECT value FROM app_settings WHERE key = ?",
            (key,),
        ).fetchone()
        return str(row["value"]) if row else default

    def set_app_setting(self, key: str, value: str) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO app_settings (key, value)
            VALUES (?, ?)
            """,
            (key, value),
        )
        self.conn.commit()

    def delete_app_setting(self, key: str) -> None:
        self.conn.execute("DELETE FROM app_settings WHERE key = ?", (key,))
        self.conn.commit()

    @staticmethod
    def make_item_kind(category_id: int, category_kind: str) -> str:
        if category_kind in SYSTEM_CATEGORY_KINDS:
            return category_kind
        return f"custom_{category_id}"

    @staticmethod
    def get_custom_category_id(kind: str) -> int | None:
        if not kind.startswith("custom_"):
            return None
        try:
            return int(kind.removeprefix("custom_"))
        except ValueError:
            return None

    def get_main_categories(self) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT id, name, kind
            FROM main_categories
            ORDER BY
                CASE id
                    WHEN 1 THEN 1
                    WHEN 2 THEN 2
                    WHEN 3 THEN 3
                    ELSE 4
                END,
                id
            """
        ).fetchall()
        return [
            {
                "id": int(row["id"]),
                "name": row["name"],
                "category_kind": row["kind"],
                "kind": self.make_item_kind(int(row["id"]), row["kind"]),
            }
            for row in rows
        ]

    def get_main_category_by_kind(self, kind: str) -> dict | None:
        if kind in SYSTEM_CATEGORY_KINDS:
            row = self.conn.execute(
                "SELECT id, name, kind FROM main_categories WHERE kind = ?",
                (kind,),
            ).fetchone()
        else:
            category_id = self.get_custom_category_id(kind)
            if category_id is None:
                return None
            row = self.conn.execute(
                "SELECT id, name, kind FROM main_categories WHERE id = ?",
                (category_id,),
            ).fetchone()

        if row is None:
            return None
        return {
            "id": int(row["id"]),
            "name": row["name"],
            "category_kind": row["kind"],
            "kind": self.make_item_kind(int(row["id"]), row["kind"]),
        }

    def get_main_category_id_for_kind(self, kind: str) -> int:
        category = self.get_main_category_by_kind(kind)
        if category is None:
            raise ValueError("마스터 카테고리를 찾을 수 없습니다.")
        return int(category["id"])

    def get_knowledge_table_info(self, kind: str) -> tuple[str, int]:
        if kind == "disease":
            return "systemic_diseases", 2
        if kind == "management":
            return "hospital_management", 3

        category_id = self.get_custom_category_id(kind)
        if category_id is not None:
            return "custom_knowledge_items", category_id

        raise ValueError(f"Unknown knowledge item kind: {kind}")

    def get_main_category_overview(self) -> list[dict]:
        overview: list[dict] = []
        for category in self.get_main_categories():
            category_id = int(category["id"])
            kind = category["kind"]
            if kind == "clinical":
                item_count = self.conn.execute(
                    "SELECT COUNT(*) AS item_count FROM clinical_cases"
                ).fetchone()
                subcategory_count = self.conn.execute(
                    "SELECT COUNT(*) AS subcategory_count FROM clinical_subcategories"
                ).fetchone()
            elif kind in {"disease", "management"}:
                table_name, _category_id = self.get_knowledge_table_info(kind)
                item_count = self.conn.execute(
                    f"""
                    SELECT COUNT(*) AS item_count
                    FROM {table_name}
                    WHERE main_category_id = ?
                    """,
                    (category_id,),
                ).fetchone()
                subcategory_count = self.conn.execute(
                    """
                    SELECT COUNT(*) AS subcategory_count
                    FROM knowledge_subcategories
                    WHERE main_category_id = ?
                    """,
                    (category_id,),
                ).fetchone()
            else:
                item_count = self.conn.execute(
                    """
                    SELECT COUNT(*) AS item_count
                    FROM custom_knowledge_items
                    WHERE main_category_id = ?
                    """,
                    (category_id,),
                ).fetchone()
                subcategory_count = self.conn.execute(
                    """
                    SELECT COUNT(*) AS subcategory_count
                    FROM knowledge_subcategories
                    WHERE main_category_id = ?
                    """,
                    (category_id,),
                ).fetchone()

            overview.append(
                {
                    **category,
                    "item_count": int(item_count["item_count"] or 0),
                    "subcategory_count": int(subcategory_count["subcategory_count"] or 0),
                }
            )
        return overview

    def add_main_category(self, name: str) -> dict:
        normalized_name = self.normalize_category_name(name)
        existing_row = self.conn.execute(
            "SELECT id FROM main_categories WHERE name = ? COLLATE NOCASE",
            (normalized_name,),
        ).fetchone()
        if existing_row is not None:
            raise ValueError("이미 같은 이름의 마스터 카테고리가 있습니다.")

        cursor = self.conn.execute(
            "INSERT INTO main_categories (name, kind) VALUES (?, 'custom')",
            (normalized_name,),
        )
        category_id = int(cursor.lastrowid)
        self.conn.execute(
            """
            INSERT INTO knowledge_subcategories (main_category_id, name)
            VALUES (?, ?)
            """,
            (category_id, DEFAULT_KNOWLEDGE_SUBCATEGORY),
        )
        self.conn.commit()
        return {
            "id": category_id,
            "name": normalized_name,
            "category_kind": "custom",
            "kind": self.make_item_kind(category_id, "custom"),
        }

    def rename_main_category(self, category_id: int, new_name: str) -> str:
        normalized_name = self.normalize_category_name(new_name)
        current_row = self.conn.execute(
            "SELECT id, name FROM main_categories WHERE id = ?",
            (category_id,),
        ).fetchone()
        if current_row is None:
            raise ValueError("수정할 마스터 카테고리를 찾을 수 없습니다.")

        existing_row = self.conn.execute(
            "SELECT id FROM main_categories WHERE name = ? COLLATE NOCASE",
            (normalized_name,),
        ).fetchone()
        if existing_row is not None and int(existing_row["id"]) != category_id:
            raise ValueError("이미 같은 이름의 마스터 카테고리가 있습니다.")

        self.conn.execute(
            "UPDATE main_categories SET name = ? WHERE id = ?",
            (normalized_name, category_id),
        )
        self.conn.commit()
        return normalized_name

    def delete_main_category(self, category_id: int) -> str:
        row = self.conn.execute(
            "SELECT id, name, kind FROM main_categories WHERE id = ?",
            (category_id,),
        ).fetchone()
        if row is None:
            raise ValueError("삭제할 마스터 카테고리를 찾을 수 없습니다.")

        if row["kind"] in SYSTEM_CATEGORY_KINDS:
            raise ValueError("기본 마스터 카테고리는 삭제할 수 없습니다.")

        item_count = self.conn.execute(
            """
            SELECT COUNT(*) AS item_count
            FROM custom_knowledge_items
            WHERE main_category_id = ?
            """,
            (category_id,),
        ).fetchone()
        if item_count is not None and int(item_count["item_count"] or 0) > 0:
            raise ValueError("저장된 항목이 있는 마스터 카테고리는 삭제할 수 없습니다.")

        deleted_name = row["name"]
        self.conn.execute(
            "DELETE FROM knowledge_subcategories WHERE main_category_id = ?",
            (category_id,),
        )
        self.conn.execute("DELETE FROM main_categories WHERE id = ?", (category_id,))
        self.conn.commit()
        return deleted_name

    def get_subcategories(self) -> list[str]:
        rows = self.conn.execute(
            "SELECT name FROM clinical_subcategories ORDER BY id"
        ).fetchall()
        return [row["name"] for row in rows]

    def get_subcategory_overview(self) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT
                s.id,
                s.name,
                COUNT(c.id) AS case_count
            FROM clinical_subcategories s
            LEFT JOIN clinical_cases c ON c.subcategory_id = s.id
            GROUP BY s.id, s.name
            ORDER BY s.id
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def get_subcategory_id(self, name: str) -> int:
        row = self.conn.execute(
            "SELECT id FROM clinical_subcategories WHERE name = ?",
            (name,),
        ).fetchone()
        if row is None:
            raise ValueError(f"Unknown clinical subcategory: {name}")
        return int(row["id"])

    @staticmethod
    def normalize_category_name(name: str) -> str:
        normalized = " ".join((name or "").split())
        if not normalized:
            raise ValueError("분류 이름을 입력해 주세요.")
        if len(normalized) > 30:
            raise ValueError("분류 이름은 30자 이내로 입력해 주세요.")
        return normalized

    def add_subcategory(self, name: str) -> str:
        normalized_name = self.normalize_category_name(name)
        existing_row = self.conn.execute(
            "SELECT name FROM clinical_subcategories WHERE name = ? COLLATE NOCASE",
            (normalized_name,),
        ).fetchone()
        if existing_row is not None:
            raise ValueError("이미 같은 이름의 분류가 있습니다.")

        self.conn.execute(
            "INSERT INTO clinical_subcategories (name) VALUES (?)",
            (normalized_name,),
        )
        self.conn.commit()
        return normalized_name

    def rename_subcategory(self, subcategory_id: int, new_name: str) -> str:
        normalized_name = self.normalize_category_name(new_name)
        current_row = self.conn.execute(
            "SELECT id, name FROM clinical_subcategories WHERE id = ?",
            (subcategory_id,),
        ).fetchone()
        if current_row is None:
            raise ValueError("수정할 분류를 찾을 수 없습니다.")

        existing_row = self.conn.execute(
            "SELECT id FROM clinical_subcategories WHERE name = ? COLLATE NOCASE",
            (normalized_name,),
        ).fetchone()
        if existing_row is not None and int(existing_row["id"]) != subcategory_id:
            raise ValueError("이미 같은 이름의 분류가 있습니다.")

        self.conn.execute(
            "UPDATE clinical_subcategories SET name = ? WHERE id = ?",
            (normalized_name, subcategory_id),
        )
        self.conn.commit()
        self.mark_search_index_dirty()
        return normalized_name

    def delete_subcategory(self, subcategory_id: int) -> str:
        row = self.conn.execute(
            """
            SELECT
                s.id,
                s.name,
                COUNT(c.id) AS case_count
            FROM clinical_subcategories s
            LEFT JOIN clinical_cases c ON c.subcategory_id = s.id
            WHERE s.id = ?
            GROUP BY s.id, s.name
            """,
            (subcategory_id,),
        ).fetchone()
        if row is None:
            raise ValueError("삭제할 분류를 찾을 수 없습니다.")

        if int(row["case_count"] or 0) > 0:
            raise ValueError("저장된 임상증례가 있는 분류는 삭제할 수 없습니다.")

        total_count = self.conn.execute(
            "SELECT COUNT(*) AS total_count FROM clinical_subcategories"
        ).fetchone()
        if total_count is not None and int(total_count["total_count"] or 0) <= 1:
            raise ValueError("최소 1개의 임상증례 분류는 남아 있어야 합니다.")

        deleted_name = row["name"]
        self.conn.execute(
            "DELETE FROM clinical_subcategories WHERE id = ?",
            (subcategory_id,),
        )
        self.conn.commit()
        return deleted_name

    def get_subcategories_for_kind(self, kind: str) -> list[str]:
        if kind == "clinical":
            return self.get_subcategories()

        category_id = self.get_main_category_id_for_kind(kind)
        rows = self.conn.execute(
            """
            SELECT name
            FROM knowledge_subcategories
            WHERE main_category_id = ?
            ORDER BY id
            """,
            (category_id,),
        ).fetchall()
        return [row["name"] for row in rows]

    def get_subcategory_id_for_kind(self, kind: str, name: str) -> int:
        if kind == "clinical":
            return self.get_subcategory_id(name)

        category_id = self.get_main_category_id_for_kind(kind)
        row = self.conn.execute(
            """
            SELECT id
            FROM knowledge_subcategories
            WHERE main_category_id = ? AND name = ?
            """,
            (category_id, name),
        ).fetchone()
        if row is None:
            raise ValueError(f"Unknown subcategory: {name}")
        return int(row["id"])

    def get_subcategory_item_count(self, main_category_id: int, subcategory_id: int) -> int:
        category = self.conn.execute(
            "SELECT kind FROM main_categories WHERE id = ?",
            (main_category_id,),
        ).fetchone()
        if category is None:
            raise ValueError("마스터 카테고리를 찾을 수 없습니다.")

        if category["kind"] == "clinical":
            row = self.conn.execute(
                "SELECT COUNT(*) AS item_count FROM clinical_cases WHERE subcategory_id = ?",
                (subcategory_id,),
            ).fetchone()
        elif category["kind"] == "disease":
            row = self.conn.execute(
                "SELECT COUNT(*) AS item_count FROM systemic_diseases WHERE subcategory_id = ?",
                (subcategory_id,),
            ).fetchone()
        elif category["kind"] == "management":
            row = self.conn.execute(
                "SELECT COUNT(*) AS item_count FROM hospital_management WHERE subcategory_id = ?",
                (subcategory_id,),
            ).fetchone()
        else:
            row = self.conn.execute(
                """
                SELECT COUNT(*) AS item_count
                FROM custom_knowledge_items
                WHERE main_category_id = ? AND subcategory_id = ?
                """,
                (main_category_id, subcategory_id),
            ).fetchone()
        return int(row["item_count"] or 0)

    def get_subcategory_overview_for_main_category(self, main_category_id: int) -> list[dict]:
        category = self.conn.execute(
            "SELECT id, kind FROM main_categories WHERE id = ?",
            (main_category_id,),
        ).fetchone()
        if category is None:
            return []

        if category["kind"] == "clinical":
            rows = self.conn.execute(
                """
                SELECT
                    s.id,
                    s.name,
                    COUNT(c.id) AS item_count
                FROM clinical_subcategories s
                LEFT JOIN clinical_cases c ON c.subcategory_id = s.id
                GROUP BY s.id, s.name
                ORDER BY s.id
                """
            ).fetchall()
            return [dict(row) for row in rows]

        count_table = {
            "disease": "systemic_diseases",
            "management": "hospital_management",
        }.get(category["kind"], "custom_knowledge_items")

        if category["kind"] in {"disease", "management"}:
            rows = self.conn.execute(
                f"""
                SELECT
                    s.id,
                    s.name,
                    COUNT(items.id) AS item_count
                FROM knowledge_subcategories s
                LEFT JOIN {count_table} items
                    ON items.subcategory_id = s.id
                   AND items.main_category_id = s.main_category_id
                WHERE s.main_category_id = ?
                GROUP BY s.id, s.name
                ORDER BY s.id
                """,
                (main_category_id,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                """
                SELECT
                    s.id,
                    s.name,
                    COUNT(items.id) AS item_count
                FROM knowledge_subcategories s
                LEFT JOIN custom_knowledge_items items
                    ON items.subcategory_id = s.id
                   AND items.main_category_id = s.main_category_id
                WHERE s.main_category_id = ?
                GROUP BY s.id, s.name
                ORDER BY s.id
                """,
                (main_category_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def add_subcategory_for_main_category(self, main_category_id: int, name: str) -> str:
        normalized_name = self.normalize_category_name(name)
        category = self.conn.execute(
            "SELECT kind FROM main_categories WHERE id = ?",
            (main_category_id,),
        ).fetchone()
        if category is None:
            raise ValueError("마스터 카테고리를 찾을 수 없습니다.")

        if category["kind"] == "clinical":
            return self.add_subcategory(normalized_name)

        existing_row = self.conn.execute(
            """
            SELECT id
            FROM knowledge_subcategories
            WHERE main_category_id = ? AND name = ? COLLATE NOCASE
            """,
            (main_category_id, normalized_name),
        ).fetchone()
        if existing_row is not None:
            raise ValueError("이미 같은 이름의 하위 카테고리가 있습니다.")

        self.conn.execute(
            """
            INSERT INTO knowledge_subcategories (main_category_id, name)
            VALUES (?, ?)
            """,
            (main_category_id, normalized_name),
        )
        self.conn.commit()
        return normalized_name

    def rename_subcategory_for_main_category(
        self,
        main_category_id: int,
        subcategory_id: int,
        new_name: str,
    ) -> str:
        normalized_name = self.normalize_category_name(new_name)
        category = self.conn.execute(
            "SELECT kind FROM main_categories WHERE id = ?",
            (main_category_id,),
        ).fetchone()
        if category is None:
            raise ValueError("마스터 카테고리를 찾을 수 없습니다.")

        if category["kind"] == "clinical":
            return self.rename_subcategory(subcategory_id, normalized_name)

        current_row = self.conn.execute(
            """
            SELECT id
            FROM knowledge_subcategories
            WHERE id = ? AND main_category_id = ?
            """,
            (subcategory_id, main_category_id),
        ).fetchone()
        if current_row is None:
            raise ValueError("수정할 하위 카테고리를 찾을 수 없습니다.")

        existing_row = self.conn.execute(
            """
            SELECT id
            FROM knowledge_subcategories
            WHERE main_category_id = ? AND name = ? COLLATE NOCASE
            """,
            (main_category_id, normalized_name),
        ).fetchone()
        if existing_row is not None and int(existing_row["id"]) != subcategory_id:
            raise ValueError("이미 같은 이름의 하위 카테고리가 있습니다.")

        self.conn.execute(
            "UPDATE knowledge_subcategories SET name = ? WHERE id = ?",
            (normalized_name, subcategory_id),
        )
        self.conn.commit()
        return normalized_name

    def delete_subcategory_for_main_category(
        self,
        main_category_id: int,
        subcategory_id: int,
    ) -> str:
        category = self.conn.execute(
            "SELECT kind FROM main_categories WHERE id = ?",
            (main_category_id,),
        ).fetchone()
        if category is None:
            raise ValueError("마스터 카테고리를 찾을 수 없습니다.")

        if category["kind"] == "clinical":
            return self.delete_subcategory(subcategory_id)

        row = self.conn.execute(
            """
            SELECT id, name
            FROM knowledge_subcategories
            WHERE id = ? AND main_category_id = ?
            """,
            (subcategory_id, main_category_id),
        ).fetchone()
        if row is None:
            raise ValueError("삭제할 하위 카테고리를 찾을 수 없습니다.")

        if self.get_subcategory_item_count(main_category_id, subcategory_id) > 0:
            raise ValueError("저장된 항목이 있는 하위 카테고리는 삭제할 수 없습니다.")

        total_count = self.conn.execute(
            """
            SELECT COUNT(*) AS total_count
            FROM knowledge_subcategories
            WHERE main_category_id = ?
            """,
            (main_category_id,),
        ).fetchone()
        if total_count is not None and int(total_count["total_count"] or 0) <= 1:
            raise ValueError("최소 1개의 하위 카테고리는 남아 있어야 합니다.")

        deleted_name = row["name"]
        self.conn.execute(
            "DELETE FROM knowledge_subcategories WHERE id = ?",
            (subcategory_id,),
        )
        self.conn.commit()
        return deleted_name

    @staticmethod
    def normalize_tags(tag_text: str) -> list[str]:
        tags: list[str] = []
        seen: set[str] = set()
        for part in re.split(r"[,，;；\n]+", tag_text or ""):
            tag = part.strip().lstrip("#").strip()
            if not tag:
                continue
            key = tag.casefold()
            if key in seen:
                continue
            tags.append(tag)
            seen.add(key)
        return tags

    def get_tags_for_item(self, kind: str, item_id: int) -> list[str]:
        rows = self.conn.execute(
            """
            SELECT t.name
            FROM item_tags it
            JOIN tags t ON it.tag_id = t.id
            WHERE it.item_kind = ? AND it.item_id = ?
            ORDER BY t.name COLLATE NOCASE
            """,
            (kind, item_id),
        ).fetchall()
        return [row["name"] for row in rows]

    def set_tags_for_item(self, kind: str, item_id: int, tag_text: str) -> None:
        tags = self.normalize_tags(tag_text)
        self.conn.execute(
            "DELETE FROM item_tags WHERE item_kind = ? AND item_id = ?",
            (kind, item_id),
        )

        for tag in tags:
            self.conn.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag,))
            tag_row = self.conn.execute(
                "SELECT id FROM tags WHERE name = ?",
                (tag,),
            ).fetchone()
            if tag_row is None:
                continue
            self.conn.execute(
                """
                INSERT OR IGNORE INTO item_tags (item_kind, item_id, tag_id)
                VALUES (?, ?, ?)
                """,
                (kind, item_id, int(tag_row["id"])),
            )

        self.cleanup_unused_tags()
        self.conn.commit()
        self.mark_search_index_dirty()

    def delete_tags_for_item(self, kind: str, item_id: int) -> None:
        self.conn.execute(
            "DELETE FROM item_tags WHERE item_kind = ? AND item_id = ?",
            (kind, item_id),
        )
        self.cleanup_unused_tags()
        self.mark_search_index_dirty()

    def cleanup_unused_tags(self) -> None:
        self.conn.execute(
            """
            DELETE FROM tags
            WHERE id NOT IN (
                SELECT DISTINCT tag_id
                FROM item_tags
            )
            """
        )

    def mark_search_index_dirty(self) -> None:
        self.search_index_dirty = True

    def refresh_search_index_if_needed(self) -> None:
        if not self.search_fts_available or not self.search_index_dirty:
            return
        self.rebuild_search_index()

    def rebuild_search_index(self) -> None:
        if not self.search_fts_available:
            return

        self.conn.execute("DELETE FROM search_index")

        for document in self.iter_search_documents():
            self.conn.execute(
                """
                INSERT INTO search_index
                    (kind, item_id, title, body, category, subcategory, tags, attachments)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    document["kind"],
                    document["item_id"],
                    document["title"],
                    document["body"],
                    document["category"],
                    document["subcategory"],
                    document["tags"],
                    document["attachments"],
                ),
            )

        self.conn.commit()
        self.search_index_dirty = False

    def iter_search_documents(self) -> list[dict]:
        documents: list[dict] = []
        main_categories = self.get_main_categories()
        clinical_category = next(
            (category for category in main_categories if category["kind"] == "clinical"),
            {"name": "임상증례"},
        )

        clinical_rows = self.conn.execute(
            """
            SELECT c.id, s.name AS subcategory, c.title, c.cc, c.diagnosis,
                   c.treatment_plan, c.other_notes, c.learning_stage
            FROM clinical_cases c
            JOIN clinical_subcategories s ON c.subcategory_id = s.id
            WHERE c.deleted_at IS NULL
            """
        ).fetchall()
        for row in clinical_rows:
            item_id = int(row["id"])
            tags = ", ".join(self.get_tags_for_item("clinical", item_id))
            title = self.make_case_title(row)
            body = "\n".join(
                [
                    title,
                    row["cc"] or "",
                    row["diagnosis"] or "",
                    row["treatment_plan"] or "",
                    row["other_notes"] or "",
                    row["learning_stage"] or "",
                ]
            )
            documents.append(
                {
                    "kind": "clinical",
                    "item_id": item_id,
                    "title": title,
                    "body": body,
                    "category": clinical_category["name"],
                    "subcategory": row["subcategory"] or "",
                    "tags": tags,
                    "attachments": self.get_attachment_search_text("clinical", item_id),
                }
            )

        for category in main_categories:
            kind = category["kind"]
            if kind == "clinical":
                continue

            table_name, category_id = self.get_knowledge_table_info(kind)
            rows = self.conn.execute(
                f"""
                SELECT items.id, items.title, items.content, items.learning_stage,
                       COALESCE(s.name, ?) AS subcategory
                FROM {table_name} items
                LEFT JOIN knowledge_subcategories s ON s.id = items.subcategory_id
                WHERE items.main_category_id = ?
                  AND items.deleted_at IS NULL
                """,
                (DEFAULT_KNOWLEDGE_SUBCATEGORY, category_id),
            ).fetchall()
            for row in rows:
                item_id = int(row["id"])
                documents.append(
                    {
                        "kind": kind,
                        "item_id": item_id,
                        "title": row["title"] or "제목 없음",
                        "body": "\n".join(
                            [
                                row["content"] or "",
                                row["learning_stage"] or "",
                            ]
                        ),
                        "category": category["name"],
                        "subcategory": row["subcategory"] or DEFAULT_KNOWLEDGE_SUBCATEGORY,
                        "tags": ", ".join(self.get_tags_for_item(kind, item_id)),
                        "attachments": self.get_attachment_search_text(kind, item_id),
                    }
                )

        return documents

    def get_attachment_search_text(self, kind: str, item_id: int) -> str:
        parts: list[str] = []
        rows = self.conn.execute(
            """
            SELECT file_path, original_filename, file_category, caption
            FROM item_attachments
            WHERE item_kind = ? AND item_id = ?
            """,
            (kind, item_id),
        ).fetchall()
        for row in rows:
            parts.extend(
                [
                    row["original_filename"] or "",
                    Path(row["file_path"]).name if row["file_path"] else "",
                    row["caption"] or "",
                    row["file_category"] or "",
                ]
            )

        if kind == "clinical":
            legacy_rows = self.conn.execute(
                """
                SELECT file_path, original_filename, caption
                FROM case_images
                WHERE case_id = ?
                """,
                (item_id,),
            ).fetchall()
            for row in legacy_rows:
                parts.extend(
                    [
                        row["original_filename"] or "",
                        Path(row["file_path"]).name if row["file_path"] else "",
                        row["caption"] or "",
                        "image",
                    ]
                )

        return "\n".join(part for part in parts if part)

    def get_saved_searches(self) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT id, name, keyword, learning_stage, category_filter,
                   subcategory_filter, tag_filter, favorites_only, sort_option,
                   created_at, updated_at
            FROM saved_searches
            ORDER BY name COLLATE NOCASE
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def save_search_filter(
        self,
        name: str,
        keyword: str,
        learning_stage: str,
        category_filter: str,
        subcategory_filter: str,
        tag_filter: str,
        favorites_only: bool,
        sort_option: str,
    ) -> str:
        normalized_name = " ".join((name or "").split())
        if not normalized_name:
            raise ValueError("저장할 검색 조건 이름을 입력해 주세요.")

        existing = self.conn.execute(
            "SELECT id FROM saved_searches WHERE name = ? COLLATE NOCASE",
            (normalized_name,),
        ).fetchone()
        values = (
            normalized_name,
            keyword or "",
            learning_stage or "",
            category_filter or "",
            subcategory_filter or "",
            tag_filter or "",
            1 if favorites_only else 0,
            sort_option or "",
        )
        if existing:
            self.conn.execute(
                """
                UPDATE saved_searches
                   SET name = ?,
                       keyword = ?,
                       learning_stage = ?,
                       category_filter = ?,
                       subcategory_filter = ?,
                       tag_filter = ?,
                       favorites_only = ?,
                       sort_option = ?,
                       updated_at = CURRENT_TIMESTAMP
                 WHERE id = ?
                """,
                (*values, int(existing["id"])),
            )
        else:
            self.conn.execute(
                """
                INSERT INTO saved_searches
                    (
                        name, keyword, learning_stage, category_filter,
                        subcategory_filter, tag_filter, favorites_only, sort_option
                    )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                values,
            )
        self.conn.commit()
        return normalized_name

    def delete_saved_search(self, search_id: int) -> None:
        self.conn.execute("DELETE FROM saved_searches WHERE id = ?", (search_id,))
        self.conn.commit()

    def get_tag_overview(self) -> list[dict]:
        self.cleanup_unused_tags()
        self.conn.commit()
        rows = self.conn.execute(
            """
            SELECT
                t.id,
                t.name,
                COUNT(it.id) AS total_count,
                SUM(CASE WHEN it.item_kind = 'clinical' THEN 1 ELSE 0 END) AS clinical_count,
                SUM(CASE WHEN it.item_kind = 'disease' THEN 1 ELSE 0 END) AS disease_count,
                SUM(CASE WHEN it.item_kind = 'management' THEN 1 ELSE 0 END) AS management_count,
                SUM(
                    CASE
                        WHEN it.item_kind NOT IN ('clinical', 'disease', 'management')
                        THEN 1
                        ELSE 0
                    END
                ) AS custom_count
            FROM tags t
            LEFT JOIN item_tags it ON it.tag_id = t.id
            GROUP BY t.id, t.name
            ORDER BY t.name COLLATE NOCASE
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def rename_tag(self, tag_id: int, new_name: str) -> str:
        normalized_tags = self.normalize_tags(new_name)
        if not normalized_tags:
            raise ValueError("새 태그 이름을 입력해 주세요.")

        normalized_name = normalized_tags[0]
        current_row = self.conn.execute(
            "SELECT id, name FROM tags WHERE id = ?",
            (tag_id,),
        ).fetchone()
        if current_row is None:
            raise ValueError("수정할 태그를 찾을 수 없습니다.")

        existing_row = self.conn.execute(
            "SELECT id, name FROM tags WHERE name = ? COLLATE NOCASE",
            (normalized_name,),
        ).fetchone()

        if existing_row and int(existing_row["id"]) != tag_id:
            target_id = int(existing_row["id"])
            self.conn.execute(
                """
                INSERT OR IGNORE INTO item_tags (item_kind, item_id, tag_id)
                SELECT item_kind, item_id, ?
                FROM item_tags
                WHERE tag_id = ?
                """,
                (target_id, tag_id),
            )
            self.conn.execute("DELETE FROM item_tags WHERE tag_id = ?", (tag_id,))
            self.conn.execute("DELETE FROM tags WHERE id = ?", (tag_id,))
            normalized_name = existing_row["name"]
        else:
            self.conn.execute(
                "UPDATE tags SET name = ? WHERE id = ?",
                (normalized_name, tag_id),
            )

        self.cleanup_unused_tags()
        self.conn.commit()
        self.mark_search_index_dirty()
        return normalized_name

    def delete_tag(self, tag_id: int) -> None:
        self.conn.execute("DELETE FROM item_tags WHERE tag_id = ?", (tag_id,))
        self.conn.execute("DELETE FROM tags WHERE id = ?", (tag_id,))
        self.cleanup_unused_tags()
        self.conn.commit()
        self.mark_search_index_dirty()

    @staticmethod
    def normalize_helper_name(name: str) -> str:
        normalized = " ".join((name or "").split())
        if not normalized:
            raise ValueError("이름을 입력해 주세요.")
        return normalized

    def get_input_templates(self, target_kind: str) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT id, target_kind, name, subcategory_name, title, cc,
                   diagnosis, treatment_plan, other_notes, content, tags,
                   created_at, updated_at
            FROM input_templates
            WHERE target_kind = ?
            ORDER BY name COLLATE NOCASE
            """,
            (target_kind,),
        ).fetchall()
        return [dict(row) for row in rows]

    def get_input_template_by_name(
        self,
        target_kind: str,
        name: str,
    ) -> dict | None:
        row = self.conn.execute(
            """
            SELECT id, target_kind, name, subcategory_name, title, cc,
                   diagnosis, treatment_plan, other_notes, content, tags,
                   created_at, updated_at
            FROM input_templates
            WHERE target_kind = ? AND name = ?
            """,
            (target_kind, name),
        ).fetchone()
        return dict(row) if row else None

    def get_input_template(self, template_id: int) -> dict | None:
        row = self.conn.execute(
            """
            SELECT id, target_kind, name, subcategory_name, title, cc,
                   diagnosis, treatment_plan, other_notes, content, tags,
                   created_at, updated_at
            FROM input_templates
            WHERE id = ?
            """,
            (template_id,),
        ).fetchone()
        return dict(row) if row else None

    def upsert_input_template(
        self,
        target_kind: str,
        name: str,
        subcategory_name: str = "",
        title: str = "",
        cc: str = "",
        diagnosis: str = "",
        treatment_plan: str = "",
        other_notes: str = "",
        content: str = "",
        tags: str = "",
    ) -> str:
        normalized_name = self.normalize_helper_name(name)
        existing = self.conn.execute(
            """
            SELECT id
            FROM input_templates
            WHERE target_kind = ? AND name = ?
            """,
            (target_kind, normalized_name),
        ).fetchone()

        values = (
            subcategory_name,
            title,
            cc,
            diagnosis,
            treatment_plan,
            other_notes,
            content,
            tags,
        )
        if existing:
            self.conn.execute(
                """
                UPDATE input_templates
                   SET subcategory_name = ?,
                       title = ?,
                       cc = ?,
                       diagnosis = ?,
                       treatment_plan = ?,
                       other_notes = ?,
                       content = ?,
                       tags = ?,
                       updated_at = CURRENT_TIMESTAMP
                 WHERE id = ?
                """,
                (*values, int(existing["id"])),
            )
        else:
            self.conn.execute(
                """
                INSERT INTO input_templates
                    (
                        target_kind, name, subcategory_name, title, cc,
                        diagnosis, treatment_plan, other_notes, content, tags
                    )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (target_kind, normalized_name, *values),
            )
        self.conn.commit()
        return normalized_name

    def update_input_template(
        self,
        template_id: int,
        target_kind: str,
        name: str,
        subcategory_name: str = "",
        title: str = "",
        cc: str = "",
        diagnosis: str = "",
        treatment_plan: str = "",
        other_notes: str = "",
        content: str = "",
        tags: str = "",
    ) -> str:
        normalized_name = self.normalize_helper_name(name)
        current = self.get_input_template(template_id)
        if current is None:
            raise ValueError("수정할 템플릿을 찾을 수 없습니다.")

        existing = self.conn.execute(
            """
            SELECT id
            FROM input_templates
            WHERE target_kind = ? AND name = ? AND id != ?
            """,
            (target_kind, normalized_name, template_id),
        ).fetchone()
        if existing is not None:
            raise ValueError("같은 이름의 템플릿이 이미 있습니다.")

        self.conn.execute(
            """
            UPDATE input_templates
               SET target_kind = ?,
                   name = ?,
                   subcategory_name = ?,
                   title = ?,
                   cc = ?,
                   diagnosis = ?,
                   treatment_plan = ?,
                   other_notes = ?,
                   content = ?,
                   tags = ?,
                   updated_at = CURRENT_TIMESTAMP
             WHERE id = ?
            """,
            (
                target_kind,
                normalized_name,
                subcategory_name,
                title,
                cc,
                diagnosis,
                treatment_plan,
                other_notes,
                content,
                tags,
                template_id,
            ),
        )
        self.conn.commit()
        return normalized_name

    def delete_input_template(self, template_id: int) -> str:
        template = self.get_input_template(template_id)
        if template is None:
            raise ValueError("삭제할 템플릿을 찾을 수 없습니다.")

        self.conn.execute("DELETE FROM input_templates WHERE id = ?", (template_id,))
        self.conn.commit()
        return template["name"]

    def make_unique_template_name(self, target_kind: str, base_name: str) -> str:
        existing_names = {
            row["name"]
            for row in self.conn.execute(
                "SELECT name FROM input_templates WHERE target_kind = ?",
                (target_kind,),
            ).fetchall()
        }
        if base_name not in existing_names:
            return base_name

        counter = 2
        while True:
            candidate = f"{base_name} {counter}"
            if candidate not in existing_names:
                return candidate
            counter += 1

    def clone_input_template(self, template_id: int) -> dict:
        template = self.get_input_template(template_id)
        if template is None:
            raise ValueError("복제할 템플릿을 찾을 수 없습니다.")

        clone_name = self.make_unique_template_name(
            template["target_kind"],
            f"{template['name']} 복사본",
        )
        cursor = self.conn.execute(
            """
            INSERT INTO input_templates
                (
                    target_kind, name, subcategory_name, title, cc,
                    diagnosis, treatment_plan, other_notes, content, tags
                )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                template["target_kind"],
                clone_name,
                template["subcategory_name"],
                template["title"],
                template["cc"],
                template["diagnosis"],
                template["treatment_plan"],
                template["other_notes"],
                template["content"],
                template["tags"],
            ),
        )
        self.conn.commit()
        cloned = self.get_input_template(int(cursor.lastrowid))
        if cloned is None:
            raise ValueError("복제된 템플릿을 불러올 수 없습니다.")
        return cloned

    def get_quick_phrases(self) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT id, name, phrase, sort_order, created_at
            FROM quick_phrases
            ORDER BY sort_order, name COLLATE NOCASE
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def get_quick_phrase_by_name(self, name: str) -> dict | None:
        row = self.conn.execute(
            """
            SELECT id, name, phrase, sort_order, created_at
            FROM quick_phrases
            WHERE name = ?
            """,
            (name,),
        ).fetchone()
        return dict(row) if row else None

    def get_quick_phrase(self, phrase_id: int) -> dict | None:
        row = self.conn.execute(
            """
            SELECT id, name, phrase, sort_order, created_at
            FROM quick_phrases
            WHERE id = ?
            """,
            (phrase_id,),
        ).fetchone()
        return dict(row) if row else None

    def add_quick_phrase(self, name: str, phrase: str) -> str:
        normalized_name = self.normalize_helper_name(name)
        phrase = (phrase or "").strip()
        if not phrase:
            raise ValueError("삽입할 문구를 입력해 주세요.")

        max_order_row = self.conn.execute(
            "SELECT COALESCE(MAX(sort_order), 0) AS max_order FROM quick_phrases"
        ).fetchone()
        sort_order = int(max_order_row["max_order"] or 0) + 10
        self.conn.execute(
            """
            INSERT INTO quick_phrases (name, phrase, sort_order)
            VALUES (?, ?, ?)
            """,
            (normalized_name, phrase, sort_order),
        )
        self.conn.commit()
        return normalized_name

    def update_quick_phrase(self, phrase_id: int, name: str, phrase: str) -> str:
        normalized_name = self.normalize_helper_name(name)
        phrase = (phrase or "").strip()
        if not phrase:
            raise ValueError("삽입할 문구를 입력해 주세요.")

        current = self.get_quick_phrase(phrase_id)
        if current is None:
            raise ValueError("수정할 문구를 찾을 수 없습니다.")

        existing = self.conn.execute(
            """
            SELECT id
            FROM quick_phrases
            WHERE name = ? AND id != ?
            """,
            (normalized_name, phrase_id),
        ).fetchone()
        if existing is not None:
            raise ValueError("같은 이름의 문구가 이미 있습니다.")

        self.conn.execute(
            """
            UPDATE quick_phrases
               SET name = ?,
                   phrase = ?
             WHERE id = ?
            """,
            (normalized_name, phrase, phrase_id),
        )
        self.conn.commit()
        return normalized_name

    def delete_quick_phrase(self, phrase_id: int) -> str:
        phrase = self.get_quick_phrase(phrase_id)
        if phrase is None:
            raise ValueError("삭제할 문구를 찾을 수 없습니다.")

        self.conn.execute("DELETE FROM quick_phrases WHERE id = ?", (phrase_id,))
        self.conn.commit()
        self.reindex_quick_phrases()
        return phrase["name"]

    def move_quick_phrase(self, phrase_id: int, direction: int) -> None:
        phrases = self.get_quick_phrases()
        current_index = next(
            (
                index
                for index, phrase in enumerate(phrases)
                if int(phrase["id"]) == phrase_id
            ),
            None,
        )
        if current_index is None:
            raise ValueError("이동할 문구를 찾을 수 없습니다.")

        target_index = current_index + direction
        if target_index < 0 or target_index >= len(phrases):
            return

        current = phrases[current_index]
        target = phrases[target_index]
        self.conn.execute(
            "UPDATE quick_phrases SET sort_order = ? WHERE id = ?",
            (target["sort_order"], current["id"]),
        )
        self.conn.execute(
            "UPDATE quick_phrases SET sort_order = ? WHERE id = ?",
            (current["sort_order"], target["id"]),
        )
        self.conn.commit()

    def reindex_quick_phrases(self) -> None:
        for index, phrase in enumerate(self.get_quick_phrases(), start=1):
            self.conn.execute(
                "UPDATE quick_phrases SET sort_order = ? WHERE id = ?",
                (index * 10, int(phrase["id"])),
            )
        self.conn.commit()

    def save_form_draft(self, draft_key: str, item_kind: str, payload: dict) -> None:
        payload_text = json.dumps(payload, ensure_ascii=False)
        existing = self.conn.execute(
            "SELECT draft_key FROM form_drafts WHERE draft_key = ?",
            (draft_key,),
        ).fetchone()
        if existing:
            self.conn.execute(
                """
                UPDATE form_drafts
                   SET item_kind = ?,
                       payload = ?,
                       updated_at = CURRENT_TIMESTAMP
                 WHERE draft_key = ?
                """,
                (item_kind, payload_text, draft_key),
            )
        else:
            self.conn.execute(
                """
                INSERT INTO form_drafts (draft_key, item_kind, payload)
                VALUES (?, ?, ?)
                """,
                (draft_key, item_kind, payload_text),
            )
        self.conn.commit()

    def get_form_draft(self, draft_key: str) -> dict | None:
        row = self.conn.execute(
            """
            SELECT draft_key, item_kind, payload, updated_at
            FROM form_drafts
            WHERE draft_key = ?
            """,
            (draft_key,),
        ).fetchone()
        if row is None:
            return None
        try:
            payload = json.loads(row["payload"])
        except json.JSONDecodeError:
            payload = {}
        return {
            "draft_key": row["draft_key"],
            "item_kind": row["item_kind"],
            "payload": payload,
            "updated_at": row["updated_at"],
        }

    def delete_form_draft(self, draft_key: str) -> None:
        self.conn.execute("DELETE FROM form_drafts WHERE draft_key = ?", (draft_key,))
        self.conn.commit()

    def get_item_stage_snapshot(self, kind: str, item_id: int) -> dict | None:
        if kind == "clinical":
            category = self.get_main_category_by_kind("clinical") or {
                "name": "임상증례",
            }
            row = self.conn.execute(
                """
                SELECT c.title, c.cc, c.diagnosis, c.learning_stage
                FROM clinical_cases c
                WHERE c.id = ? AND c.deleted_at IS NULL
                """,
                (item_id,),
            ).fetchone()
            if row is None:
                return None
            return {
                "learning_stage": row["learning_stage"] or LEARNING_STAGES[0],
                "category_name": category["name"],
                "item_title": self.make_case_title(row),
            }

        category = self.get_main_category_by_kind(kind)
        if category is None:
            return None

        table_name, category_id = self.get_knowledge_table_info(kind)
        row = self.conn.execute(
            f"""
            SELECT title, learning_stage
            FROM {table_name}
            WHERE id = ?
              AND main_category_id = ?
              AND deleted_at IS NULL
            """,
            (item_id, category_id),
        ).fetchone()
        if row is None:
            return None
        return {
            "learning_stage": row["learning_stage"] or LEARNING_STAGES[0],
            "category_name": category["name"],
            "item_title": row["title"] or "제목 없음",
        }

    def record_learning_stage_change(
        self,
        kind: str,
        item_id: int,
        old_snapshot: dict | None,
        new_stage: str,
        new_title: str,
        category_name: str | None = None,
    ) -> None:
        if old_snapshot is None:
            return

        old_stage = old_snapshot.get("learning_stage") or LEARNING_STAGES[0]
        normalized_new_stage = new_stage or LEARNING_STAGES[0]
        if old_stage == normalized_new_stage:
            return

        self.conn.execute(
            """
            INSERT INTO learning_stage_history
                (
                    item_kind, item_id, category_name, item_title,
                    old_stage, new_stage
                )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                kind,
                item_id,
                category_name or old_snapshot.get("category_name") or "카테고리",
                new_title or old_snapshot.get("item_title") or "제목 없음",
                old_stage,
                normalized_new_stage,
            ),
        )

    def add_clinical_case(
        self,
        subcategory_name: str,
        title: str,
        cc: str,
        diagnosis: str,
        treatment_plan: str,
        other_notes: str,
        learning_stage: str,
        tag_text: str,
    ) -> int:
        subcategory_id = self.get_subcategory_id(subcategory_name)
        cursor = self.conn.execute(
            """
            INSERT INTO clinical_cases
                (
                    main_category_id, subcategory_id, title, cc, diagnosis,
                    treatment_plan, other_notes, learning_stage
                )
            VALUES
                (1, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                subcategory_id,
                title,
                cc,
                diagnosis,
                treatment_plan,
                other_notes,
                learning_stage,
            ),
        )
        self.conn.commit()
        case_id = int(cursor.lastrowid)
        self.set_tags_for_item("clinical", case_id, tag_text)
        self.mark_search_index_dirty()
        return case_id

    def update_clinical_case(
        self,
        case_id: int,
        subcategory_name: str,
        title: str,
        cc: str,
        diagnosis: str,
        treatment_plan: str,
        other_notes: str,
        learning_stage: str,
        tag_text: str,
    ) -> None:
        subcategory_id = self.get_subcategory_id(subcategory_name)
        old_snapshot = self.get_item_stage_snapshot("clinical", case_id)
        self.conn.execute(
            """
            UPDATE clinical_cases
               SET subcategory_id = ?,
                   title = ?,
                   cc = ?,
                   diagnosis = ?,
                   treatment_plan = ?,
                   other_notes = ?,
                   learning_stage = ?,
                   updated_at = CURRENT_TIMESTAMP
             WHERE id = ?
            """,
            (
                subcategory_id,
                title,
                cc,
                diagnosis,
                treatment_plan,
                other_notes,
                learning_stage,
                case_id,
            ),
        )
        self.record_learning_stage_change(
            "clinical",
            case_id,
            old_snapshot,
            learning_stage,
            self.make_case_title_from_values(title, diagnosis, cc),
        )
        self.conn.commit()
        self.set_tags_for_item("clinical", case_id, tag_text)
        self.mark_search_index_dirty()

    def add_case_image(self, case_id: int, file_path: Path, original_filename: str) -> None:
        self.conn.execute(
            """
            INSERT INTO case_images (case_id, file_path, original_filename)
            VALUES (?, ?, ?)
            """,
            (case_id, str(file_path), original_filename),
        )
        self.conn.commit()
        self.mark_search_index_dirty()

    def add_item_attachment(
        self,
        kind: str,
        item_id: int,
        file_path: Path,
        original_filename: str,
        file_category: str,
        inline_token: str | None = None,
        inline_field: str | None = None,
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO item_attachments
                (
                    item_kind, item_id, file_path, original_filename,
                    file_category, inline_token, inline_field
                )
            VALUES
                (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                kind,
                item_id,
                str(file_path),
                original_filename,
                file_category,
                inline_token,
                inline_field,
            ),
        )
        self.conn.commit()
        self.mark_search_index_dirty()

    def get_item_attachments(self, kind: str, item_id: int) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT id, item_kind, item_id, file_path, original_filename,
                   file_category, inline_token, inline_field,
                   caption, rotation, markup_path, uploaded_at
            FROM item_attachments
            WHERE item_kind = ? AND item_id = ?
            ORDER BY uploaded_at DESC, id DESC
            """,
            (kind, item_id),
        ).fetchall()
        return [dict(row) for row in rows]

    def get_attachment_paths_for_item(self, kind: str, item_id: int) -> list[Path]:
        rows = self.conn.execute(
            """
            SELECT file_path, markup_path
            FROM item_attachments
            WHERE item_kind = ? AND item_id = ?
            """,
            (kind, item_id),
        ).fetchall()
        paths: list[Path] = []
        for row in rows:
            paths.append(Path(row["file_path"]))
            if row["markup_path"]:
                paths.append(Path(row["markup_path"]))
        return paths

    def delete_attachments_for_item(self, kind: str, item_id: int) -> list[Path]:
        paths = self.get_attachment_paths_for_item(kind, item_id)
        self.conn.execute(
            "DELETE FROM item_attachments WHERE item_kind = ? AND item_id = ?",
            (kind, item_id),
        )
        return paths

    def delete_item_attachment(self, attachment_id: int) -> list[Path]:
        row = self.conn.execute(
            "SELECT file_path, markup_path FROM item_attachments WHERE id = ?",
            (attachment_id,),
        ).fetchone()
        if row is None:
            return []
        self.conn.execute("DELETE FROM item_attachments WHERE id = ?", (attachment_id,))
        self.conn.commit()
        self.mark_search_index_dirty()
        paths = [Path(row["file_path"])]
        if row["markup_path"]:
            paths.append(Path(row["markup_path"]))
        return paths

    def delete_case_image(self, image_id: int) -> list[Path]:
        row = self.conn.execute(
            "SELECT file_path, markup_path FROM case_images WHERE id = ?",
            (image_id,),
        ).fetchone()
        if row is None:
            return []
        self.conn.execute("DELETE FROM case_images WHERE id = ?", (image_id,))
        self.conn.commit()
        self.mark_search_index_dirty()
        paths = [Path(row["file_path"])]
        if row["markup_path"]:
            paths.append(Path(row["markup_path"]))
        return paths

    def update_attachment_caption(self, attachment: dict, caption: str) -> None:
        caption = (caption or "").strip()
        if attachment.get("source") == "case_images":
            self.conn.execute(
                "UPDATE case_images SET caption = ? WHERE id = ?",
                (caption, int(attachment["id"])),
            )
        else:
            self.conn.execute(
                "UPDATE item_attachments SET caption = ? WHERE id = ?",
                (caption, int(attachment["id"])),
            )
        self.conn.commit()
        self.mark_search_index_dirty()

    def update_attachment_rotation(self, attachment: dict, rotation: int) -> None:
        normalized_rotation = rotation % 360
        if attachment.get("source") == "case_images":
            self.conn.execute(
                "UPDATE case_images SET rotation = ? WHERE id = ?",
                (normalized_rotation, int(attachment["id"])),
            )
        else:
            self.conn.execute(
                "UPDATE item_attachments SET rotation = ? WHERE id = ?",
                (normalized_rotation, int(attachment["id"])),
            )
        self.conn.commit()
        self.mark_search_index_dirty()

    def update_attachment_markup_path(self, attachment: dict, markup_path: Path | None) -> Path | None:
        previous_row = None
        if attachment.get("source") == "case_images":
            previous_row = self.conn.execute(
                "SELECT markup_path FROM case_images WHERE id = ?",
                (int(attachment["id"]),),
            ).fetchone()
            self.conn.execute(
                "UPDATE case_images SET markup_path = ? WHERE id = ?",
                (str(markup_path) if markup_path else None, int(attachment["id"])),
            )
        else:
            previous_row = self.conn.execute(
                "SELECT markup_path FROM item_attachments WHERE id = ?",
                (int(attachment["id"]),),
            ).fetchone()
            self.conn.execute(
                "UPDATE item_attachments SET markup_path = ? WHERE id = ?",
                (str(markup_path) if markup_path else None, int(attachment["id"])),
            )
        self.conn.commit()
        if previous_row and previous_row["markup_path"]:
            return Path(previous_row["markup_path"])
        return None

    def rewrite_stored_file_paths(self, old_dir: Path, new_dir: Path) -> int:
        old_root = old_dir.resolve()
        changed_count = 0

        def remap_path(path_text: str | None) -> str | None:
            if not path_text:
                return path_text
            path = Path(path_text)
            try:
                relative_path = path.resolve().relative_to(old_root)
            except (OSError, ValueError):
                return path_text
            return str(new_dir / relative_path)

        for table_name in ("item_attachments", "case_images"):
            rows = self.conn.execute(
                f"SELECT id, file_path, markup_path FROM {table_name}"
            ).fetchall()
            for row in rows:
                new_file_path = remap_path(row["file_path"])
                new_markup_path = remap_path(row["markup_path"])
                if (
                    new_file_path == row["file_path"]
                    and new_markup_path == row["markup_path"]
                ):
                    continue
                self.conn.execute(
                    f"UPDATE {table_name} SET file_path = ?, markup_path = ? WHERE id = ?",
                    (new_file_path, new_markup_path, row["id"]),
                )
                changed_count += 1

        self.conn.commit()
        self.mark_search_index_dirty()
        return changed_count

    def run_integrity_check(self) -> list[str]:
        rows = self.conn.execute("PRAGMA integrity_check").fetchall()
        return [str(row[0]) for row in rows]

    def get_stored_file_references(self) -> list[dict]:
        references: list[dict] = []

        attachment_rows = self.conn.execute(
            """
            SELECT id, item_kind, item_id, file_path, original_filename,
                   file_category, inline_token, inline_field, caption, markup_path
            FROM item_attachments
            ORDER BY id
            """
        ).fetchall()
        for row in attachment_rows:
            item_snapshot = self.get_item_stage_snapshot(row["item_kind"], int(row["item_id"]))
            owner_label = (
                f"{item_snapshot['category_name']} #{row['item_id']} - "
                f"{item_snapshot['item_title']}"
                if item_snapshot
                else f"{row['item_kind']} #{row['item_id']}"
            )
            display_name = row["original_filename"] or Path(row["file_path"]).name
            references.append(
                {
                    "table": "item_attachments",
                    "record_id": int(row["id"]),
                    "column": "file_path",
                    "path": row["file_path"],
                    "owner_label": owner_label,
                    "display_name": display_name,
                    "file_category": row["file_category"],
                }
            )
            if row["markup_path"]:
                references.append(
                    {
                        "table": "item_attachments",
                        "record_id": int(row["id"]),
                        "column": "markup_path",
                        "path": row["markup_path"],
                        "owner_label": owner_label,
                        "display_name": f"마킹본 - {display_name}",
                        "file_category": "markup",
                    }
                )

        case_image_rows = self.conn.execute(
            """
            SELECT id, case_id, file_path, original_filename, caption, markup_path
            FROM case_images
            ORDER BY id
            """
        ).fetchall()
        for row in case_image_rows:
            item_snapshot = self.get_item_stage_snapshot("clinical", int(row["case_id"]))
            owner_label = (
                f"{item_snapshot['category_name']} #{row['case_id']} - "
                f"{item_snapshot['item_title']}"
                if item_snapshot
                else f"임상증례 #{row['case_id']}"
            )
            display_name = row["original_filename"] or Path(row["file_path"]).name
            references.append(
                {
                    "table": "case_images",
                    "record_id": int(row["id"]),
                    "column": "file_path",
                    "path": row["file_path"],
                    "owner_label": owner_label,
                    "display_name": display_name,
                    "file_category": "image",
                }
            )
            if row["markup_path"]:
                references.append(
                    {
                        "table": "case_images",
                        "record_id": int(row["id"]),
                        "column": "markup_path",
                        "path": row["markup_path"],
                        "owner_label": owner_label,
                        "display_name": f"마킹본 - {display_name}",
                        "file_category": "markup",
                    }
                )

        return references

    def update_file_reference(
        self,
        table_name: str,
        record_id: int,
        column_name: str,
        file_path: Path,
    ) -> None:
        if table_name not in {"item_attachments", "case_images"}:
            raise ValueError("지원하지 않는 파일 참조 테이블입니다.")
        if column_name not in {"file_path", "markup_path"}:
            raise ValueError("지원하지 않는 파일 참조 컬럼입니다.")

        self.conn.execute(
            f"UPDATE {table_name} SET {column_name} = ? WHERE id = ?",
            (str(file_path), record_id),
        )
        self.conn.commit()
        self.mark_search_index_dirty()

    def cleanup_unused_inline_images(self, case_id: int, active_tokens: set[str]) -> list[Path]:
        rows = self.conn.execute(
            """
            SELECT id, file_path, markup_path, inline_token
            FROM item_attachments
            WHERE item_kind = 'clinical'
              AND item_id = ?
              AND file_category = 'inline_image'
              AND inline_token IS NOT NULL
            """,
            (case_id,),
        ).fetchall()

        removed_paths: list[Path] = []
        for row in rows:
            if row["inline_token"] in active_tokens:
                continue
            removed_paths.append(Path(row["file_path"]))
            if row["markup_path"]:
                removed_paths.append(Path(row["markup_path"]))
            self.conn.execute("DELETE FROM item_attachments WHERE id = ?", (row["id"],))

        self.conn.commit()
        if removed_paths:
            self.mark_search_index_dirty()
        return removed_paths

    def add_knowledge_item(
        self,
        kind: str,
        subcategory_name: str,
        title: str,
        content: str,
        learning_stage: str,
        tag_text: str,
    ) -> int:
        table_name, category_id = self.get_knowledge_table_info(kind)
        subcategory_id = self.get_subcategory_id_for_kind(kind, subcategory_name)
        cursor = self.conn.execute(
            f"""
            INSERT INTO {table_name}
                (main_category_id, subcategory_id, title, content, learning_stage)
            VALUES (?, ?, ?, ?, ?)
            """,
            (category_id, subcategory_id, title, content, learning_stage),
        )
        self.conn.commit()
        item_id = int(cursor.lastrowid)
        self.set_tags_for_item(kind, item_id, tag_text)
        self.mark_search_index_dirty()
        return item_id

    def update_knowledge_item(
        self,
        kind: str,
        item_id: int,
        subcategory_name: str,
        title: str,
        content: str,
        learning_stage: str,
        tag_text: str,
    ) -> None:
        table_name, _category_id = self.get_knowledge_table_info(kind)
        subcategory_id = self.get_subcategory_id_for_kind(kind, subcategory_name)
        old_snapshot = self.get_item_stage_snapshot(kind, item_id)

        self.conn.execute(
            f"""
            UPDATE {table_name}
               SET subcategory_id = ?,
                   title = ?,
                   content = ?,
                   learning_stage = ?,
                   updated_at = CURRENT_TIMESTAMP
             WHERE id = ?
            """,
            (subcategory_id, title, content, learning_stage, item_id),
        )
        self.record_learning_stage_change(
            kind,
            item_id,
            old_snapshot,
            learning_stage,
            title or "제목 없음",
        )
        self.conn.commit()
        self.set_tags_for_item(kind, item_id, tag_text)
        self.mark_search_index_dirty()

    def delete_clinical_case(self, case_id: int) -> list[Path]:
        image_rows = self.conn.execute(
            "SELECT file_path, markup_path FROM case_images WHERE case_id = ?",
            (case_id,),
        ).fetchall()
        image_paths: list[Path] = []
        for row in image_rows:
            image_paths.append(Path(row["file_path"]))
            if row["markup_path"]:
                image_paths.append(Path(row["markup_path"]))
        self.conn.execute("DELETE FROM clinical_cases WHERE id = ?", (case_id,))
        image_paths.extend(self.delete_attachments_for_item("clinical", case_id))
        self.delete_tags_for_item("clinical", case_id)
        self.conn.commit()
        return image_paths

    def delete_knowledge_item(self, kind: str, item_id: int) -> list[Path]:
        table_name, _category_id = self.get_knowledge_table_info(kind)

        self.conn.execute(f"DELETE FROM {table_name} WHERE id = ?", (item_id,))
        attachment_paths = self.delete_attachments_for_item(kind, item_id)
        self.delete_tags_for_item(kind, item_id)
        self.conn.commit()
        return attachment_paths

    def move_item_to_trash(self, kind: str, item_id: int) -> None:
        if kind == "clinical":
            cursor = self.conn.execute(
                """
                UPDATE clinical_cases
                   SET deleted_at = CURRENT_TIMESTAMP,
                       updated_at = CURRENT_TIMESTAMP
                 WHERE id = ? AND deleted_at IS NULL
                """,
                (item_id,),
            )
        else:
            table_name, category_id = self.get_knowledge_table_info(kind)
            cursor = self.conn.execute(
                f"""
                UPDATE {table_name}
                   SET deleted_at = CURRENT_TIMESTAMP,
                       updated_at = CURRENT_TIMESTAMP
                 WHERE id = ?
                   AND main_category_id = ?
                   AND deleted_at IS NULL
                """,
                (item_id, category_id),
            )

        if cursor.rowcount == 0:
            raise ValueError("휴지통으로 이동할 항목을 찾을 수 없습니다.")
        self.conn.commit()
        self.mark_search_index_dirty()

    def restore_trashed_item(self, kind: str, item_id: int) -> None:
        if kind == "clinical":
            cursor = self.conn.execute(
                """
                UPDATE clinical_cases
                   SET deleted_at = NULL,
                       updated_at = CURRENT_TIMESTAMP
                 WHERE id = ? AND deleted_at IS NOT NULL
                """,
                (item_id,),
            )
        else:
            table_name, category_id = self.get_knowledge_table_info(kind)
            cursor = self.conn.execute(
                f"""
                UPDATE {table_name}
                   SET deleted_at = NULL,
                       updated_at = CURRENT_TIMESTAMP
                 WHERE id = ?
                   AND main_category_id = ?
                   AND deleted_at IS NOT NULL
                """,
                (item_id, category_id),
            )

        if cursor.rowcount == 0:
            raise ValueError("복원할 휴지통 항목을 찾을 수 없습니다.")
        self.conn.commit()
        self.mark_search_index_dirty()

    def permanently_delete_item(self, kind: str, item_id: int) -> list[Path]:
        if kind == "clinical":
            return self.delete_clinical_case(item_id)
        return self.delete_knowledge_item(kind, item_id)

    def get_trashed_items(self) -> list[dict]:
        trashed_items: list[dict] = []
        clinical_category = self.get_main_category_by_kind("clinical") or {
            "name": "임상증례",
        }

        clinical_rows = self.conn.execute(
            """
            SELECT c.id, s.name AS subcategory, c.title, c.cc, c.diagnosis,
                   c.learning_stage, c.created_at, c.deleted_at
            FROM clinical_cases c
            JOIN clinical_subcategories s ON c.subcategory_id = s.id
            WHERE c.deleted_at IS NOT NULL
            """
        ).fetchall()
        for row in clinical_rows:
            title = self.make_case_title(row)
            trashed_items.append(
                {
                    "kind": "clinical",
                    "id": int(row["id"]),
                    "category_name": clinical_category["name"],
                    "subcategory": row["subcategory"],
                    "title": title,
                    "learning_stage": row["learning_stage"],
                    "created_at": row["created_at"],
                    "deleted_at": row["deleted_at"],
                }
            )

        for category in self.get_main_categories():
            kind = category["kind"]
            if kind == "clinical":
                continue

            table_name, category_id = self.get_knowledge_table_info(kind)
            rows = self.conn.execute(
                f"""
                SELECT
                    items.id,
                    items.title,
                    items.learning_stage,
                    items.created_at,
                    items.deleted_at,
                    COALESCE(s.name, ?) AS subcategory
                FROM {table_name} items
                LEFT JOIN knowledge_subcategories s ON s.id = items.subcategory_id
                WHERE items.main_category_id = ?
                  AND items.deleted_at IS NOT NULL
                """,
                (DEFAULT_KNOWLEDGE_SUBCATEGORY, category_id),
            ).fetchall()
            for row in rows:
                trashed_items.append(
                    {
                        "kind": kind,
                        "id": int(row["id"]),
                        "category_name": category["name"],
                        "subcategory": row["subcategory"] or DEFAULT_KNOWLEDGE_SUBCATEGORY,
                        "title": row["title"] or "제목 없음",
                        "learning_stage": row["learning_stage"],
                        "created_at": row["created_at"],
                        "deleted_at": row["deleted_at"],
                    }
                )

        return sorted(
            trashed_items,
            key=lambda item: (item.get("deleted_at") or "", item.get("id", 0)),
            reverse=True,
        )

    def search(
        self,
        keyword: str,
        learning_stage_filter: str | None = None,
        tag_filter: str | None = None,
        category_filter: str | None = None,
        subcategory_filter: str | None = None,
        favorites_only: bool = False,
        sort_option: str = SORT_OPTIONS[0],
    ) -> list[dict]:
        keyword = keyword.strip()
        results: list[dict] = []
        main_categories = self.get_main_categories()
        clinical_category = next(
            (category for category in main_categories if category["kind"] == "clinical"),
            {"name": "임상증례"},
        )

        if not keyword:
            clinical_rows = self.conn.execute(
                """
                SELECT c.id, s.name AS subcategory, c.title, c.cc, c.diagnosis,
                       c.learning_stage, c.is_favorite, c.last_viewed_at,
                       c.created_at, c.updated_at
                FROM clinical_cases c
                JOIN clinical_subcategories s ON c.subcategory_id = s.id
                WHERE c.deleted_at IS NULL
                """
            ).fetchall()
            for row in clinical_rows:
                tags = self.get_tags_for_item("clinical", int(row["id"]))
                results.append(
                    {
                        "kind": "clinical",
                        "id": int(row["id"]),
                        "title": self.make_case_title(row),
                        "subtitle": self.make_case_subtitle(row, tags),
                        "category_name": clinical_category["name"],
                        "subcategory": row["subcategory"],
                        "learning_stage": row["learning_stage"],
                        "is_favorite": bool(row["is_favorite"]),
                        "last_viewed_at": row["last_viewed_at"],
                        "tags": tags,
                        "created_at": row["created_at"],
                        "updated_at": row["updated_at"],
                    }
                )

            for category in main_categories:
                if category["kind"] == "clinical":
                    continue
                self.append_knowledge_results(results, category, "", include_all=True)
            return self.filter_and_sort_results(
                results,
                learning_stage_filter,
                tag_filter,
                category_filter,
                subcategory_filter,
                favorites_only,
                sort_option,
            )

        matches = self.search_index_matches(keyword)
        if not matches:
            matches = self.search_like_matches(keyword)

        seen: set[tuple[str, int]] = set()
        for match in matches:
            key = (match["kind"], int(match["item_id"]))
            if key in seen:
                continue
            seen.add(key)
            result_item = self.get_search_result_item(match["kind"], int(match["item_id"]))
            if result_item is None:
                continue
            search_match = self.find_search_match_summary(
                match["kind"],
                int(match["item_id"]),
                keyword,
            )
            result_item["search_match"] = search_match.get("snippet", "")
            result_item["search_preview"] = search_match.get("snippet", "")
            result_item["search_matched_fields"] = search_match.get("fields", [])
            results.append(result_item)

        return self.filter_and_sort_results(
            results,
            learning_stage_filter,
            tag_filter,
            category_filter,
            subcategory_filter,
            favorites_only,
            sort_option,
        )

    def search_index_matches(self, keyword: str) -> list[dict]:
        if not self.search_fts_available:
            return []

        self.refresh_search_index_if_needed()
        fts_query = self.make_fts_query(keyword)
        if not fts_query:
            return []

        try:
            rows = self.conn.execute(
                """
                SELECT kind, item_id, bm25(search_index) AS rank
                FROM search_index
                WHERE search_index MATCH ?
                ORDER BY rank
                """,
                (fts_query,),
            ).fetchall()
        except sqlite3.OperationalError:
            return []

        return [
            {
                "kind": row["kind"],
                "item_id": int(row["item_id"]),
            }
            for row in rows
        ]

    def search_like_matches(self, keyword: str) -> list[dict]:
        like_keyword = f"%{keyword}%"
        matches: list[dict] = []

        clinical_rows = self.conn.execute(
            """
            SELECT c.id
            FROM clinical_cases c
            JOIN clinical_subcategories s ON c.subcategory_id = s.id
            WHERE c.deleted_at IS NULL
              AND (
                   c.title LIKE ?
                OR c.cc LIKE ?
                OR c.diagnosis LIKE ?
                OR c.treatment_plan LIKE ?
                OR c.other_notes LIKE ?
                OR c.learning_stage LIKE ?
                OR s.name LIKE ?
                OR EXISTS (
                    SELECT 1
                    FROM item_tags it
                    JOIN tags t ON it.tag_id = t.id
                    WHERE it.item_kind = 'clinical'
                      AND it.item_id = c.id
                      AND t.name LIKE ?
                )
                OR EXISTS (
                    SELECT 1
                    FROM item_attachments a
                    WHERE a.item_kind = 'clinical'
                      AND a.item_id = c.id
                      AND (
                           a.original_filename LIKE ?
                        OR a.caption LIKE ?
                        OR a.file_path LIKE ?
                      )
                )
                OR EXISTS (
                    SELECT 1
                    FROM case_images ci
                    WHERE ci.case_id = c.id
                      AND (
                           ci.original_filename LIKE ?
                        OR ci.caption LIKE ?
                        OR ci.file_path LIKE ?
                      )
                )
              )
            ORDER BY c.updated_at DESC, c.id DESC
            """,
            (
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
                like_keyword,
            ),
        ).fetchall()
        matches.extend(
            {"kind": "clinical", "item_id": int(row["id"])}
            for row in clinical_rows
        )

        for category in self.get_main_categories():
            kind = category["kind"]
            if kind == "clinical":
                continue
            table_name, category_id = self.get_knowledge_table_info(kind)
            rows = self.conn.execute(
                f"""
                SELECT items.id
                FROM {table_name} items
                LEFT JOIN knowledge_subcategories s ON s.id = items.subcategory_id
                WHERE items.main_category_id = ?
                  AND items.deleted_at IS NULL
                  AND (
                       items.title LIKE ?
                    OR items.content LIKE ?
                    OR items.learning_stage LIKE ?
                    OR s.name LIKE ?
                    OR ? LIKE ?
                    OR EXISTS (
                        SELECT 1
                        FROM item_tags it
                        JOIN tags t ON it.tag_id = t.id
                        WHERE it.item_kind = ?
                          AND it.item_id = items.id
                          AND t.name LIKE ?
                    )
                    OR EXISTS (
                        SELECT 1
                        FROM item_attachments a
                        WHERE a.item_kind = ?
                          AND a.item_id = items.id
                          AND (
                               a.original_filename LIKE ?
                            OR a.caption LIKE ?
                            OR a.file_path LIKE ?
                          )
                    )
                  )
                ORDER BY items.updated_at DESC, items.id DESC
                """,
                (
                    category_id,
                    like_keyword,
                    like_keyword,
                    like_keyword,
                    like_keyword,
                    category["name"],
                    like_keyword,
                    kind,
                    like_keyword,
                    kind,
                    like_keyword,
                    like_keyword,
                    like_keyword,
                ),
            ).fetchall()
            matches.extend(
                {"kind": kind, "item_id": int(row["id"])}
                for row in rows
            )

        return matches

    @staticmethod
    def make_fts_query(keyword: str) -> str:
        terms = [
            term.strip().strip('"')
            for term in re.split(r"\s+", keyword or "")
            if term.strip().strip('"')
        ]
        safe_terms: list[str] = []
        for term in terms:
            safe_term = re.sub(r"[^\w가-힣ㄱ-ㅎㅏ-ㅣ一-龥ぁ-ゔァ-ヴー々〆〤]+", "", term)
            if safe_term:
                safe_terms.append(f"{safe_term}*")
        return " ".join(safe_terms)

    def get_search_result_item(self, kind: str, item_id: int) -> dict | None:
        main_categories = self.get_main_categories()
        clinical_category = next(
            (category for category in main_categories if category["kind"] == "clinical"),
            {"name": "임상증례"},
        )
        if kind == "clinical":
            row = self.conn.execute(
                """
                SELECT c.id, s.name AS subcategory, c.title, c.cc, c.diagnosis,
                       c.treatment_plan, c.other_notes, c.learning_stage,
                       c.is_favorite, c.last_viewed_at, c.created_at, c.updated_at
                FROM clinical_cases c
                JOIN clinical_subcategories s ON c.subcategory_id = s.id
                WHERE c.id = ? AND c.deleted_at IS NULL
                """,
                (item_id,),
            ).fetchone()
            if row is None:
                return None
            tags = self.get_tags_for_item("clinical", item_id)
            return {
                "kind": "clinical",
                "id": item_id,
                "title": self.make_case_title(row),
                "subtitle": self.make_case_subtitle(row, tags),
                "category_name": clinical_category["name"],
                "subcategory": row["subcategory"],
                "learning_stage": row["learning_stage"] or LEARNING_STAGES[0],
                "is_favorite": bool(row["is_favorite"]),
                "last_viewed_at": row["last_viewed_at"],
                "tags": tags,
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            }

        category = next((item for item in main_categories if item["kind"] == kind), None)
        if category is None:
            return None
        table_name, category_id = self.get_knowledge_table_info(kind)
        row = self.conn.execute(
            f"""
            SELECT items.id, items.title, items.content,
                   items.learning_stage, items.is_favorite, items.last_viewed_at,
                   items.created_at, items.updated_at,
                   COALESCE(s.name, ?) AS subcategory
            FROM {table_name} items
            LEFT JOIN knowledge_subcategories s ON s.id = items.subcategory_id
            WHERE items.id = ?
              AND items.main_category_id = ?
              AND items.deleted_at IS NULL
            """,
            (DEFAULT_KNOWLEDGE_SUBCATEGORY, item_id, category_id),
        ).fetchone()
        if row is None:
            return None
        tags = self.get_tags_for_item(kind, item_id)
        tag_summary = self.make_tag_summary(tags)
        tag_part = f" | {tag_summary}" if tag_summary else ""
        return {
            "kind": kind,
            "id": item_id,
            "title": f"{category['name']} | {row['title'] or '제목 없음'}",
            "subtitle": (
                f"{row['learning_stage'] or LEARNING_STAGES[0]} | "
                f"{row['subcategory'] or DEFAULT_KNOWLEDGE_SUBCATEGORY}{tag_part} | "
                f"{self.shorten(row['content'] or '')}"
            ),
            "category_name": category["name"],
            "subcategory": row["subcategory"] or DEFAULT_KNOWLEDGE_SUBCATEGORY,
            "learning_stage": row["learning_stage"] or LEARNING_STAGES[0],
            "is_favorite": bool(row["is_favorite"]),
            "last_viewed_at": row["last_viewed_at"],
            "tags": tags,
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def find_search_match_summary(self, kind: str, item_id: int, keyword: str) -> dict:
        terms = self.get_search_terms(keyword)
        if not terms:
            return {"fields": [], "snippet": ""}
        document = next(
            (
                item
                for item in self.iter_search_documents()
                if item["kind"] == kind and int(item["item_id"]) == item_id
            ),
            None,
        )
        if document is None:
            return {"fields": [], "snippet": ""}

        candidates = [
            ("제목", document.get("title", "")),
            ("본문", document.get("body", "")),
            ("태그", document.get("tags", "")),
            ("첨부", document.get("attachments", "")),
            ("카테고리", document.get("category", "")),
            ("하위 카테고리", document.get("subcategory", "")),
        ]
        matched_fields: list[str] = []
        best_snippet = ""
        for label, candidate in candidates:
            snippet = self.make_keyword_snippet(candidate, terms)
            if not snippet:
                continue
            matched_fields.append(label)
            if not best_snippet:
                best_snippet = snippet
        return {
            "fields": matched_fields,
            "snippet": best_snippet,
        }

    def find_best_search_match_text(self, kind: str, item_id: int, keyword: str) -> str:
        return self.find_search_match_summary(kind, item_id, keyword).get("snippet", "")

    @staticmethod
    def get_search_terms(keyword: str) -> list[str]:
        terms: list[str] = []
        seen: set[str] = set()
        for term in re.split(r"\s+", keyword or ""):
            cleaned = term.strip().strip('"').strip()
            if not cleaned:
                continue
            key = cleaned.casefold()
            if key in seen:
                continue
            terms.append(cleaned)
            seen.add(key)
        return terms

    @classmethod
    def make_keyword_snippet(cls, text: str, terms: list[str], radius: int = 42) -> str:
        if not text:
            return ""
        compact_text = " ".join(str(text).split())
        lowered = compact_text.casefold()
        for term in terms:
            index = lowered.find(term.casefold())
            if index < 0:
                continue
            start = max(index - radius, 0)
            end = min(index + len(term) + radius, len(compact_text))
            snippet = compact_text[start:end]
            if start > 0:
                snippet = "..." + snippet
            if end < len(compact_text):
                snippet += "..."
            return cls.shorten(snippet, max_len=120)
        return ""

    def append_knowledge_results(
        self,
        results: list[dict],
        category: dict,
        like_keyword: str,
        include_all: bool = False,
    ) -> None:
        kind = category["kind"]
        label = category["name"]
        table_name, category_id = self.get_knowledge_table_info(kind)

        if include_all:
            rows = self.conn.execute(
                f"""
                SELECT
                    items.id,
                    items.title,
                    items.content,
                    items.learning_stage,
                    items.is_favorite,
                    items.last_viewed_at,
                    items.created_at,
                    items.updated_at,
                    COALESCE(s.name, ?) AS subcategory
                FROM {table_name} items
                LEFT JOIN knowledge_subcategories s ON s.id = items.subcategory_id
                WHERE items.main_category_id = ?
                  AND items.deleted_at IS NULL
                """
                ,
                (DEFAULT_KNOWLEDGE_SUBCATEGORY, category_id),
            ).fetchall()
        else:
            rows = self.conn.execute(
                f"""
                SELECT items.id, items.title, items.content,
                       items.learning_stage, items.is_favorite, items.last_viewed_at,
                       items.created_at, items.updated_at,
                       COALESCE(s.name, ?) AS subcategory
                FROM {table_name} items
                LEFT JOIN knowledge_subcategories s ON s.id = items.subcategory_id
                WHERE items.main_category_id = ?
                  AND items.deleted_at IS NULL
                  AND (
                       items.title LIKE ?
                    OR items.content LIKE ?
                    OR items.learning_stage LIKE ?
                    OR s.name LIKE ?
                    OR ? LIKE ?
                    OR EXISTS (
                        SELECT 1
                        FROM item_tags it
                        JOIN tags t ON it.tag_id = t.id
                        WHERE it.item_kind = ?
                          AND it.item_id = items.id
                          AND t.name LIKE ?
                    )
                  )
                """,
                (
                    DEFAULT_KNOWLEDGE_SUBCATEGORY,
                    category_id,
                    like_keyword,
                    like_keyword,
                    like_keyword,
                    like_keyword,
                    label,
                    like_keyword,
                    kind,
                    like_keyword,
                ),
            ).fetchall()

        for row in rows:
            title = row["title"] or "제목 없음"
            content = row["content"] or "내용 없음"
            learning_stage = row["learning_stage"] or LEARNING_STAGES[0]
            subcategory = row["subcategory"] or DEFAULT_KNOWLEDGE_SUBCATEGORY
            tags = self.get_tags_for_item(kind, int(row["id"]))
            tag_summary = self.make_tag_summary(tags)
            tag_part = f" | {tag_summary}" if tag_summary else ""
            results.append(
                {
                    "kind": kind,
                    "id": int(row["id"]),
                    "title": f"{label} | {title}",
                    "subtitle": (
                        f"{learning_stage} | {subcategory}{tag_part} | "
                        f"{self.shorten(content)}"
                    ),
                    "category_name": label,
                    "subcategory": subcategory,
                    "learning_stage": learning_stage,
                    "is_favorite": bool(row["is_favorite"]),
                    "last_viewed_at": row["last_viewed_at"],
                    "tags": tags,
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                }
            )

    def filter_and_sort_results(
        self,
        results: list[dict],
        learning_stage_filter: str | None,
        tag_filter: str | None = None,
        category_filter: str | None = None,
        subcategory_filter: str | None = None,
        favorites_only: bool = False,
        sort_option: str = SORT_OPTIONS[0],
    ) -> list[dict]:
        if learning_stage_filter and learning_stage_filter != ALL_STAGE_FILTER:
            results = [
                item
                for item in results
                if item.get("learning_stage") == learning_stage_filter
            ]
        if tag_filter:
            tag_key = tag_filter.casefold()
            results = [
                item
                for item in results
                if tag_key in {tag.casefold() for tag in item.get("tags", [])}
            ]
        if category_filter and category_filter != ALL_FILTER:
            results = [
                item
                for item in results
                if item.get("kind") == category_filter
            ]
        if subcategory_filter and subcategory_filter != ALL_FILTER:
            results = [
                item
                for item in results
                if item.get("subcategory") == subcategory_filter
            ]
        if favorites_only:
            results = [
                item
                for item in results
                if item.get("is_favorite")
            ]
        return self.sort_results(results, sort_option)

    @staticmethod
    def sort_results(results: list[dict], sort_option: str = SORT_OPTIONS[0]) -> list[dict]:
        if sort_option == "제목순":
            return sorted(
                results,
                key=lambda item: (item.get("title", ""), item.get("subtitle", "")),
            )
        if sort_option == "최근 생성순":
            return sorted(
                results,
                key=lambda item: (item.get("created_at", ""), item.get("id", 0)),
                reverse=True,
            )
        return sorted(
            results,
            key=lambda item: (
                item.get("updated_at") or item.get("created_at", ""),
                item.get("id", 0),
            ),
            reverse=True,
        )

    def get_item(self, kind: str, item_id: int) -> dict | None:
        if kind == "clinical":
            clinical_category = self.get_main_category_by_kind("clinical") or {
                "id": 1,
                "name": "임상증례",
            }
            row = self.conn.execute(
                """
                SELECT c.id, s.name AS subcategory, c.title, c.cc, c.diagnosis,
                       c.treatment_plan, c.other_notes, c.learning_stage,
                       c.is_favorite, c.last_viewed_at, c.created_at, c.updated_at
                FROM clinical_cases c
                JOIN clinical_subcategories s ON c.subcategory_id = s.id
                WHERE c.id = ? AND c.deleted_at IS NULL
                """,
                (item_id,),
            ).fetchone()
            if row is None:
                return None
            tags = self.get_tags_for_item("clinical", item_id)
            legacy_images = self.conn.execute(
                """
                SELECT id, file_path, original_filename,
                       caption, rotation, markup_path, uploaded_at
                FROM case_images
                WHERE case_id = ?
                ORDER BY uploaded_at DESC, id DESC
                """,
                (item_id,),
            ).fetchall()
            attachments = [
                {
                    "id": int(image["id"]),
                    "item_kind": "clinical",
                    "item_id": item_id,
                    "file_path": image["file_path"],
                    "original_filename": image["original_filename"],
                    "file_category": "image",
                    "caption": image["caption"],
                    "rotation": image["rotation"],
                    "markup_path": image["markup_path"],
                    "uploaded_at": image["uploaded_at"],
                    "source": "case_images",
                }
                for image in legacy_images
            ]
            attachments.extend(self.get_item_attachments("clinical", item_id))
            return {
                "kind": "clinical",
                "id": int(row["id"]),
                "category_id": int(clinical_category["id"]),
                "category_name": clinical_category["name"],
                "subcategory": row["subcategory"],
                "title": self.make_case_title(row),
                "cc": row["cc"],
                "diagnosis": row["diagnosis"],
                "treatment_plan": row["treatment_plan"],
                "other_notes": row["other_notes"],
                "learning_stage": row["learning_stage"],
                "is_favorite": bool(row["is_favorite"]),
                "last_viewed_at": row["last_viewed_at"],
                "tags": tags,
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "attachments": attachments,
            }

        category = self.get_main_category_by_kind(kind)
        if category is None:
            return None

        table_name, category_id = self.get_knowledge_table_info(kind)
        row = self.conn.execute(
            f"""
            SELECT
                items.id,
                items.title,
                items.content,
                items.learning_stage,
                items.is_favorite,
                items.last_viewed_at,
                items.created_at,
                items.updated_at,
                COALESCE(s.name, ?) AS subcategory
            FROM {table_name} items
            LEFT JOIN knowledge_subcategories s ON s.id = items.subcategory_id
            WHERE items.id = ?
              AND items.main_category_id = ?
              AND items.deleted_at IS NULL
            """,
            (DEFAULT_KNOWLEDGE_SUBCATEGORY, item_id, category_id),
        ).fetchone()
        if row is None:
            return None
        tags = self.get_tags_for_item(kind, item_id)
        return {
            "kind": kind,
            "id": int(row["id"]),
            "category_id": int(category["id"]),
            "category_name": category["name"],
            "subcategory": row["subcategory"] or DEFAULT_KNOWLEDGE_SUBCATEGORY,
            "title": row["title"],
            "content": row["content"],
            "learning_stage": row["learning_stage"],
            "is_favorite": bool(row["is_favorite"]),
            "last_viewed_at": row["last_viewed_at"],
            "tags": tags,
            "attachments": self.get_item_attachments(kind, item_id),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def set_item_favorite(self, kind: str, item_id: int, is_favorite: bool) -> None:
        value = 1 if is_favorite else 0
        if kind == "clinical":
            self.conn.execute(
                """
                UPDATE clinical_cases
                   SET is_favorite = ?,
                       updated_at = CURRENT_TIMESTAMP
                 WHERE id = ?
                   AND deleted_at IS NULL
                """,
                (value, item_id),
            )
        else:
            table_name, category_id = self.get_knowledge_table_info(kind)
            self.conn.execute(
                f"""
                UPDATE {table_name}
                   SET is_favorite = ?,
                       updated_at = CURRENT_TIMESTAMP
                 WHERE id = ?
                   AND main_category_id = ?
                   AND deleted_at IS NULL
                """,
                (value, item_id, category_id),
            )
        self.conn.commit()

    def record_item_view(self, kind: str, item_id: int) -> None:
        if kind == "clinical":
            self.conn.execute(
                """
                UPDATE clinical_cases
                   SET last_viewed_at = CURRENT_TIMESTAMP
                 WHERE id = ?
                   AND deleted_at IS NULL
                """,
                (item_id,),
            )
        else:
            table_name, category_id = self.get_knowledge_table_info(kind)
            self.conn.execute(
                f"""
                UPDATE {table_name}
                   SET last_viewed_at = CURRENT_TIMESTAMP
                 WHERE id = ?
                   AND main_category_id = ?
                   AND deleted_at IS NULL
                """,
                (item_id, category_id),
            )
        self.conn.commit()

    @staticmethod
    def parse_db_timestamp(value: str | None) -> datetime | None:
        if not value:
            return None
        for date_format in (
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%S.%f",
        ):
            try:
                return datetime.strptime(value, date_format)
            except ValueError:
                continue
        return None

    def get_learning_stage_counts(self) -> dict[str, int]:
        counts = {stage: 0 for stage in LEARNING_STAGES}
        for item in self.search(""):
            stage = item.get("learning_stage") or LEARNING_STAGES[0]
            counts.setdefault(stage, 0)
            counts[stage] += 1
        return counts

    def get_monthly_creation_stats(self, months: int = 12) -> list[dict]:
        month_keys: list[str] = []
        year = datetime.now().year
        month = datetime.now().month
        for _ in range(months):
            month_keys.append(f"{year:04d}-{month:02d}")
            month -= 1
            if month == 0:
                month = 12
                year -= 1
        month_keys.reverse()

        counts = {month_key: 0 for month_key in month_keys}
        for item in self.search(""):
            created_at = item.get("created_at") or ""
            month_key = created_at[:7]
            if month_key in counts:
                counts[month_key] += 1

        return [
            {
                "month": month_key,
                "count": counts[month_key],
            }
            for month_key in month_keys
        ]

    def get_review_candidates(self, days: int = 30, limit: int = 12) -> list[dict]:
        cutoff = datetime.now() - timedelta(days=days)
        candidates: list[dict] = []

        for item in self.search(""):
            last_viewed = self.parse_db_timestamp(item.get("last_viewed_at"))
            created_at = self.parse_db_timestamp(item.get("created_at"))
            reference_time = last_viewed or created_at
            if reference_time is None or reference_time > cutoff:
                continue

            candidate = dict(item)
            candidate["review_reference_at"] = (
                item.get("last_viewed_at")
                or item.get("created_at")
                or ""
            )
            candidate["review_reason"] = (
                f"{days}일 이상 열어보지 않음"
                if last_viewed
                else f"작성 후 {days}일 이상 미확인"
            )
            candidates.append(candidate)

        def review_sort_key(item: dict) -> tuple[datetime, int]:
            reference = self.parse_db_timestamp(item.get("review_reference_at"))
            return reference or datetime.min, int(item.get("id", 0))

        return sorted(candidates, key=review_sort_key)[:limit]

    def get_completion_history(self, limit: int = 30) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT id, item_kind, item_id, category_name, item_title,
                   old_stage, new_stage, changed_at
            FROM learning_stage_history
            WHERE new_stage = ?
            ORDER BY changed_at DESC, id DESC
            LIMIT ?
            """,
            (LEARNING_STAGES[2], limit),
        ).fetchall()
        return [dict(row) for row in rows]

    def get_recently_viewed_items(self, limit: int = 8) -> list[dict]:
        results = [
            item
            for item in self.search("")
            if item.get("last_viewed_at")
        ]
        return sorted(
            results,
            key=lambda item: (item.get("last_viewed_at") or "", item.get("id", 0)),
            reverse=True,
        )[:limit]

    @staticmethod
    def shorten(text: str, max_len: int = 58) -> str:
        compact = " ".join((text or "").split())
        if len(compact) <= max_len:
            return compact
        return compact[: max_len - 3] + "..."

    @staticmethod
    def make_tag_summary(tags: list[str]) -> str:
        if not tags:
            return ""
        return "태그: " + ", ".join(tags)

    @staticmethod
    def make_case_title_from_values(title: str = "", diagnosis: str = "", cc: str = "") -> str:
        return title or diagnosis or cc or "제목 없음"

    @classmethod
    def make_case_title(cls, row: sqlite3.Row | dict) -> str:
        if isinstance(row, dict):
            return cls.make_case_title_from_values(
                row.get("title") or "",
                row.get("diagnosis") or "",
                row.get("cc") or "",
            )
        return cls.make_case_title_from_values(
            row["title"] or "",
            row["diagnosis"] or "",
            row["cc"] or "",
        )

    @classmethod
    def make_case_subtitle(cls, row: sqlite3.Row, tags: list[str] | None = None) -> str:
        learning_stage = row["learning_stage"] or LEARNING_STAGES[0]
        tag_summary = cls.make_tag_summary(tags or [])
        tag_part = f" | {tag_summary}" if tag_summary else ""
        diagnosis = row["diagnosis"] or "진단명 없음"
        cc = row["cc"] or "CC 없음"
        return cls.shorten(f"{learning_stage}{tag_part} | 진단: {diagnosis} / CC: {cc}")

    def close(self) -> None:
        self.conn.close()


class DentalArchiveApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.withdraw()

        self.app_config = dict(APP_CONFIG)
        ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
        IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        ATTACHMENTS_DIR.mkdir(parents=True, exist_ok=True)
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

        self.db = ArchiveDatabase(DB_PATH)
        self.security_lock_enabled = True
        self.security_password_hash = ""
        self.security_auto_lock_seconds = DEFAULT_AUTO_LOCK_MINUTES * 60
        self.is_locked = False
        self.lock_overlay: ctk.CTkFrame | None = None
        self.auto_lock_after_id: str | None = None
        self.lock_password_var = StringVar()
        self.new_password_var = StringVar()
        self.confirm_password_var = StringVar()
        self.security_status_var = StringVar()
        self.load_security_settings()
        self.selected_item: dict | None = None
        self.editing_item: dict | None = None
        self.active_tag_filter: str | None = None
        self.thumbnail_images: list[ctk.CTkImage] = []
        self.current_attachments: list[dict] = []
        self.current_detail_full_item: dict | None = None
        self.preview_attachments: list[dict] = []
        self.preview_index = 0
        self.preview_image_ref: ImageTk.PhotoImage | None = None
        self.preview_display_info: dict[str, float | int] = {}
        self.preview_zoom = 1.0
        self.preview_show_original = False
        self.mark_points: list[tuple[int, int]] = []
        self.mark_lines: list[tuple[int, int, int, int, str, int]] = []
        self.mark_strokes: list[list[tuple[int, int, int, int, str, int]]] = []
        self.current_mark_stroke: list[tuple[int, int, int, int, str, int]] = []
        self.last_mark_point: tuple[int, int] | None = None
        self.mark_mode_enabled = False
        self.pending_attachments: dict[str, list[Path]] = {
            "clinical": [],
        }
        self.pending_inline_images: dict[str, dict[str, Path]] = {
            "cc": {},
            "diagnosis": {},
            "treatment_plan": {},
            "other_notes": {},
        }
        self.pending_attachment_frames: dict[str, ctk.CTkFrame] = {}
        self.inline_detail_images: list[object] = []
        self.window_icon_refs: list[ImageTk.PhotoImage] = []
        self.main_categories = self.db.get_main_categories()
        self.category_by_kind = {
            category["kind"]: category
            for category in self.main_categories
        }
        self.clinical_subcategories = self.db.get_subcategories()
        self.sidebar_collapsed = {
            category["kind"]: True
            for category in self.main_categories
        }
        self.clinical_subcategory_collapsed = {
            subcategory: True
            for subcategory in self.clinical_subcategories
        }
        self.knowledge_subcategory_collapsed: dict[tuple[str, str], bool] = {}
        self.recent_views_collapsed = True

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.apply_app_icon()
        self.geometry("1180x760")
        self.minsize(980, 640)
        self.configure(fg_color=UI_BG)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.install_dialog_parenting()

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.search_var = StringVar()
        self.stage_filter_var = StringVar(value=ALL_STAGE_FILTER)
        self.filter_category_var = StringVar(value=ALL_FILTER)
        self.filter_subcategory_var = StringVar(value=ALL_FILTER)
        self.filter_tag_var = StringVar()
        self.sort_var = StringVar(value=SORT_OPTIONS[0])
        self.favorites_only_var = BooleanVar(value=False)
        self.saved_search_var = StringVar(value=SAVED_SEARCH_PLACEHOLDER)
        self.saved_search_by_name: dict[str, dict] = {}
        self.search_options_visible = False
        self.search_after_id: str | None = None
        self.recent_search_terms: list[str] = list(self.app_config.get("recent_search_terms") or [])
        self.last_search_results_count = 0
        self.tag_filter_status_var = StringVar(value="태그 필터: 없음")
        self.attachment_filter_var = StringVar(value=ATTACHMENT_FILTERS[0])
        self.attachment_summary_var = StringVar(value="첨부 파일 0개")
        self.mark_color_var = StringVar(value="빨강")
        self.mark_width_var = StringVar(value="보통")
        self.detail_image_size_var = StringVar(value="보통")
        self.detail_scroll_positions: dict[str, float] = {}
        self.subcategory_var = StringVar(value=self.get_default_subcategory())
        self.case_title_var = StringVar()
        self.case_learning_stage_var = StringVar(value=LEARNING_STAGES[0])
        self.case_tags_var = StringVar()
        self.case_template_var = StringVar(value=TEMPLATE_PLACEHOLDER)
        self.case_phrase_var = StringVar(value=PHRASE_PLACEHOLDER)
        self.case_draft_status_var = StringVar(value="임시저장 없음")
        self.knowledge_title_vars: dict[str, StringVar] = {}
        self.knowledge_subcategory_vars: dict[str, StringVar] = {}
        self.knowledge_stage_vars: dict[str, StringVar] = {}
        self.knowledge_tag_vars: dict[str, StringVar] = {}
        self.knowledge_template_vars: dict[str, StringVar] = {}
        self.knowledge_phrase_vars: dict[str, StringVar] = {}
        self.knowledge_draft_status_vars: dict[str, StringVar] = {}
        self.knowledge_subcategory_menus: dict[str, ctk.CTkOptionMenu] = {}
        self.knowledge_template_menus: dict[str, ctk.CTkOptionMenu] = {}
        self.knowledge_phrase_menus: dict[str, ctk.CTkOptionMenu] = {}
        self.knowledge_textboxes: dict[str, ctk.CTkTextbox] = {}
        self.knowledge_save_buttons: dict[str, ctk.CTkButton] = {}
        self.tab_name_by_kind: dict[str, str] = {}
        self.current_workspace_view = "main"
        self.auto_save_after_id: str | None = None
        self.auto_backup_after_id: str | None = None
        self.settings_window: ctk.CTkToplevel | None = None
        self.maintenance_window: ctk.CTkToplevel | None = None
        self.maintenance_report: dict | None = None
        self.template_manager_window: ctk.CTkToplevel | None = None
        self.phrase_manager_window: ctk.CTkToplevel | None = None
        self.trash_window: ctk.CTkToplevel | None = None
        self.backup_manager_window: ctk.CTkToplevel | None = None
        self.migration_window: ctk.CTkToplevel | None = None
        self.password_window: ctk.CTkToplevel | None = None
        self.about_window: ctk.CTkToplevel | None = None
        self.update_history_window: ctk.CTkToplevel | None = None
        self.about_icon_image: ctk.CTkImage | None = None
        self.learning_dashboard_window: ctk.CTkToplevel | None = None
        self.category_manager_window: ctk.CTkToplevel | None = None
        self.tag_manager_window: ctk.CTkToplevel | None = None
        self.export_window: ctk.CTkToplevel | None = None
        self.last_auto_backup_error_message: str | None = None
        self.preview_window: ctk.CTkToplevel | None = None

        self.build_header()
        self.build_sidebar()
        self.build_detail_area()
        self.refresh_results()
        self.refresh_draft_status_labels()
        self.schedule_auto_save()
        self.schedule_auto_backup_check(delay_ms=5000)
        self.bind_security_activity_events()
        self.schedule_tailwind_style_refresh(self)
        self.after(100, self.show_startup_lock)

    def get_default_subcategory(self) -> str:
        if not self.clinical_subcategories:
            self.clinical_subcategories = self.db.get_subcategories()
        return self.clinical_subcategories[0] if self.clinical_subcategories else ""

    def sync_clinical_subcategories(self) -> list[str]:
        subcategories = self.db.get_subcategories()
        self.clinical_subcategories = subcategories

        if subcategories:
            for subcategory in subcategories:
                self.clinical_subcategory_collapsed.setdefault(subcategory, True)

            for subcategory in list(self.clinical_subcategory_collapsed):
                if subcategory not in subcategories:
                    del self.clinical_subcategory_collapsed[subcategory]

            if self.subcategory_var.get() not in subcategories:
                self.subcategory_var.set(subcategories[0])
        else:
            self.subcategory_var.set("")

        if hasattr(self, "subcategory_menu"):
            self.subcategory_menu.configure(values=subcategories)

        return subcategories

    def sync_main_categories(self) -> list[dict]:
        self.main_categories = self.db.get_main_categories()
        self.category_by_kind = {
            category["kind"]: category
            for category in self.main_categories
        }

        for category in self.main_categories:
            kind = category["kind"]
            self.sidebar_collapsed.setdefault(kind, True)
            if kind != "clinical":
                self.ensure_knowledge_state(kind)

        active_kinds = {category["kind"] for category in self.main_categories}
        for kind in list(self.sidebar_collapsed):
            if kind not in active_kinds:
                del self.sidebar_collapsed[kind]
        for collapse_key in list(self.knowledge_subcategory_collapsed):
            if collapse_key[0] not in active_kinds:
                del self.knowledge_subcategory_collapsed[collapse_key]

        return self.main_categories

    def ensure_knowledge_state(self, kind: str) -> None:
        self.pending_attachments.setdefault(kind, [])
        self.knowledge_title_vars.setdefault(kind, StringVar())
        self.knowledge_stage_vars.setdefault(kind, StringVar(value=LEARNING_STAGES[0]))
        self.knowledge_tag_vars.setdefault(kind, StringVar())
        self.knowledge_template_vars.setdefault(kind, StringVar(value=TEMPLATE_PLACEHOLDER))
        self.knowledge_phrase_vars.setdefault(kind, StringVar(value=PHRASE_PLACEHOLDER))
        self.knowledge_draft_status_vars.setdefault(kind, StringVar(value="임시저장 없음"))
        if kind not in self.knowledge_subcategory_vars:
            self.knowledge_subcategory_vars[kind] = StringVar(
                value=self.get_default_knowledge_subcategory(kind)
            )

    def get_default_knowledge_subcategory(self, kind: str) -> str:
        subcategories = self.db.get_subcategories_for_kind(kind)
        return subcategories[0] if subcategories else DEFAULT_KNOWLEDGE_SUBCATEGORY

    def sync_knowledge_subcategories(self, kind: str) -> list[str]:
        subcategories = self.db.get_subcategories_for_kind(kind)
        if not subcategories:
            subcategories = [DEFAULT_KNOWLEDGE_SUBCATEGORY]

        self.ensure_knowledge_state(kind)
        if self.knowledge_subcategory_vars[kind].get() not in subcategories:
            self.knowledge_subcategory_vars[kind].set(subcategories[0])

        for subcategory in subcategories:
            self.knowledge_subcategory_collapsed.setdefault((kind, subcategory), True)
        for collapse_key in list(self.knowledge_subcategory_collapsed):
            key_kind, key_subcategory = collapse_key
            if key_kind == kind and key_subcategory not in subcategories:
                del self.knowledge_subcategory_collapsed[collapse_key]

        menu = self.knowledge_subcategory_menus.get(kind)
        if menu is not None:
            menu.configure(values=subcategories)
        return subcategories

    def get_category_label(self, kind: str) -> str:
        category = self.category_by_kind.get(kind) or self.db.get_main_category_by_kind(kind)
        if category is None:
            return "카테고리"
        return category["name"]

    def get_template_options(self, target_kind: str) -> list[str]:
        return [
            TEMPLATE_PLACEHOLDER,
            *[
                template["name"]
                for template in self.db.get_input_templates(target_kind)
            ],
        ]

    def get_phrase_options(self) -> list[str]:
        return [
            PHRASE_PLACEHOLDER,
            *[
                phrase["name"]
                for phrase in self.db.get_quick_phrases()
            ],
        ]

    def get_filter_category_options(self) -> list[str]:
        return [ALL_FILTER, *[category["name"] for category in self.main_categories]]

    def get_selected_filter_category_kind(self) -> str | None:
        selected_name = self.filter_category_var.get()
        if not selected_name or selected_name == ALL_FILTER:
            return None
        for category in self.main_categories:
            if category["name"] == selected_name:
                return category["kind"]
        return None

    def get_filter_subcategory_options(self) -> list[str]:
        category_kind = self.get_selected_filter_category_kind()
        if category_kind:
            subcategories = self.db.get_subcategories_for_kind(category_kind)
        else:
            names: list[str] = []
            for category in self.main_categories:
                names.extend(self.db.get_subcategories_for_kind(category["kind"]))
            subcategories = sorted(set(names))
        return [ALL_FILTER, *subcategories]

    def get_saved_search_options(self) -> list[str]:
        saved_searches = self.db.get_saved_searches()
        self.saved_search_by_name = {
            search["name"]: search
            for search in saved_searches
        }
        return [SAVED_SEARCH_PLACEHOLDER, *self.saved_search_by_name.keys()]

    def refresh_saved_search_options(self) -> None:
        options = self.get_saved_search_options()
        if self.saved_search_var.get() not in options:
            self.saved_search_var.set(SAVED_SEARCH_PLACEHOLDER)
        if hasattr(self, "saved_search_menu"):
            self.saved_search_menu.configure(values=options)

    def on_search_keyword_changed(self, event=None) -> None:
        if event is not None and getattr(event, "keysym", "") in {"Return", "KP_Enter"}:
            return
        if self.search_after_id is not None:
            try:
                self.after_cancel(self.search_after_id)
            except Exception:
                pass
            self.search_after_id = None
        self.search_after_id = self.after(SEARCH_DEBOUNCE_MS, self.apply_debounced_search)

    def apply_debounced_search(self) -> None:
        self.search_after_id = None
        self.remember_recent_search_term(self.search_var.get())
        self.refresh_results()

    def run_search_now(self, event=None):
        if self.search_after_id is not None:
            try:
                self.after_cancel(self.search_after_id)
            except Exception:
                pass
            self.search_after_id = None
        self.apply_debounced_search()
        return "break"

    def remember_recent_search_term(self, keyword: str) -> None:
        keyword = " ".join((keyword or "").split())
        if len(keyword) < 2:
            return
        keyword_key = keyword.casefold()
        existing = [
            term
            for term in self.recent_search_terms
            if not (
                term.casefold() == keyword_key
                or term.casefold().startswith(keyword_key)
                or keyword_key.startswith(term.casefold())
            )
        ]
        self.recent_search_terms = [keyword, *existing][:8]
        self.app_config["recent_search_terms"] = self.recent_search_terms
        try:
            save_app_config(self.app_config)
        except Exception:
            pass
        self.refresh_recent_search_row()

    def refresh_recent_search_row(self) -> None:
        if not hasattr(self, "recent_search_row"):
            return
        for child in self.recent_search_row.winfo_children():
            child.destroy()

        if not self.recent_search_terms:
            self.recent_search_row.grid_remove()
            return

        self.recent_search_row.grid()
        ctk.CTkLabel(
            self.recent_search_row,
            text="최근 검색",
            text_color=UI_SUBTLE_TEXT,
        ).grid(row=0, column=0, padx=(0, 10), sticky="w")

        chip_row = ctk.CTkFrame(self.recent_search_row, fg_color="transparent")
        chip_row.grid(row=0, column=1, sticky="ew")
        for index, term in enumerate(self.recent_search_terms[:6]):
            ctk.CTkButton(
                chip_row,
                text=ArchiveDatabase.shorten(term, 18),
                width=72,
                height=28,
                fg_color=UI_PANEL,
                hover_color=UI_NAV_HOVER,
                text_color=UI_TEXT,
                command=lambda selected=term: self.apply_recent_search_term(selected),
            ).grid(row=0, column=index, padx=(0, 6), sticky="w")

        ctk.CTkButton(
            self.recent_search_row,
            text="비우기",
            width=64,
            height=28,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.clear_recent_search_terms,
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

    def apply_recent_search_term(self, keyword: str) -> None:
        self.search_var.set(keyword)
        self.remember_recent_search_term(keyword)
        self.refresh_results()

    def clear_recent_search_terms(self) -> None:
        self.recent_search_terms = []
        self.app_config["recent_search_terms"] = []
        try:
            save_app_config(self.app_config)
        except Exception:
            pass
        self.refresh_recent_search_row()
        self.refresh_results()

    def get_category_name_by_kind(self, kind: str) -> str:
        if not kind:
            return ALL_FILTER
        for category in self.main_categories:
            if category["kind"] == kind:
                return category["name"]
        return ALL_FILTER

    def apply_saved_search(self, selected_name: str | None = None) -> None:
        name = selected_name or self.saved_search_var.get()
        if not name or name == SAVED_SEARCH_PLACEHOLDER:
            return

        saved_search = self.saved_search_by_name.get(name)
        if saved_search is None:
            self.refresh_saved_search_options()
            saved_search = self.saved_search_by_name.get(name)
        if saved_search is None:
            return

        self.search_var.set(saved_search.get("keyword") or "")
        self.remember_recent_search_term(self.search_var.get())
        self.stage_filter_var.set(saved_search.get("learning_stage") or ALL_STAGE_FILTER)
        self.filter_category_var.set(
            self.get_category_name_by_kind(saved_search.get("category_filter") or "")
        )
        self.refresh_filter_options()
        self.filter_subcategory_var.set(saved_search.get("subcategory_filter") or ALL_FILTER)
        if self.filter_subcategory_var.get() not in self.get_filter_subcategory_options():
            self.filter_subcategory_var.set(ALL_FILTER)
        self.filter_tag_var.set(saved_search.get("tag_filter") or "")
        self.active_tag_filter = (saved_search.get("tag_filter") or "").strip() or None
        if self.active_tag_filter:
            self.tag_filter_status_var.set(f"태그 필터: #{self.active_tag_filter}")
            self.clear_tag_filter_button.configure(state="normal")
        else:
            self.tag_filter_status_var.set("태그 필터: 없음")
            self.clear_tag_filter_button.configure(state="disabled")
        self.favorites_only_var.set(bool(saved_search.get("favorites_only")))
        self.sort_var.set(saved_search.get("sort_option") or SORT_OPTIONS[0])
        self.refresh_results()

    def save_current_search_filter(self) -> None:
        dialog = ctk.CTkInputDialog(
            text="현재 검색 조건 이름을 입력하세요.",
            title="검색 조건 저장",
        )
        name = dialog.get_input()
        if name is None:
            return

        try:
            saved_name = self.db.save_search_filter(
                name,
                self.search_var.get(),
                self.stage_filter_var.get(),
                self.get_selected_filter_category_kind() or "",
                self.filter_subcategory_var.get(),
                self.get_effective_tag_filter() or "",
                self.favorites_only_var.get(),
                self.sort_var.get(),
            )
            self.refresh_saved_search_options()
            self.saved_search_var.set(saved_name)
            messagebox.showinfo("검색 조건 저장", f"{saved_name} 조건을 저장했습니다.")
        except Exception as exc:
            messagebox.showerror("검색 조건 저장 실패", str(exc))

    def delete_selected_saved_search(self) -> None:
        name = self.saved_search_var.get()
        if not name or name == SAVED_SEARCH_PLACEHOLDER:
            messagebox.showwarning("검색 조건 선택", "삭제할 저장 검색 조건을 먼저 선택해 주세요.")
            return

        saved_search = self.saved_search_by_name.get(name)
        if saved_search is None:
            messagebox.showwarning("검색 조건 없음", "저장된 검색 조건을 찾을 수 없습니다.")
            self.refresh_saved_search_options()
            return

        if not messagebox.askyesno("검색 조건 삭제", f"{name} 조건을 삭제할까요?"):
            return

        try:
            self.db.delete_saved_search(int(saved_search["id"]))
            self.refresh_saved_search_options()
            messagebox.showinfo("검색 조건 삭제", "저장 검색 조건을 삭제했습니다.")
        except Exception as exc:
            messagebox.showerror("검색 조건 삭제 실패", str(exc))

    def refresh_filter_options(self) -> None:
        category_options = self.get_filter_category_options()
        if self.filter_category_var.get() not in category_options:
            self.filter_category_var.set(ALL_FILTER)
        if hasattr(self, "filter_category_menu"):
            self.filter_category_menu.configure(values=category_options)

        subcategory_options = self.get_filter_subcategory_options()
        if self.filter_subcategory_var.get() not in subcategory_options:
            self.filter_subcategory_var.set(ALL_FILTER)
        if hasattr(self, "filter_subcategory_menu"):
            self.filter_subcategory_menu.configure(values=subcategory_options)

    def on_filter_category_changed(self, _value: str | None = None) -> None:
        self.filter_subcategory_var.set(ALL_FILTER)
        self.refresh_filter_options()
        self.refresh_results()

    def on_filter_tag_changed(self) -> None:
        typed_tag = self.filter_tag_var.get().strip()
        self.active_tag_filter = typed_tag.lstrip("#").strip() if typed_tag else None
        if self.active_tag_filter:
            self.tag_filter_status_var.set(f"태그 필터: #{self.active_tag_filter}")
            self.clear_tag_filter_button.configure(state="normal")
        else:
            self.tag_filter_status_var.set("태그 필터: 없음")
            self.clear_tag_filter_button.configure(state="disabled")
        self.refresh_results()

    def get_effective_tag_filter(self) -> str | None:
        typed_tag = self.filter_tag_var.get().strip()
        if typed_tag:
            return typed_tag.lstrip("#").strip()
        return self.active_tag_filter

    def build_header(self) -> None:
        header = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=UI_BG,
            border_width=0,
        )
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        title = ctk.CTkButton(
            header,
            text=APP_NAME,
            width=132,
            height=34,
            corner_radius=9,
            fg_color="transparent",
            hover_color=UI_NAV_HOVER,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=UI_TEXT,
            command=self.show_main_area,
        )
        title.grid(row=0, column=0, padx=(24, 16), pady=12, sticky="w")

        search_entry = ctk.CTkEntry(
            header,
            textvariable=self.search_var,
            placeholder_text="검색어 또는 태그 입력",
            height=34,
            corner_radius=10,
            fg_color=UI_SURFACE,
            border_color=UI_BORDER,
        )
        search_entry.grid(row=0, column=1, padx=10, pady=12, sticky="ew")
        search_entry.bind("<KeyRelease>", self.on_search_keyword_changed)
        search_entry.bind("<Return>", self.run_search_now)
        search_entry.bind("<KP_Enter>", self.run_search_now)

        self.search_options_button = ctk.CTkButton(
            header,
            text="검색 옵션",
            width=88,
            height=34,
            corner_radius=9,
            fg_color="transparent",
            hover_color=UI_NAV_HOVER,
            border_width=1,
            border_color=UI_BORDER,
            text_color=UI_LINK,
            command=self.toggle_search_options,
        )
        self.search_options_button.grid(row=0, column=2, padx=6, pady=12)

        record_button = ctk.CTkButton(
            header,
            text="기록하기",
            width=92,
            height=34,
            corner_radius=9,
            fg_color=UI_PRIMARY,
            hover_color=UI_PRIMARY_HOVER,
            command=self.show_record_area,
        )
        record_button.grid(row=0, column=3, padx=6, pady=12)

        learning_button = ctk.CTkButton(
            header,
            text="학습",
            width=62,
            height=34,
            corner_radius=9,
            fg_color="transparent",
            hover_color=UI_NAV_HOVER,
            text_color=UI_TEXT,
            command=self.open_learning_dashboard,
        )
        learning_button.grid(row=0, column=4, padx=4, pady=12)

        category_button = ctk.CTkButton(
            header,
            text="카테고리",
            width=76,
            height=34,
            corner_radius=9,
            fg_color="transparent",
            hover_color=UI_NAV_HOVER,
            text_color=UI_TEXT,
            command=self.open_category_manager,
        )
        category_button.grid(row=0, column=5, padx=4, pady=12)

        settings_button = ctk.CTkButton(
            header,
            text="설정",
            width=58,
            height=34,
            corner_radius=9,
            fg_color="transparent",
            hover_color=UI_NAV_HOVER,
            text_color=UI_TEXT,
            command=self.open_settings_window,
        )
        settings_button.grid(row=0, column=6, padx=(4, 24), pady=12)

        self.search_options_frame = ctk.CTkFrame(
            header,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        self.search_options_frame.grid(row=1, column=0, columnspan=7, padx=24, pady=(0, 16), sticky="ew")
        self.search_options_frame.grid_columnconfigure(0, weight=1)

        self.recent_search_row = ctk.CTkFrame(self.search_options_frame, fg_color="transparent")
        self.recent_search_row.grid(row=0, column=0, padx=16, pady=(12, 0), sticky="ew")
        self.recent_search_row.grid_columnconfigure(1, weight=1)

        stage_row = ctk.CTkFrame(self.search_options_frame, fg_color="transparent")
        stage_row.grid(row=1, column=0, padx=16, pady=(10, 0), sticky="ew")
        stage_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(stage_row, text="학습 단계").grid(
            row=0,
            column=0,
            padx=(0, 12),
            pady=0,
            sticky="w",
        )

        self.stage_filter_control = ctk.CTkSegmentedButton(
            stage_row,
            values=[ALL_STAGE_FILTER, *LEARNING_STAGES],
            variable=self.stage_filter_var,
            command=lambda _value: self.refresh_results(),
        )
        self.stage_filter_control.grid(row=0, column=1, sticky="w")

        self.tag_filter_label = ctk.CTkLabel(
            stage_row,
            textvariable=self.tag_filter_status_var,
            anchor="w",
        )
        self.tag_filter_label.grid(row=0, column=2, padx=(18, 8), sticky="w")

        self.clear_tag_filter_button = ctk.CTkButton(
            stage_row,
            text="태그 해제",
            width=82,
            state="disabled",
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.clear_tag_filter,
        )
        self.clear_tag_filter_button.grid(row=0, column=3, sticky="w")

        filter_row = ctk.CTkFrame(self.search_options_frame, fg_color="transparent")
        filter_row.grid(row=2, column=0, padx=16, pady=(10, 14), sticky="ew")
        filter_row.grid_columnconfigure(7, weight=1)

        ctk.CTkLabel(filter_row, text="카테고리").grid(
            row=0,
            column=0,
            padx=(0, 8),
            sticky="w",
        )
        self.filter_category_menu = ctk.CTkOptionMenu(
            filter_row,
            values=self.get_filter_category_options(),
            variable=self.filter_category_var,
            width=150,
            command=self.on_filter_category_changed,
        )
        self.filter_category_menu.grid(row=0, column=1, padx=(0, 12), sticky="w")

        ctk.CTkLabel(filter_row, text="하위").grid(row=0, column=2, padx=(0, 8), sticky="w")
        self.filter_subcategory_menu = ctk.CTkOptionMenu(
            filter_row,
            values=self.get_filter_subcategory_options(),
            variable=self.filter_subcategory_var,
            width=150,
            command=lambda _value: self.refresh_results(),
        )
        self.filter_subcategory_menu.grid(row=0, column=3, padx=(0, 12), sticky="w")

        ctk.CTkLabel(filter_row, text="태그").grid(row=0, column=4, padx=(0, 8), sticky="w")
        filter_tag_entry = ctk.CTkEntry(
            filter_row,
            textvariable=self.filter_tag_var,
            placeholder_text="태그명",
            height=32,
            width=130,
        )
        filter_tag_entry.grid(row=0, column=5, padx=(0, 12), sticky="w")
        filter_tag_entry.bind("<KeyRelease>", lambda _event: self.on_filter_tag_changed())

        self.favorites_only_checkbox = ctk.CTkCheckBox(
            filter_row,
            text="중요만",
            variable=self.favorites_only_var,
            command=self.refresh_results,
        )
        self.favorites_only_checkbox.grid(row=0, column=6, padx=(0, 12), sticky="w")

        self.sort_menu = ctk.CTkOptionMenu(
            filter_row,
            values=SORT_OPTIONS,
            variable=self.sort_var,
            width=130,
            command=lambda _value: self.refresh_results(),
        )
        self.sort_menu.grid(row=0, column=7, padx=(0, 12), sticky="w")

        ctk.CTkButton(
            filter_row,
            text="필터 초기화",
            width=96,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.clear_search,
        ).grid(row=0, column=8, sticky="e")

        saved_row = ctk.CTkFrame(filter_row, fg_color="transparent")
        saved_row.grid(row=1, column=0, columnspan=9, pady=(10, 0), sticky="ew")
        saved_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(saved_row, text="저장 검색").grid(
            row=0,
            column=0,
            padx=(0, 8),
            sticky="w",
        )
        self.saved_search_menu = ctk.CTkOptionMenu(
            saved_row,
            values=self.get_saved_search_options(),
            variable=self.saved_search_var,
            width=220,
            command=self.apply_saved_search,
        )
        self.saved_search_menu.grid(row=0, column=1, padx=(0, 8), sticky="w")
        ctk.CTkButton(
            saved_row,
            text="현재 조건 저장",
            width=112,
            command=self.save_current_search_filter,
        ).grid(row=0, column=2, padx=(0, 8), sticky="e")
        ctk.CTkButton(
            saved_row,
            text="삭제",
            width=64,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.delete_selected_saved_search,
        ).grid(row=0, column=3, sticky="e")
        self.sync_search_options_visibility()

    def toggle_search_options(self) -> None:
        self.search_options_visible = not self.search_options_visible
        self.sync_search_options_visibility()

    def sync_search_options_visibility(self) -> None:
        if not hasattr(self, "search_options_frame"):
            return

        if self.search_options_visible:
            self.search_options_frame.grid()
            if hasattr(self, "search_options_button"):
                self.search_options_button.configure(text="옵션 숨김")
            return

        self.search_options_frame.grid_remove()
        self.refresh_recent_search_row()
        if hasattr(self, "search_options_button"):
            self.search_options_button.configure(text="검색 옵션")

    def apply_app_icon(self, window=None) -> None:
        target = window or self
        if APP_ICON_PATH.exists():
            try:
                if target is self:
                    target.iconbitmap(default=str(APP_ICON_PATH))
                target.iconbitmap(str(APP_ICON_PATH))
                return
            except Exception:
                pass

        if not APP_ICON_PNG_PATH.exists():
            return

        try:
            with Image.open(APP_ICON_PNG_PATH) as icon_image:
                photo = ImageTk.PhotoImage(icon_image.resize((256, 256)))
            target.iconphoto(True, photo)
            self.window_icon_refs.append(photo)
        except Exception:
            pass

    def load_security_settings(self) -> None:
        self.security_lock_enabled = (
            self.db.get_app_setting(PASSWORD_LOCK_ENABLED_SETTING_KEY, "1") != "0"
        )
        self.security_password_hash = self.db.get_app_setting(PASSWORD_HASH_SETTING_KEY, "")
        default_seconds = DEFAULT_AUTO_LOCK_MINUTES * 60
        stored_seconds = self.db.get_app_setting(
            AUTO_LOCK_SECONDS_SETTING_KEY,
            str(default_seconds),
        )
        try:
            seconds = int(stored_seconds)
        except (TypeError, ValueError):
            seconds = default_seconds
        self.security_auto_lock_seconds = max(0, seconds)

    def password_is_configured(self) -> bool:
        return bool(self.security_password_hash)

    def password_lock_is_active(self) -> bool:
        return self.security_lock_enabled and self.password_is_configured()

    @staticmethod
    def hash_password(password: str) -> str:
        salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            PASSWORD_HASH_ITERATIONS,
        )
        return "$".join(
            [
                "pbkdf2_sha256",
                str(PASSWORD_HASH_ITERATIONS),
                base64.b64encode(salt).decode("ascii"),
                base64.b64encode(digest).decode("ascii"),
            ]
        )

    @staticmethod
    def verify_password(password: str, stored_hash: str) -> bool:
        try:
            algorithm, iterations_text, salt_text, digest_text = stored_hash.split("$", 3)
            if algorithm != "pbkdf2_sha256":
                return False
            iterations = int(iterations_text)
            salt = base64.b64decode(salt_text.encode("ascii"))
            expected_digest = base64.b64decode(digest_text.encode("ascii"))
            actual_digest = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt,
                iterations,
            )
            return hmac.compare_digest(actual_digest, expected_digest)
        except Exception:
            return False

    def set_security_password(self, password: str) -> None:
        password_hash = self.hash_password(password)
        self.db.set_app_setting(PASSWORD_LOCK_ENABLED_SETTING_KEY, "1")
        self.db.set_app_setting(PASSWORD_HASH_SETTING_KEY, password_hash)
        self.security_lock_enabled = True
        self.security_password_hash = password_hash
        self.reschedule_auto_lock()

    def set_auto_lock_seconds(self, seconds: int) -> None:
        seconds = max(0, int(seconds))
        self.db.set_app_setting(AUTO_LOCK_SECONDS_SETTING_KEY, str(seconds))
        self.security_auto_lock_seconds = seconds
        self.reschedule_auto_lock()

    def bind_security_activity_events(self) -> None:
        for sequence in ("<KeyPress>", "<ButtonPress>", "<MouseWheel>", "<Motion>"):
            self.bind_all(sequence, self.note_user_activity, add="+")

    def note_user_activity(self, _event=None) -> None:
        if self.is_locked:
            return
        self.reschedule_auto_lock()

    def cancel_auto_lock_timer(self) -> None:
        if self.auto_lock_after_id is not None:
            try:
                self.after_cancel(self.auto_lock_after_id)
            except Exception:
                pass
            self.auto_lock_after_id = None

    def reschedule_auto_lock(self) -> None:
        self.cancel_auto_lock_timer()
        if (
            self.password_lock_is_active()
            and not self.is_locked
            and self.security_auto_lock_seconds > 0
        ):
            self.auto_lock_after_id = self.after(
                self.security_auto_lock_seconds * 1000,
                self.lock_due_to_inactivity,
            )

    def lock_due_to_inactivity(self) -> None:
        self.auto_lock_after_id = None
        if self.is_locked or not self.password_lock_is_active():
            return
        self.lock_app(reason="일정 시간 사용하지 않아 자동으로 잠겼습니다.")

    def show_startup_lock(self) -> None:
        if not self.security_lock_enabled:
            self.deiconify()
            self.lift()
            self.focus_force()
            return
        self.lock_app(startup=True)
        self.deiconify()
        self.lift()
        self.focus_force()

    def lock_app(self, startup: bool = False, reason: str = "") -> None:
        if not self.security_lock_enabled:
            return
        self.cancel_auto_lock_timer()
        if self.is_locked and self.lock_overlay is not None:
            self.lock_overlay.lift()
            return

        if not startup:
            try:
                self.save_all_drafts(manual=False)
            except Exception:
                pass
            self.close_sensitive_windows_for_lock()

        self.is_locked = True
        self.lock_password_var.set("")
        self.new_password_var.set("")
        self.confirm_password_var.set("")
        self.security_status_var.set(reason)
        self.render_lock_overlay()

    def close_sensitive_windows_for_lock(self) -> None:
        for attr_name in (
            "settings_window",
            "maintenance_window",
            "template_manager_window",
            "phrase_manager_window",
            "trash_window",
            "backup_manager_window",
            "migration_window",
            "password_window",
            "about_window",
            "update_history_window",
            "learning_dashboard_window",
            "category_manager_window",
            "tag_manager_window",
            "export_window",
            "preview_window",
        ):
            window = getattr(self, attr_name, None)
            try:
                if window is not None and window.winfo_exists():
                    window.destroy()
            except Exception:
                pass
            setattr(self, attr_name, None)

    def render_lock_overlay(self) -> None:
        if self.lock_overlay is not None:
            try:
                self.lock_overlay.destroy()
            except Exception:
                pass

        self.lock_overlay = ctk.CTkFrame(self, corner_radius=0, fg_color=UI_BG)
        self.lock_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lock_overlay.grid_columnconfigure(0, weight=1)
        self.lock_overlay.grid_rowconfigure(0, weight=1)

        card = ctk.CTkFrame(
            self.lock_overlay,
            fg_color=UI_SURFACE,
            corner_radius=18,
            border_width=1,
            border_color=UI_BORDER,
        )
        card.grid(row=0, column=0, padx=28, pady=28)
        card.grid_columnconfigure(0, weight=1)

        if self.password_is_configured():
            self.render_unlock_form(card)
        else:
            self.render_initial_password_form(card)

        self.lock_overlay.lift()
        self.apply_tailwind_widget_styles(self.lock_overlay)

    def render_unlock_form(self, card: ctk.CTkFrame) -> None:
        ctk.CTkLabel(
            card,
            text=f"{APP_NAME} 잠금",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=UI_TEXT,
        ).grid(row=0, column=0, padx=30, pady=(28, 8), sticky="ew")
        ctk.CTkLabel(
            card,
            text="비밀번호를 입력하세요.",
            text_color=UI_SUBTLE_TEXT,
        ).grid(row=1, column=0, padx=30, pady=(0, 18), sticky="ew")

        password_entry = ctk.CTkEntry(
            card,
            textvariable=self.lock_password_var,
            show="*",
            width=320,
            height=40,
            placeholder_text="비밀번호",
        )
        password_entry.grid(row=2, column=0, padx=30, pady=(0, 10), sticky="ew")
        password_entry.bind("<Return>", lambda _event: self.unlock_from_overlay())

        ctk.CTkLabel(
            card,
            textvariable=self.security_status_var,
            text_color=UI_SUBTLE_TEXT,
            wraplength=320,
        ).grid(row=3, column=0, padx=30, pady=(0, 12), sticky="ew")

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=4, column=0, padx=30, pady=(0, 28), sticky="ew")
        button_row.grid_columnconfigure(0, weight=1)
        ctk.CTkButton(
            button_row,
            text="잠금 해제",
            height=38,
            command=self.unlock_from_overlay,
        ).grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(
            button_row,
            text="종료",
            height=38,
            width=84,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.on_close,
        ).grid(row=0, column=1, padx=(8, 0))

        password_entry.focus_set()

    def render_initial_password_form(self, card: ctk.CTkFrame) -> None:
        ctk.CTkLabel(
            card,
            text="비밀번호 설정",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=UI_TEXT,
        ).grid(row=0, column=0, padx=30, pady=(28, 8), sticky="ew")
        ctk.CTkLabel(
            card,
            text="개인 기록 보호를 위해 처음 사용할 비밀번호를 설정하세요.",
            text_color=UI_SUBTLE_TEXT,
            wraplength=340,
        ).grid(row=1, column=0, padx=30, pady=(0, 18), sticky="ew")

        first_entry = ctk.CTkEntry(
            card,
            textvariable=self.new_password_var,
            show="*",
            width=340,
            height=40,
            placeholder_text="새 비밀번호",
        )
        first_entry.grid(row=2, column=0, padx=30, pady=(0, 10), sticky="ew")
        confirm_entry = ctk.CTkEntry(
            card,
            textvariable=self.confirm_password_var,
            show="*",
            height=40,
            placeholder_text="비밀번호 확인",
        )
        confirm_entry.grid(row=3, column=0, padx=30, pady=(0, 10), sticky="ew")
        confirm_entry.bind("<Return>", lambda _event: self.set_initial_password_from_overlay())

        ctk.CTkLabel(
            card,
            textvariable=self.security_status_var,
            text_color=UI_SUBTLE_TEXT,
            wraplength=340,
        ).grid(row=4, column=0, padx=30, pady=(0, 12), sticky="ew")

        ctk.CTkButton(
            card,
            text="비밀번호 설정",
            height=38,
            command=self.set_initial_password_from_overlay,
        ).grid(row=5, column=0, padx=30, pady=(0, 28), sticky="ew")
        first_entry.focus_set()

    def unlock_from_overlay(self) -> None:
        password = self.lock_password_var.get()
        if not self.verify_password(password, self.security_password_hash):
            self.security_status_var.set("비밀번호가 맞지 않습니다.")
            self.lock_password_var.set("")
            return
        self.unlock_app()

    def set_initial_password_from_overlay(self) -> None:
        password = self.new_password_var.get()
        confirm = self.confirm_password_var.get()
        try:
            self.validate_new_password(password, confirm)
            self.set_security_password(password)
            self.unlock_app()
            messagebox.showinfo("비밀번호 설정", "비밀번호 잠금을 설정했습니다.")
        except Exception as exc:
            self.security_status_var.set(str(exc))

    def unlock_app(self) -> None:
        self.is_locked = False
        self.lock_password_var.set("")
        self.new_password_var.set("")
        self.confirm_password_var.set("")
        self.security_status_var.set("")
        if self.lock_overlay is not None:
            try:
                self.lock_overlay.destroy()
            except Exception:
                pass
            self.lock_overlay = None
        self.reschedule_auto_lock()

    @staticmethod
    def validate_new_password(password: str, confirm: str) -> None:
        if len(password) < 4:
            raise ValueError("비밀번호는 4자 이상으로 설정하세요.")
        if password != confirm:
            raise ValueError("비밀번호 확인이 일치하지 않습니다.")

    def open_password_change_window(self) -> None:
        if self.password_window is not None and self.password_window.winfo_exists():
            self.bring_popup_to_front(self.password_window)
            return

        title_text = "비밀번호 변경" if self.password_is_configured() else "비밀번호 설정"
        self.password_window = ctk.CTkToplevel(self)
        self.password_window.title(title_text)
        self.password_window.geometry("420x360")
        self.password_window.minsize(380, 320)
        self.style_popup_window(self.password_window)
        self.password_window.transient(self)
        self.password_window.protocol("WM_DELETE_WINDOW", self.close_password_window)

        current_var = StringVar()
        new_var = StringVar()
        confirm_var = StringVar()
        status_var = StringVar()

        card = ctk.CTkFrame(
            self.password_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        card.pack(fill="both", expand=True, padx=22, pady=22)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=title_text,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=UI_TEXT,
        ).grid(row=0, column=0, padx=18, pady=(18, 12), sticky="ew")

        row_index = 1
        if self.password_is_configured():
            current_entry = ctk.CTkEntry(
                card,
                textvariable=current_var,
                show="*",
                placeholder_text="현재 비밀번호",
                height=38,
            )
            current_entry.grid(row=row_index, column=0, padx=18, pady=(0, 10), sticky="ew")
            row_index += 1
        else:
            current_entry = None

        new_entry = ctk.CTkEntry(
            card,
            textvariable=new_var,
            show="*",
            placeholder_text="새 비밀번호",
            height=38,
        )
        new_entry.grid(row=row_index, column=0, padx=18, pady=(0, 10), sticky="ew")
        row_index += 1
        confirm_entry = ctk.CTkEntry(
            card,
            textvariable=confirm_var,
            show="*",
            placeholder_text="비밀번호 확인",
            height=38,
        )
        confirm_entry.grid(row=row_index, column=0, padx=18, pady=(0, 10), sticky="ew")
        confirm_entry.bind(
            "<Return>",
            lambda _event: self.save_password_change(
                current_var,
                new_var,
                confirm_var,
                status_var,
            ),
        )
        row_index += 1

        ctk.CTkLabel(
            card,
            textvariable=status_var,
            text_color=UI_SUBTLE_TEXT,
            wraplength=330,
        ).grid(row=row_index, column=0, padx=18, pady=(0, 12), sticky="ew")
        row_index += 1

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=row_index, column=0, padx=18, pady=(0, 18), sticky="e")
        ctk.CTkButton(
            button_row,
            text="취소",
            width=86,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.close_password_window,
        ).grid(row=0, column=0, padx=(0, 8))
        ctk.CTkButton(
            button_row,
            text="저장",
            width=96,
            command=lambda: self.save_password_change(
                current_var,
                new_var,
                confirm_var,
                status_var,
            ),
        ).grid(row=0, column=1)

        (current_entry or new_entry).focus_set()

    def save_password_change(
        self,
        current_var: StringVar,
        new_var: StringVar,
        confirm_var: StringVar,
        status_var: StringVar,
    ) -> None:
        if self.password_is_configured() and not self.verify_password(
            current_var.get(),
            self.security_password_hash,
        ):
            status_var.set("현재 비밀번호가 맞지 않습니다.")
            current_var.set("")
            return

        try:
            self.validate_new_password(new_var.get(), confirm_var.get())
            self.set_security_password(new_var.get())
            self.close_password_window()
            if self.settings_window is not None and self.settings_window.winfo_exists():
                self.close_settings_window()
                self.open_settings_window()
            messagebox.showinfo("비밀번호 변경", "비밀번호를 변경했습니다.")
        except Exception as exc:
            status_var.set(str(exc))

    def disable_password_lock(self) -> None:
        if not self.security_lock_enabled:
            messagebox.showinfo("비밀번호 잠금", "비밀번호 잠금이 이미 꺼져 있습니다.")
            return
        if not self.password_is_configured():
            messagebox.showinfo("비밀번호 잠금", "현재 설정된 비밀번호가 없습니다.")
            return
        if not messagebox.askyesno(
            "비밀번호 잠금 끄기",
            "앱 실행 시 비밀번호 잠금을 끌까요?",
        ):
            return
        self.open_password_disable_window()

    def open_password_disable_window(self) -> None:
        if self.password_window is not None and self.password_window.winfo_exists():
            self.bring_popup_to_front(self.password_window)
            return

        self.password_window = ctk.CTkToplevel(self)
        self.password_window.title("비밀번호 확인")
        self.password_window.geometry("400x260")
        self.password_window.minsize(360, 240)
        self.style_popup_window(self.password_window)
        self.password_window.transient(self)
        self.password_window.protocol("WM_DELETE_WINDOW", self.close_password_window)

        password_var = StringVar()
        status_var = StringVar()

        card = ctk.CTkFrame(
            self.password_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        card.pack(fill="both", expand=True, padx=22, pady=22)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="비밀번호 잠금 끄기",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=UI_TEXT,
        ).grid(row=0, column=0, padx=18, pady=(18, 12), sticky="ew")
        password_entry = ctk.CTkEntry(
            card,
            textvariable=password_var,
            show="*",
            placeholder_text="현재 비밀번호",
            height=38,
        )
        password_entry.grid(row=1, column=0, padx=18, pady=(0, 10), sticky="ew")
        password_entry.bind(
            "<Return>",
            lambda _event: self.confirm_disable_password_lock(password_var, status_var),
        )
        ctk.CTkLabel(
            card,
            textvariable=status_var,
            text_color=UI_SUBTLE_TEXT,
        ).grid(row=2, column=0, padx=18, pady=(0, 12), sticky="ew")

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=3, column=0, padx=18, pady=(0, 18), sticky="e")
        ctk.CTkButton(
            button_row,
            text="취소",
            width=86,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.close_password_window,
        ).grid(row=0, column=0, padx=(0, 8))
        ctk.CTkButton(
            button_row,
            text="끄기",
            width=96,
            fg_color=UI_DANGER,
            hover_color=UI_DANGER_HOVER,
            command=lambda: self.confirm_disable_password_lock(password_var, status_var),
        ).grid(row=0, column=1)
        password_entry.focus_set()

    def confirm_disable_password_lock(
        self,
        password_var: StringVar,
        status_var: StringVar,
    ) -> None:
        if not self.verify_password(password_var.get(), self.security_password_hash):
            status_var.set("현재 비밀번호가 맞지 않습니다.")
            password_var.set("")
            return

        self.db.delete_app_setting(PASSWORD_HASH_SETTING_KEY)
        self.db.set_app_setting(PASSWORD_LOCK_ENABLED_SETTING_KEY, "0")
        self.security_password_hash = ""
        self.security_lock_enabled = False
        self.cancel_auto_lock_timer()
        self.close_password_window()
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.close_settings_window()
            self.open_settings_window()
        messagebox.showinfo("비밀번호 잠금", "비밀번호 잠금을 껐습니다.")

    def close_password_window(self) -> None:
        if self.password_window is not None and self.password_window.winfo_exists():
            self.password_window.destroy()
        self.password_window = None

    def style_popup_window(self, window: ctk.CTkToplevel) -> None:
        self.apply_app_icon(window)
        try:
            parent = self.get_dialog_parent()
            if parent == window:
                parent = self
            window.transient(parent)
        except Exception:
            pass
        window.configure(fg_color=UI_BG)
        self.schedule_tailwind_style_refresh(window, delay_ms=50)
        self.bring_popup_to_front(window)

    def bring_popup_to_front(self, window) -> None:
        def _raise_window() -> None:
            try:
                if hasattr(window, "winfo_exists") and not window.winfo_exists():
                    return
                if hasattr(window, "deiconify"):
                    window.deiconify()
                try:
                    window.lift(self)
                except Exception:
                    window.lift()
                window.attributes("-topmost", True)
                window.focus_force()
            except Exception:
                pass

        def _release_topmost() -> None:
            try:
                if hasattr(window, "winfo_exists") and not window.winfo_exists():
                    return
                window.attributes("-topmost", False)
            except Exception:
                pass

        try:
            for delay_ms in (20, 160, 420, 900):
                window.after(delay_ms, _raise_window)
            window.after(1400, _release_topmost)
        except Exception:
            _raise_window()

    def get_dialog_parent(self):
        try:
            focused = self.focus_get()
            if focused is not None:
                parent = focused.winfo_toplevel()
                if parent is not None and parent.winfo_exists():
                    return parent
        except Exception:
            pass
        return self

    def install_dialog_parenting(self) -> None:
        if not getattr(messagebox, "_dental_archive_parented", False):
            for function_name in (
                "showinfo",
                "showwarning",
                "showerror",
                "askyesno",
                "askyesnocancel",
                "askokcancel",
                "askretrycancel",
                "askquestion",
            ):
                original_function = getattr(messagebox, function_name, None)
                if original_function is None:
                    continue

                def make_messagebox_wrapper(func):
                    def wrapped(*args, **kwargs):
                        parent = kwargs.setdefault("parent", self.get_dialog_parent())
                        self.bring_popup_to_front(parent)
                        try:
                            parent.attributes("-topmost", True)
                        except Exception:
                            pass
                        try:
                            return func(*args, **kwargs)
                        finally:
                            try:
                                parent.after(120, lambda: parent.attributes("-topmost", False))
                            except Exception:
                                pass

                    return wrapped

                setattr(messagebox, function_name, make_messagebox_wrapper(original_function))
            messagebox._dental_archive_parented = True

        if not getattr(filedialog, "_dental_archive_parented", False):
            for function_name in (
                "askopenfilename",
                "askopenfilenames",
                "asksaveasfilename",
                "askdirectory",
            ):
                original_function = getattr(filedialog, function_name, None)
                if original_function is None:
                    continue

                def make_filedialog_wrapper(func):
                    def wrapped(*args, **kwargs):
                        parent = kwargs.setdefault("parent", self.get_dialog_parent())
                        self.bring_popup_to_front(parent)
                        try:
                            parent.attributes("-topmost", True)
                        except Exception:
                            pass
                        try:
                            return func(*args, **kwargs)
                        finally:
                            try:
                                parent.after(120, lambda: parent.attributes("-topmost", False))
                            except Exception:
                                pass

                    return wrapped

                setattr(filedialog, function_name, make_filedialog_wrapper(original_function))
            filedialog._dental_archive_parented = True

        if not getattr(ctk, "_dental_archive_input_dialog_parented", False):
            original_input_dialog = ctk.CTkInputDialog
            app = self

            class ParentedInputDialog(original_input_dialog):
                def __init__(dialog_self, *args, **kwargs):
                    super().__init__(*args, **kwargs)
                    try:
                        dialog_self.transient(app.get_dialog_parent())
                    except Exception:
                        pass
                    app.apply_app_icon(dialog_self)
                    app.bring_popup_to_front(dialog_self)

            ctk.CTkInputDialog = ParentedInputDialog
            ctk._dental_archive_input_dialog_parented = True

    def open_about_window(self) -> None:
        if self.about_window is not None and self.about_window.winfo_exists():
            self.bring_popup_to_front(self.about_window)
            return

        self.about_window = ctk.CTkToplevel(self)
        self.about_window.title(f"{APP_NAME} 정보")
        self.about_window.geometry("560x520")
        self.about_window.minsize(500, 460)
        self.style_popup_window(self.about_window)
        self.about_window.transient(self)
        self.about_window.protocol("WM_DELETE_WINDOW", self.close_about_window)

        container = ctk.CTkFrame(
            self.about_window,
            fg_color=UI_SURFACE,
            corner_radius=16,
            border_width=1,
            border_color=UI_BORDER,
        )
        container.pack(fill="both", expand=True, padx=24, pady=24)
        container.grid_columnconfigure(1, weight=1)

        icon_label = self.build_about_icon(container)
        icon_label.grid(row=0, column=0, rowspan=3, padx=(18, 16), pady=(22, 12), sticky="n")

        ctk.CTkLabel(
            container,
            text=APP_NAME,
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=1, padx=(0, 18), pady=(22, 2), sticky="ew")
        ctk.CTkLabel(
            container,
            text=APP_TAGLINE,
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
            wraplength=390,
        ).grid(row=1, column=1, padx=(0, 18), pady=(0, 6), sticky="ew")
        ctk.CTkLabel(
            container,
            text=f"버전 {APP_VERSION} · {APP_RELEASE_DATE}",
            text_color=UI_LINK,
            anchor="w",
        ).grid(row=2, column=1, padx=(0, 18), pady=(0, 14), sticky="ew")

        summary = (
            "인터넷 연결 없이 Windows PC 안에서만 기록, 첨부, 검색, 백업, "
            "내보내기를 처리하는 개인용 치과 지식 저장소입니다."
        )
        ctk.CTkLabel(
            container,
            text=summary,
            text_color=UI_TEXT,
            anchor="w",
            justify="left",
            wraplength=500,
        ).grid(row=3, column=0, columnspan=2, padx=18, pady=(4, 16), sticky="ew")

        info_frame = ctk.CTkFrame(container, fg_color=UI_PANEL, corner_radius=12)
        info_frame.grid(row=4, column=0, columnspan=2, padx=18, pady=(0, 16), sticky="ew")
        info_frame.grid_columnconfigure(1, weight=1)

        info_rows = [
            ("앱 이름", APP_NAME),
            ("버전", APP_VERSION),
            ("릴리즈", APP_RELEASE_DATE),
            ("DB", str(DB_PATH)),
            ("첨부 폴더", str(ATTACHMENTS_DIR)),
            ("내보내기", str(EXPORTS_DIR)),
        ]
        for index, (label, value) in enumerate(info_rows):
            ctk.CTkLabel(
                info_frame,
                text=label,
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
                width=72,
            ).grid(row=index, column=0, padx=(14, 12), pady=(10 if index == 0 else 4, 10 if index == len(info_rows) - 1 else 4), sticky="w")
            ctk.CTkLabel(
                info_frame,
                text=value,
                text_color=UI_TEXT,
                anchor="w",
                wraplength=380,
            ).grid(row=index, column=1, padx=(0, 14), pady=(10 if index == 0 else 4, 10 if index == len(info_rows) - 1 else 4), sticky="ew")

        button_row = ctk.CTkFrame(container, fg_color="transparent")
        button_row.grid(row=5, column=0, columnspan=2, padx=18, pady=(0, 18), sticky="e")
        ctk.CTkButton(
            button_row,
            text="업데이트 기록",
            width=118,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_update_history_window,
        ).grid(row=0, column=0, padx=(0, 8))
        ctk.CTkButton(
            button_row,
            text="닫기",
            width=86,
            command=self.close_about_window,
        ).grid(row=0, column=1)

    def build_about_icon(self, parent: ctk.CTkFrame):
        if APP_ICON_PNG_PATH.exists():
            try:
                icon_image = Image.open(APP_ICON_PNG_PATH)
                self.about_icon_image = ctk.CTkImage(
                    light_image=icon_image,
                    dark_image=icon_image,
                    size=(72, 72),
                )
                return ctk.CTkLabel(parent, text="", image=self.about_icon_image)
            except Exception:
                pass

        return ctk.CTkLabel(
            parent,
            text="DA",
            width=72,
            height=72,
            corner_radius=18,
            fg_color=UI_PRIMARY,
            text_color="#ffffff",
            font=ctk.CTkFont(size=24, weight="bold"),
        )

    def close_about_window(self) -> None:
        if self.about_window is not None and self.about_window.winfo_exists():
            self.about_window.destroy()
        self.about_window = None

    def open_update_history_window(self) -> None:
        if self.update_history_window is not None and self.update_history_window.winfo_exists():
            self.bring_popup_to_front(self.update_history_window)
            return

        self.update_history_window = ctk.CTkToplevel(self)
        self.update_history_window.title("업데이트 기록")
        self.update_history_window.geometry("660x560")
        self.update_history_window.minsize(560, 460)
        self.style_popup_window(self.update_history_window)
        self.update_history_window.transient(self)
        self.update_history_window.protocol(
            "WM_DELETE_WINDOW",
            self.close_update_history_window,
        )

        container = ctk.CTkFrame(
            self.update_history_window,
            fg_color=UI_SURFACE,
            corner_radius=16,
            border_width=1,
            border_color=UI_BORDER,
        )
        container.pack(fill="both", expand=True, padx=24, pady=24)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            container,
            text="업데이트 기록",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, padx=18, pady=(18, 12), sticky="ew")

        history_frame = ctk.CTkScrollableFrame(
            container,
            fg_color="transparent",
            corner_radius=0,
        )
        history_frame.grid(row=1, column=0, padx=18, pady=(0, 12), sticky="nsew")
        history_frame.grid_columnconfigure(0, weight=1)

        for index, entry in enumerate(APP_CHANGELOG):
            card = ctk.CTkFrame(
                history_frame,
                fg_color=UI_PANEL,
                corner_radius=12,
                border_width=1,
                border_color=UI_BORDER,
            )
            card.grid(row=index, column=0, pady=(0, 12), sticky="ew")
            card.grid_columnconfigure(0, weight=1)

            title_text = f"v{entry['version']} · {entry['date']}  {entry['title']}"
            ctk.CTkLabel(
                card,
                text=title_text,
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=UI_TEXT,
                anchor="w",
            ).grid(row=0, column=0, padx=14, pady=(12, 6), sticky="ew")
            for item_index, item_text in enumerate(entry["items"], start=1):
                ctk.CTkLabel(
                    card,
                    text=f"• {item_text}",
                    text_color=UI_SUBTLE_TEXT,
                    anchor="w",
                    justify="left",
                    wraplength=560,
                ).grid(row=item_index, column=0, padx=14, pady=(0, 6), sticky="ew")

        ctk.CTkButton(
            container,
            text="닫기",
            width=86,
            command=self.close_update_history_window,
        ).grid(row=2, column=0, padx=18, pady=(0, 18), sticky="e")

    def close_update_history_window(self) -> None:
        if self.update_history_window is not None and self.update_history_window.winfo_exists():
            self.update_history_window.destroy()
        self.update_history_window = None

    def schedule_tailwind_style_refresh(self, root, delay_ms: int = 1) -> None:
        try:
            root.after(delay_ms, lambda target=root: self.apply_tailwind_widget_styles(target))
        except Exception:
            self.apply_tailwind_widget_styles(root)

    def apply_tailwind_widget_styles(self, root) -> None:
        try:
            children = root.winfo_children()
        except Exception:
            return

        for widget in children:
            self.style_tailwind_widget(widget)
            self.apply_tailwind_widget_styles(widget)

    def style_tailwind_widget(self, widget) -> None:
        try:
            if isinstance(widget, ctk.CTkEntry):
                widget.configure(
                    fg_color=UI_INPUT,
                    border_color=UI_BORDER,
                    border_width=1,
                    corner_radius=8,
                    text_color=UI_TEXT,
                    placeholder_text_color=UI_SUBTLE_TEXT,
                )
            elif isinstance(widget, ctk.CTkTextbox):
                widget.configure(
                    fg_color=UI_INPUT,
                    border_color=UI_BORDER,
                    border_width=1,
                    corner_radius=10,
                    text_color=UI_TEXT,
                )
            elif isinstance(widget, ctk.CTkOptionMenu):
                widget.configure(
                    fg_color=UI_INPUT,
                    button_color=UI_PANEL,
                    button_hover_color=UI_NAV_HOVER,
                    dropdown_fg_color=UI_SURFACE,
                    dropdown_hover_color=UI_NAV_HOVER,
                    dropdown_text_color=UI_TEXT,
                    text_color=UI_TEXT,
                    corner_radius=8,
                )
            elif isinstance(widget, ctk.CTkSegmentedButton):
                widget.configure(
                    selected_color=UI_PRIMARY,
                    selected_hover_color=UI_PRIMARY_HOVER,
                    unselected_color=UI_PANEL,
                    unselected_hover_color=UI_NAV_HOVER,
                    text_color=UI_TEXT,
                )
            elif isinstance(widget, ctk.CTkCheckBox):
                widget.configure(
                    fg_color=UI_PRIMARY,
                    hover_color=UI_PRIMARY_HOVER,
                    border_color=UI_BORDER,
                    text_color=UI_TEXT,
                )
            elif isinstance(widget, ctk.CTkProgressBar):
                widget.configure(fg_color=UI_PANEL, progress_color=UI_PRIMARY)
            elif isinstance(widget, ctk.CTkButton):
                widget.configure(corner_radius=8)
        except Exception:
            return

    def make_surface_frame(self, parent, **grid_options) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(
            parent,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        frame.grid(**grid_options)
        return frame

    def show_record_area(self) -> bool:
        if hasattr(self, "input_page"):
            self.input_page.tkraise()
            self.current_workspace_view = "record"
            return True
        return False

    def show_main_area(self) -> bool:
        if not self.confirm_leave_record_area():
            return False
        if hasattr(self, "main_page"):
            self.refresh_main_dashboard()
            self.main_page.tkraise()
            self.current_workspace_view = "main"
            return True
        return False

    def refresh_main_dashboard_if_visible(self) -> None:
        if getattr(self, "current_workspace_view", "") == "main":
            self.refresh_main_dashboard()

    def refresh_main_dashboard(self) -> None:
        if not hasattr(self, "main_root"):
            return

        for child in self.main_root.winfo_children():
            child.destroy()

        main_categories = self.sync_main_categories()
        items = self.db.search("")
        total_count = len(items)
        clinical_count = sum(1 for item in items if item.get("kind") == "clinical")
        favorite_count = sum(1 for item in items if item.get("is_favorite"))
        this_month = datetime.now().strftime("%Y-%m")
        monthly_count = sum(
            1 for item in items if (item.get("created_at") or "").startswith(this_month)
        )
        stage_counts = {
            stage: sum(1 for item in items if item.get("learning_stage") == stage)
            for stage in LEARNING_STAGES
        }
        recent_items = self.db.get_recently_viewed_items(limit=4)
        review_items = self.db.get_review_candidates(days=30, limit=4)

        container = ctk.CTkFrame(self.main_root, fg_color="transparent")
        container.grid(row=0, column=0, padx=36, pady=(34, 34), sticky="ew")
        for column_index in range(4):
            container.grid_columnconfigure(column_index, weight=1, uniform="dashboard")

        hero = ctk.CTkFrame(container, fg_color="transparent")
        hero.grid(row=0, column=0, columnspan=4, pady=(2, 30), sticky="ew")
        hero.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            hero,
            text=APP_NAME,
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, pady=(0, 6), sticky="w")
        ctk.CTkLabel(
            hero,
            text=APP_TAGLINE,
            font=ctk.CTkFont(size=15),
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=1, column=0, pady=(0, 20), sticky="w")

        action_row = ctk.CTkFrame(hero, fg_color="transparent")
        action_row.grid(row=2, column=0, sticky="w")
        ctk.CTkButton(
            action_row,
            text="기록하기",
            width=168,
            height=42,
            corner_radius=10,
            font=ctk.CTkFont(size=17, weight="bold"),
            fg_color=UI_PRIMARY,
            hover_color=UI_PRIMARY_HOVER,
            command=self.show_record_area,
        ).grid(row=0, column=0, padx=(0, 12))
        ctk.CTkButton(
            action_row,
            text="학습 현황",
            width=132,
            height=42,
            corner_radius=10,
            fg_color="transparent",
            hover_color=UI_NAV_HOVER,
            border_width=1,
            border_color=UI_PRIMARY,
            text_color=UI_LINK,
            command=self.open_learning_dashboard,
        ).grid(row=0, column=1)

        stats = [
            ("전체 기록", f"{total_count}", "저장된 모든 항목"),
            ("임상증례", f"{clinical_count}", "증례 기록"),
            ("이번 달 작성", f"{monthly_count}", this_month),
            ("중요 표시", f"{favorite_count}", "즐겨찾기 항목"),
        ]
        for col, (title, value, subtitle) in enumerate(stats):
            self.render_dashboard_stat_card(container, row=1, column=col, title=title, value=value, subtitle=subtitle)

        learning_panel = self.make_dashboard_panel(
            container,
            row=2,
            column=0,
            columnspan=2,
            title="학습현황",
            subtitle="작성중 / 공부중 / 체화 완료",
        )
        for row_index, stage in enumerate(LEARNING_STAGES, start=2):
            count = stage_counts.get(stage, 0)
            ratio = count / total_count if total_count else 0
            ctk.CTkLabel(
                learning_panel,
                text=stage,
                width=92,
                anchor="w",
                text_color=UI_TEXT,
            ).grid(row=row_index, column=0, padx=(18, 8), pady=8, sticky="w")
            progress = ctk.CTkProgressBar(
                learning_panel,
                progress_color=UI_PRIMARY,
            )
            progress.grid(row=row_index, column=1, padx=8, pady=8, sticky="ew")
            progress.set(ratio)
            ctk.CTkLabel(
                learning_panel,
                text=f"{count}개",
                width=54,
                anchor="e",
                text_color=UI_SUBTLE_TEXT,
            ).grid(row=row_index, column=2, padx=(8, 18), pady=8, sticky="e")

        category_panel = self.make_dashboard_panel(
            container,
            row=2,
            column=2,
            columnspan=2,
            title="기록현황",
            subtitle="카테고리별 저장 수",
        )
        category_counts: dict[str, int] = {}
        for item in items:
            category_counts[item.get("category_name") or "기타"] = (
                category_counts.get(item.get("category_name") or "기타", 0) + 1
            )
        for row_index, category in enumerate(main_categories[:5], start=2):
            label = category["name"]
            count = category_counts.get(label, 0)
            ctk.CTkLabel(
                category_panel,
                text=label,
                anchor="w",
                text_color=UI_TEXT,
            ).grid(row=row_index, column=0, padx=(18, 8), pady=8, sticky="ew")
            ctk.CTkLabel(
                category_panel,
                text=f"{count}개",
                anchor="e",
                text_color=UI_SUBTLE_TEXT,
            ).grid(row=row_index, column=1, padx=(8, 18), pady=8, sticky="e")

        recent_panel = self.make_dashboard_panel(
            container,
            row=3,
            column=0,
            columnspan=2,
            title="최근 본 항목",
            subtitle="다시 열어볼 기록",
        )
        self.render_dashboard_item_list(
            recent_panel,
            recent_items,
            empty_text="아직 최근 본 항목이 없습니다.",
            start_row=1,
        )

        review_panel = self.make_dashboard_panel(
            container,
            row=3,
            column=2,
            columnspan=2,
            title="복습 필요",
            subtitle="오래 열어보지 않은 항목",
        )
        self.render_dashboard_item_list(
            review_panel,
            review_items,
            empty_text="복습이 필요한 항목이 없습니다.",
            start_row=1,
        )
        self.apply_tailwind_widget_styles(container)

    def render_dashboard_stat_card(
        self,
        parent: ctk.CTkFrame,
        row: int,
        column: int,
        title: str,
        value: str,
        subtitle: str,
    ) -> None:
        card = ctk.CTkFrame(
            parent,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        card.grid(row=row, column=column, padx=10, pady=(0, 18), sticky="nsew")
        ctk.CTkLabel(
            card,
            text=title,
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=0, column=0, padx=20, pady=(18, 0), sticky="ew")
        ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=1, column=0, padx=20, pady=(4, 0), sticky="ew")
        ctk.CTkLabel(
            card,
            text=subtitle,
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=2, column=0, padx=20, pady=(0, 18), sticky="ew")

    def make_dashboard_panel(
        self,
        parent: ctk.CTkFrame,
        row: int,
        column: int,
        columnspan: int,
        title: str,
        subtitle: str,
    ) -> ctk.CTkFrame:
        panel = ctk.CTkFrame(
            parent,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        panel.grid(row=row, column=column, columnspan=columnspan, padx=10, pady=10, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            panel,
            text=title,
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, columnspan=3, padx=20, pady=(20, 0), sticky="ew")
        ctk.CTkLabel(
            panel,
            text=subtitle,
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=1, column=0, columnspan=3, padx=20, pady=(0, 12), sticky="ew")
        return panel

    def render_dashboard_item_list(
        self,
        parent: ctk.CTkFrame,
        items: list[dict],
        empty_text: str,
        start_row: int,
    ) -> None:
        if not items:
            ctk.CTkLabel(
                parent,
                text=empty_text,
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).grid(row=start_row + 1, column=0, columnspan=3, padx=18, pady=(4, 18), sticky="ew")
            return

        for offset, item in enumerate(items):
            title = item.get("title") or "제목 없음"
            meta = item.get("subcategory") or item.get("category_name") or ""
            button = ctk.CTkButton(
                parent,
                text=f"{ArchiveDatabase.shorten(title, 42)}\n{meta}",
                anchor="w",
                height=56,
                corner_radius=10,
                fg_color="transparent",
                hover_color=UI_NAV_HOVER,
                text_color=UI_TEXT,
                command=lambda selected=item: self.show_item(selected),
            )
            button.grid(
                row=start_row + 1 + offset,
                column=0,
                columnspan=3,
                padx=12,
                pady=(0, 6),
                sticky="ew",
            )

    def build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(
            self,
            width=320,
            corner_radius=0,
            fg_color=UI_SURFACE,
            border_width=1,
            border_color=UI_BORDER,
        )
        sidebar.grid(row=1, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(2, weight=1)

        label = ctk.CTkLabel(
            sidebar,
            text="저장 항목",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=UI_TEXT,
        )
        label.grid(row=0, column=0, padx=18, pady=(18, 10), sticky="w")

        self.search_result_summary_label = ctk.CTkLabel(
            sidebar,
            text="전체 항목",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
            wraplength=250,
            justify="left",
        )
        self.search_result_summary_label.grid(row=1, column=0, padx=18, pady=(0, 8), sticky="ew")

        self.results_frame = ctk.CTkScrollableFrame(
            sidebar,
            corner_radius=0,
            fg_color="transparent",
        )
        self.results_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 12))
        self.results_frame.grid_columnconfigure(0, weight=1)

    def build_detail_area(self) -> None:
        self.workspace_root = ctk.CTkFrame(self, corner_radius=0, fg_color=UI_BG)
        self.workspace_root.grid(row=1, column=1, sticky="nsew")
        self.workspace_root.grid_columnconfigure(0, weight=1)
        self.workspace_root.grid_rowconfigure(0, weight=1)

        self.main_page = ctk.CTkFrame(self.workspace_root, corner_radius=0, fg_color=UI_BG)
        self.main_page.grid(row=0, column=0, sticky="nsew")
        self.main_page.grid_columnconfigure(0, weight=1)
        self.main_page.grid_rowconfigure(0, weight=1)

        self.input_page = ctk.CTkFrame(self.workspace_root, corner_radius=0, fg_color=UI_BG)
        self.input_page.grid(row=0, column=0, sticky="nsew")
        self.input_page.grid_columnconfigure(0, weight=1)
        self.input_page.grid_rowconfigure(0, weight=1)

        self.detail_page = ctk.CTkFrame(self.workspace_root, corner_radius=0, fg_color=UI_BG)
        self.detail_page.grid(row=0, column=0, sticky="nsew")
        self.detail_page.grid_columnconfigure(0, weight=1)
        self.detail_page.grid_rowconfigure(0, weight=1)

        self.input_root = ctk.CTkScrollableFrame(
            self.input_page,
            corner_radius=0,
            fg_color=UI_BG,
        )
        self.input_root.grid(row=0, column=0, sticky="nsew")
        self.input_root.grid_columnconfigure(0, weight=1)

        self.main_root = ctk.CTkScrollableFrame(
            self.main_page,
            corner_radius=0,
            fg_color=UI_BG,
        )
        self.main_root.grid(row=0, column=0, sticky="nsew")
        self.main_root.grid_columnconfigure(0, weight=1)

        self.detail_root = ctk.CTkFrame(
            self.detail_page,
            corner_radius=0,
            fg_color=UI_BG,
        )
        self.detail_root.grid(row=0, column=0, sticky="nsew")
        self.detail_root.grid_columnconfigure(0, weight=1)
        self.detail_root.grid_rowconfigure(0, weight=1)

        self.build_input_tabs(self.input_root)
        self.build_selected_detail(self.detail_root)
        self.show_main_area()

    def show_detail_area(self) -> bool:
        if not self.confirm_leave_record_area():
            return False
        if hasattr(self, "detail_page"):
            self.detail_page.tkraise()
            self.current_workspace_view = "detail"
            return True
        return False

    def rebuild_input_tabs(self) -> None:
        if hasattr(self, "input_tabs") and self.input_tabs.winfo_exists():
            self.input_tabs.destroy()
        self.build_input_tabs(self.input_root)
        self.refresh_draft_status_labels()

    def build_input_tabs(self, parent: ctk.CTkScrollableFrame) -> None:
        self.sync_main_categories()
        self.tab_name_by_kind = {}
        self.knowledge_subcategory_menus.clear()
        self.knowledge_template_menus.clear()
        self.knowledge_phrase_menus.clear()
        self.knowledge_textboxes.clear()
        self.knowledge_save_buttons.clear()
        self.pending_attachment_frames.clear()
        self.input_tabs = ctk.CTkTabview(
            parent,
            height=680,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
            segmented_button_fg_color=UI_BG,
            segmented_button_selected_color=UI_PRIMARY,
            segmented_button_selected_hover_color=UI_PRIMARY_HOVER,
            segmented_button_unselected_color=UI_BG,
            segmented_button_unselected_hover_color=UI_NAV_HOVER,
            text_color=UI_TEXT,
        )
        self.input_tabs.grid(row=0, column=0, padx=28, pady=(26, 20), sticky="ew")

        for category in self.main_categories:
            kind = category["kind"]
            label = category["name"]
            self.input_tabs.add(label)
            self.tab_name_by_kind[kind] = label
            tab = self.input_tabs.tab(label)
            tab.grid_columnconfigure(0, weight=1)

            if kind == "clinical":
                self.build_case_form(tab)
            else:
                self.build_knowledge_form(
                    tab,
                    kind=kind,
                    label=label,
                    title_placeholder=f"예: {label} 관련 메모 제목",
                )

    def build_case_form(self, parent: ctk.CTkScrollableFrame) -> None:
        form = ctk.CTkFrame(
            parent,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        form.grid(row=0, column=0, padx=14, pady=14, sticky="ew")
        form.grid_columnconfigure(1, weight=1)

        heading = ctk.CTkLabel(
            form,
            text=f"{self.get_category_label('clinical')} 입력",
            font=ctk.CTkFont(size=17, weight="bold"),
        )
        heading.grid(row=0, column=0, columnspan=2, padx=16, pady=(16, 10), sticky="w")

        ctk.CTkLabel(form, text="제목").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        self.case_title_entry = ctk.CTkEntry(
            form,
            textvariable=self.case_title_var,
            placeholder_text="예: 36번 근관치료 재평가",
            height=36,
        )
        self.case_title_entry.grid(row=1, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(form, text="분류").grid(row=2, column=0, padx=16, pady=8, sticky="w")
        category_row = ctk.CTkFrame(form, fg_color="transparent")
        category_row.grid(row=2, column=1, padx=16, pady=8, sticky="w")
        self.subcategory_menu = ctk.CTkOptionMenu(
            category_row,
            values=self.clinical_subcategories,
            variable=self.subcategory_var,
            width=180,
        )
        self.subcategory_menu.grid(row=0, column=0, sticky="w")
        ctk.CTkButton(
            category_row,
            text="관리",
            width=68,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_category_manager,
        ).grid(row=0, column=1, padx=(8, 0), sticky="w")

        ctk.CTkLabel(form, text="학습 단계").grid(row=3, column=0, padx=16, pady=8, sticky="w")
        self.case_stage_menu = ctk.CTkOptionMenu(
            form,
            values=LEARNING_STAGES,
            variable=self.case_learning_stage_var,
            width=180,
        )
        self.case_stage_menu.grid(row=3, column=1, padx=16, pady=8, sticky="w")

        ctk.CTkLabel(form, text="템플릿").grid(row=4, column=0, padx=16, pady=8, sticky="w")
        template_row = ctk.CTkFrame(form, fg_color="transparent")
        template_row.grid(row=4, column=1, padx=16, pady=8, sticky="ew")
        template_row.grid_columnconfigure(0, weight=1)
        self.case_template_menu = ctk.CTkOptionMenu(
            template_row,
            values=self.get_template_options("clinical"),
            variable=self.case_template_var,
            width=220,
        )
        self.case_template_menu.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(
            template_row,
            text="적용",
            width=68,
            command=self.apply_clinical_template,
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            template_row,
            text="현재 내용 저장",
            width=112,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.save_clinical_template_from_form,
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            template_row,
            text="관리",
            width=68,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=lambda: self.open_template_manager("clinical"),
        ).grid(row=0, column=3, padx=(8, 0), sticky="e")

        ctk.CTkLabel(form, text="자주 쓰는 문구").grid(row=5, column=0, padx=16, pady=8, sticky="w")
        phrase_row = ctk.CTkFrame(form, fg_color="transparent")
        phrase_row.grid(row=5, column=1, padx=16, pady=8, sticky="ew")
        phrase_row.grid_columnconfigure(0, weight=1)
        self.case_phrase_menu = ctk.CTkOptionMenu(
            phrase_row,
            values=self.get_phrase_options(),
            variable=self.case_phrase_var,
            width=220,
        )
        self.case_phrase_menu.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(
            phrase_row,
            text="삽입",
            width=68,
            command=lambda: self.insert_quick_phrase("clinical"),
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            phrase_row,
            text="문구 추가",
            width=92,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.add_quick_phrase_from_dialog,
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            phrase_row,
            text="관리",
            width=68,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_phrase_manager,
        ).grid(row=0, column=3, padx=(8, 0), sticky="e")

        ctk.CTkLabel(form, text="내용").grid(row=6, column=0, padx=16, pady=8, sticky="nw")
        self.clinical_body_text = ctk.CTkTextbox(form, height=340, wrap="word")
        self.clinical_body_text.grid(row=6, column=1, padx=16, pady=8, sticky="ew")
        self.enable_tab_focus_navigation(self.clinical_body_text)

        self.cc_text = self.clinical_body_text
        self.diagnosis_text = self.clinical_body_text
        self.plan_text = self.clinical_body_text
        self.other_text = self.clinical_body_text
        self.clinical_inline_textboxes = {
            "cc": self.clinical_body_text,
        }

        ctk.CTkLabel(form, text="본문 이미지").grid(row=7, column=0, padx=16, pady=8, sticky="w")
        ctk.CTkButton(
            form,
            text="커서 위치에 이미지 삽입",
            width=170,
            command=self.insert_inline_image_at_cursor,
        ).grid(row=7, column=1, padx=16, pady=8, sticky="w")

        ctk.CTkLabel(form, text="태그").grid(row=8, column=0, padx=16, pady=8, sticky="w")
        self.case_tags_entry = ctk.CTkEntry(
            form,
            textvariable=self.case_tags_var,
            placeholder_text="예: 임플란트, 당뇨, 상악동",
            height=36,
        )
        self.case_tags_entry.grid(row=8, column=1, padx=16, pady=8, sticky="ew")

        self.build_attachment_picker(form, row=9, kind="clinical")

        draft_row = ctk.CTkFrame(form, fg_color="transparent")
        draft_row.grid(row=10, column=1, padx=16, pady=(4, 8), sticky="ew")
        draft_row.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            draft_row,
            textvariable=self.case_draft_status_var,
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(
            draft_row,
            text="임시 저장",
            width=86,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=lambda: self.save_clinical_draft(manual=True),
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            draft_row,
            text="불러오기",
            width=82,
            command=lambda: self.load_form_draft("clinical"),
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            draft_row,
            text="삭제",
            width=64,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=lambda: self.delete_form_draft("clinical", show_message=True),
        ).grid(row=0, column=3, padx=(8, 0), sticky="e")

        button_row = ctk.CTkFrame(form, fg_color="transparent")
        button_row.grid(row=11, column=1, padx=16, pady=(8, 16), sticky="e")

        new_button = ctk.CTkButton(
            button_row,
            text="새 입력",
            width=92,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.clear_form,
        )
        new_button.grid(row=0, column=0, padx=(0, 8))

        self.case_save_button = ctk.CTkButton(
            button_row,
            text="증례 저장",
            width=110,
            command=self.save_case,
        )
        self.case_save_button.grid(row=0, column=1)

    def build_knowledge_form(
        self,
        parent: ctk.CTkFrame,
        kind: str,
        label: str,
        title_placeholder: str,
    ) -> None:
        self.ensure_knowledge_state(kind)
        subcategories = self.sync_knowledge_subcategories(kind)
        form = ctk.CTkFrame(
            parent,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        form.grid(row=0, column=0, padx=14, pady=14, sticky="ew")
        form.grid_columnconfigure(1, weight=1)

        heading = ctk.CTkLabel(
            form,
            text=f"{label} 입력",
            font=ctk.CTkFont(size=17, weight="bold"),
        )
        heading.grid(row=0, column=0, columnspan=2, padx=16, pady=(16, 10), sticky="w")

        ctk.CTkLabel(form, text="분류").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        category_row = ctk.CTkFrame(form, fg_color="transparent")
        category_row.grid(row=1, column=1, padx=16, pady=8, sticky="w")
        subcategory_menu = ctk.CTkOptionMenu(
            category_row,
            values=subcategories,
            variable=self.knowledge_subcategory_vars[kind],
            width=180,
        )
        subcategory_menu.grid(row=0, column=0, sticky="w")
        self.knowledge_subcategory_menus[kind] = subcategory_menu
        ctk.CTkButton(
            category_row,
            text="관리",
            width=68,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_category_manager,
        ).grid(row=0, column=1, padx=(8, 0), sticky="w")

        ctk.CTkLabel(form, text="제목").grid(row=2, column=0, padx=16, pady=8, sticky="w")
        title_row = ctk.CTkFrame(form, fg_color="transparent")
        title_row.grid(row=2, column=1, padx=16, pady=8, sticky="ew")
        title_row.grid_columnconfigure(0, weight=1)
        title_entry = ctk.CTkEntry(
            title_row,
            textvariable=self.knowledge_title_vars[kind],
            placeholder_text=title_placeholder,
            height=36,
        )
        title_entry.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(
            title_row,
            text="제목 자동 생성",
            width=112,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=lambda selected_kind=kind: self.auto_generate_knowledge_title(selected_kind),
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        ctk.CTkLabel(form, text="학습 단계").grid(row=3, column=0, padx=16, pady=8, sticky="w")
        stage_menu = ctk.CTkOptionMenu(
            form,
            values=LEARNING_STAGES,
            variable=self.knowledge_stage_vars[kind],
            width=180,
        )
        stage_menu.grid(row=3, column=1, padx=16, pady=8, sticky="w")

        ctk.CTkLabel(form, text="템플릿").grid(row=4, column=0, padx=16, pady=8, sticky="w")
        template_row = ctk.CTkFrame(form, fg_color="transparent")
        template_row.grid(row=4, column=1, padx=16, pady=8, sticky="ew")
        template_row.grid_columnconfigure(0, weight=1)
        template_menu = ctk.CTkOptionMenu(
            template_row,
            values=self.get_template_options("knowledge"),
            variable=self.knowledge_template_vars[kind],
            width=220,
        )
        template_menu.grid(row=0, column=0, sticky="ew")
        self.knowledge_template_menus[kind] = template_menu
        ctk.CTkButton(
            template_row,
            text="적용",
            width=68,
            command=lambda selected_kind=kind: self.apply_knowledge_template(selected_kind),
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            template_row,
            text="현재 내용 저장",
            width=112,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=lambda selected_kind=kind: self.save_knowledge_template_from_form(selected_kind),
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            template_row,
            text="관리",
            width=68,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=lambda: self.open_template_manager("knowledge"),
        ).grid(row=0, column=3, padx=(8, 0), sticky="e")

        ctk.CTkLabel(form, text="자주 쓰는 문구").grid(row=5, column=0, padx=16, pady=8, sticky="w")
        phrase_row = ctk.CTkFrame(form, fg_color="transparent")
        phrase_row.grid(row=5, column=1, padx=16, pady=8, sticky="ew")
        phrase_row.grid_columnconfigure(0, weight=1)
        phrase_menu = ctk.CTkOptionMenu(
            phrase_row,
            values=self.get_phrase_options(),
            variable=self.knowledge_phrase_vars[kind],
            width=220,
        )
        phrase_menu.grid(row=0, column=0, sticky="ew")
        self.knowledge_phrase_menus[kind] = phrase_menu
        ctk.CTkButton(
            phrase_row,
            text="삽입",
            width=68,
            command=lambda selected_kind=kind: self.insert_quick_phrase(selected_kind),
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            phrase_row,
            text="문구 추가",
            width=92,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.add_quick_phrase_from_dialog,
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            phrase_row,
            text="관리",
            width=68,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_phrase_manager,
        ).grid(row=0, column=3, padx=(8, 0), sticky="e")

        ctk.CTkLabel(form, text="내용").grid(row=6, column=0, padx=16, pady=8, sticky="nw")
        content_text = ctk.CTkTextbox(form, height=220, wrap="word")
        content_text.grid(row=6, column=1, padx=16, pady=8, sticky="ew")
        self.enable_tab_focus_navigation(content_text)
        self.knowledge_textboxes[kind] = content_text

        ctk.CTkLabel(form, text="태그").grid(row=7, column=0, padx=16, pady=8, sticky="w")
        tag_entry = ctk.CTkEntry(
            form,
            textvariable=self.knowledge_tag_vars[kind],
            placeholder_text="예: 보험, 상담, 발치 전 처치",
            height=36,
        )
        tag_entry.grid(row=7, column=1, padx=16, pady=8, sticky="ew")

        self.build_attachment_picker(form, row=8, kind=kind)

        draft_row = ctk.CTkFrame(form, fg_color="transparent")
        draft_row.grid(row=9, column=1, padx=16, pady=(4, 8), sticky="ew")
        draft_row.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            draft_row,
            textvariable=self.knowledge_draft_status_vars[kind],
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(
            draft_row,
            text="임시 저장",
            width=86,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=lambda selected_kind=kind: self.save_knowledge_draft(
                selected_kind,
                manual=True,
            ),
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            draft_row,
            text="불러오기",
            width=82,
            command=lambda selected_kind=kind: self.load_form_draft(selected_kind),
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")
        ctk.CTkButton(
            draft_row,
            text="삭제",
            width=64,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=lambda selected_kind=kind: self.delete_form_draft(
                selected_kind,
                show_message=True,
            ),
        ).grid(row=0, column=3, padx=(8, 0), sticky="e")

        button_row = ctk.CTkFrame(form, fg_color="transparent")
        button_row.grid(row=10, column=1, padx=16, pady=(8, 16), sticky="e")

        new_button = ctk.CTkButton(
            button_row,
            text="새 입력",
            width=92,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=lambda: self.clear_knowledge_form(kind),
        )
        new_button.grid(row=0, column=0, padx=(0, 8))

        save_button = ctk.CTkButton(
            button_row,
            text=f"{label} 저장",
            width=120,
            command=lambda: self.save_knowledge_item(kind, label),
        )
        save_button.grid(row=0, column=1)
        self.knowledge_save_buttons[kind] = save_button

    def build_attachment_picker(self, parent: ctk.CTkFrame, row: int, kind: str) -> None:
        ctk.CTkLabel(parent, text="첨부 파일").grid(
            row=row,
            column=0,
            padx=16,
            pady=8,
            sticky="nw",
        )

        attachment_area = ctk.CTkFrame(parent, fg_color="transparent")
        attachment_area.grid(row=row, column=1, padx=16, pady=8, sticky="ew")
        attachment_area.grid_columnconfigure(0, weight=1)

        button_row = ctk.CTkFrame(attachment_area, fg_color="transparent")
        button_row.grid(row=0, column=0, sticky="ew")
        button_row.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            button_row,
            text="파일 선택",
            width=96,
            command=lambda: self.select_pending_attachments(kind),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            button_row,
            text="사진, PDF, 문서 등",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=0, column=1, padx=(10, 0), sticky="w")

        list_frame = ctk.CTkFrame(
            attachment_area,
            fg_color=UI_PANEL,
            corner_radius=10,
            border_width=1,
            border_color=UI_BORDER,
        )
        list_frame.grid(row=1, column=0, pady=(8, 0), sticky="ew")
        list_frame.grid_columnconfigure(0, weight=1)
        self.pending_attachment_frames[kind] = list_frame
        self.refresh_pending_attachment_list(kind)

    def select_pending_attachments(self, kind: str) -> None:
        self.pending_attachments.setdefault(kind, [])
        selected_files = filedialog.askopenfilenames(
            title="첨부할 사진 또는 파일 선택",
            filetypes=[
                ("Common files", "*.jpg *.jpeg *.png *.gif *.bmp *.webp *.pdf *.doc *.docx *.xls *.xlsx *.ppt *.pptx *.txt"),
                ("Images", "*.jpg *.jpeg *.png *.gif *.bmp *.webp"),
                ("PDF", "*.pdf"),
                ("Office documents", "*.doc *.docx *.xls *.xlsx *.ppt *.pptx"),
                ("All files", "*.*"),
            ],
        )
        if not selected_files:
            return

        existing = {path.resolve() for path in self.pending_attachments[kind] if path.exists()}
        for file_name in selected_files:
            path = Path(file_name)
            if path.exists() and path.resolve() not in existing:
                self.pending_attachments[kind].append(path)
                existing.add(path.resolve())

        self.refresh_pending_attachment_list(kind)

    def refresh_pending_attachment_list(self, kind: str) -> None:
        self.pending_attachments.setdefault(kind, [])
        frame = self.pending_attachment_frames.get(kind)
        if frame is None:
            return

        for child in frame.winfo_children():
            child.destroy()

        pending_files = self.pending_attachments[kind]
        if not pending_files:
            ctk.CTkLabel(
                frame,
                text="선택된 첨부 파일 없음",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).grid(row=0, column=0, padx=10, pady=8, sticky="ew")
            self.apply_tailwind_widget_styles(frame)
            return

        for row_index, path in enumerate(pending_files):
            file_label = ctk.CTkLabel(
                frame,
                text=path.name,
                anchor="w",
            )
            file_label.grid(row=row_index, column=0, padx=10, pady=4, sticky="ew")

            ctk.CTkButton(
                frame,
                text="제거",
                width=58,
                fg_color=UI_MUTED,
                hover_color=UI_MUTED_HOVER,
                command=lambda index=row_index: self.remove_pending_attachment(kind, index),
            ).grid(row=row_index, column=1, padx=(6, 10), pady=4)
        self.apply_tailwind_widget_styles(frame)

    def remove_pending_attachment(self, kind: str, index: int) -> None:
        self.pending_attachments.setdefault(kind, [])
        if 0 <= index < len(self.pending_attachments[kind]):
            self.pending_attachments[kind].pop(index)
            self.refresh_pending_attachment_list(kind)

    def insert_inline_image_at_cursor(self) -> None:
        target = self.get_focused_clinical_textbox()
        if target is None:
            messagebox.showwarning(
                "입력칸 선택",
                "이미지를 넣을 내용 칸을 먼저 클릭해 주세요.",
            )
            return

        field_name, textbox = target
        selected_file = filedialog.askopenfilename(
            title="본문에 넣을 이미지 선택",
            filetypes=[
                ("Images", "*.jpg *.jpeg *.png *.gif *.bmp *.webp"),
                ("All files", "*.*"),
            ],
        )
        if not selected_file:
            return

        source_path = Path(selected_file)
        if not source_path.exists():
            messagebox.showwarning("파일 없음", "선택한 이미지 파일을 찾을 수 없습니다.")
            return
        if not self.is_image_file(source_path):
            messagebox.showwarning("이미지 필요", "본문 중간에는 이미지 파일만 삽입할 수 있습니다.")
            return

        token = uuid.uuid4().hex
        self.pending_inline_images[field_name][token] = source_path
        textbox.insert("insert", f"\n[[image:{token}]]\n")
        textbox.focus_set()

    def get_focused_clinical_textbox(self) -> tuple[str, ctk.CTkTextbox] | None:
        focused_widget = self.focus_get()
        for field_name, textbox in getattr(self, "clinical_inline_textboxes", {}).items():
            inner_textbox = getattr(textbox, "_textbox", None)
            if focused_widget in (textbox, inner_textbox):
                return field_name, textbox
        return None

    def has_clinical_form_content(self) -> bool:
        return any(
            [
                self.case_title_var.get().strip(),
                self.get_clinical_body_text(),
                self.case_tags_var.get().strip(),
                self.pending_attachments.get("clinical"),
                any(token_map for token_map in self.pending_inline_images.values()),
            ]
        )

    def has_knowledge_form_content(self, kind: str) -> bool:
        self.ensure_knowledge_state(kind)
        textbox = self.knowledge_textboxes.get(kind)
        return any(
            [
                self.knowledge_title_vars[kind].get().strip(),
                self.get_textbox_value(textbox) if textbox else "",
                self.knowledge_tag_vars[kind].get().strip(),
                self.pending_attachments.get(kind),
            ]
        )

    def apply_clinical_template(self) -> None:
        template_name = self.case_template_var.get()
        if not template_name or template_name == TEMPLATE_PLACEHOLDER:
            messagebox.showwarning("템플릿 선택", "적용할 템플릿을 선택해 주세요.")
            return

        template = self.db.get_input_template_by_name("clinical", template_name)
        if template is None:
            messagebox.showwarning("템플릿 없음", "선택한 템플릿을 찾을 수 없습니다.")
            return

        if self.has_clinical_form_content() and not messagebox.askyesno(
            "템플릿 적용",
            "현재 입력한 내용을 템플릿 내용으로 덮어쓸까요?",
        ):
            return

        subcategory = template.get("subcategory_name") or self.get_default_subcategory()
        if subcategory in self.clinical_subcategories:
            self.subcategory_var.set(subcategory)
        self.case_title_var.set(template.get("title") or "")
        self.set_textbox_value(
            self.clinical_body_text,
            self.make_clinical_body_from_sections(
                template.get("cc") or "",
                template.get("diagnosis") or "",
                template.get("treatment_plan") or "",
                template.get("other_notes") or "",
                include_empty_sections=True,
            ),
        )
        self.case_tags_var.set(template.get("tags") or "")

    def apply_knowledge_template(self, kind: str) -> None:
        self.ensure_knowledge_state(kind)
        template_name = self.knowledge_template_vars[kind].get()
        if not template_name or template_name == TEMPLATE_PLACEHOLDER:
            messagebox.showwarning("템플릿 선택", "적용할 템플릿을 선택해 주세요.")
            return

        template = self.db.get_input_template_by_name("knowledge", template_name)
        if template is None:
            messagebox.showwarning("템플릿 없음", "선택한 템플릿을 찾을 수 없습니다.")
            return

        if self.has_knowledge_form_content(kind) and not messagebox.askyesno(
            "템플릿 적용",
            "현재 입력한 내용을 템플릿 내용으로 덮어쓸까요?",
        ):
            return

        subcategory = template.get("subcategory_name") or self.get_default_knowledge_subcategory(kind)
        subcategories = self.sync_knowledge_subcategories(kind)
        if subcategory in subcategories:
            self.knowledge_subcategory_vars[kind].set(subcategory)
        self.knowledge_title_vars[kind].set(template.get("title") or "")
        self.set_textbox_value(
            self.knowledge_textboxes[kind],
            template.get("content") or "",
        )
        self.knowledge_tag_vars[kind].set(template.get("tags") or "")

    def save_clinical_template_from_form(self) -> None:
        if not self.has_clinical_form_content():
            messagebox.showwarning("템플릿 저장", "템플릿으로 저장할 내용을 먼저 입력해 주세요.")
            return

        dialog = ctk.CTkInputDialog(
            text="새 템플릿 이름을 입력하세요.",
            title="임상증례 템플릿 저장",
        )
        name = dialog.get_input()
        if name is None:
            return

        try:
            sections = self.get_clinical_body_sections_from_form()
            saved_name = self.db.upsert_input_template(
                "clinical",
                name,
                subcategory_name=self.subcategory_var.get(),
                title=self.case_title_var.get().strip(),
                cc=sections["cc"],
                diagnosis=sections["diagnosis"],
                treatment_plan=sections["treatment_plan"],
                other_notes=sections["other_notes"],
                tags=self.case_tags_var.get(),
            )
            self.case_template_var.set(saved_name)
            self.refresh_template_menus("clinical")
            messagebox.showinfo("템플릿 저장", f"{saved_name} 템플릿을 저장했습니다.")
        except Exception as exc:
            messagebox.showerror("템플릿 저장 실패", str(exc))

    def save_knowledge_template_from_form(self, kind: str) -> None:
        self.ensure_knowledge_state(kind)
        if not self.has_knowledge_form_content(kind):
            messagebox.showwarning("템플릿 저장", "템플릿으로 저장할 내용을 먼저 입력해 주세요.")
            return

        dialog = ctk.CTkInputDialog(
            text="새 템플릿 이름을 입력하세요.",
            title="지식 기록 템플릿 저장",
        )
        name = dialog.get_input()
        if name is None:
            return

        try:
            saved_name = self.db.upsert_input_template(
                "knowledge",
                name,
                subcategory_name=self.knowledge_subcategory_vars[kind].get(),
                title=self.knowledge_title_vars[kind].get().strip(),
                content=self.get_textbox_value(self.knowledge_textboxes[kind]),
                tags=self.knowledge_tag_vars[kind].get(),
            )
            self.knowledge_template_vars[kind].set(saved_name)
            self.refresh_template_menus("knowledge")
            messagebox.showinfo("템플릿 저장", f"{saved_name} 템플릿을 저장했습니다.")
        except Exception as exc:
            messagebox.showerror("템플릿 저장 실패", str(exc))

    def open_template_manager(self, target_kind: str = "clinical") -> None:
        manager_window = getattr(self, "template_manager_window", None)
        if manager_window is not None and manager_window.winfo_exists():
            self.template_manager_target_var.set(
                self.get_template_manager_target_value(target_kind)
            )
            self.start_new_template()
            self.populate_template_manager()
            self.bring_popup_to_front(manager_window)
            return

        self.template_manager_window = ctk.CTkToplevel(self)
        self.template_manager_window.title("템플릿 관리")
        self.template_manager_window.geometry("980x720")
        self.template_manager_window.minsize(820, 560)
        self.style_popup_window(self.template_manager_window)
        self.template_manager_window.grid_columnconfigure(0, weight=1)
        self.template_manager_window.grid_rowconfigure(1, weight=1)

        self.template_manager_target_var = StringVar(
            value=self.get_template_manager_target_value(target_kind)
        )
        self.selected_template_id: int | None = None
        self.template_name_var = StringVar()
        self.template_subcategory_var = StringVar()
        self.template_title_var = StringVar()
        self.template_tags_var = StringVar()
        self.template_manager_status_var = StringVar(value="새 템플릿 작성 중")

        top_row = ctk.CTkFrame(self.template_manager_window, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=24, pady=(22, 12), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row,
            text="템플릿 관리",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=UI_TEXT,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkSegmentedButton(
            top_row,
            values=["임상증례", "지식 기록"],
            variable=self.template_manager_target_var,
            selected_color=UI_PRIMARY,
            selected_hover_color=UI_PRIMARY_HOVER,
            unselected_color=UI_SURFACE,
            unselected_hover_color=UI_NAV_HOVER,
            command=lambda _value: self.on_template_manager_target_changed(),
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        content = ctk.CTkFrame(self.template_manager_window, fg_color="transparent")
        content.grid(row=1, column=0, padx=24, pady=(0, 24), sticky="nsew")
        content.grid_columnconfigure(0, weight=0)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        list_panel = ctk.CTkFrame(
            content,
            width=270,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        list_panel.grid(row=0, column=0, padx=(0, 12), sticky="ns")
        list_panel.grid_propagate(False)
        list_panel.grid_rowconfigure(1, weight=1)
        list_panel.grid_columnconfigure(0, weight=1)

        list_top = ctk.CTkFrame(list_panel, fg_color="transparent")
        list_top.grid(row=0, column=0, padx=12, pady=12, sticky="ew")
        list_top.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            list_top,
            text="템플릿 목록",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkButton(
            list_top,
            text="새 템플릿",
            width=90,
            command=self.start_new_template,
        ).grid(row=0, column=1, sticky="e")

        self.template_manager_list_frame = ctk.CTkScrollableFrame(
            list_panel,
            fg_color=UI_PANEL,
            corner_radius=14,
        )
        self.template_manager_list_frame.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")
        self.template_manager_list_frame.grid_columnconfigure(0, weight=1)

        editor = ctk.CTkScrollableFrame(
            content,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        editor.grid(row=0, column=1, sticky="nsew")
        editor.grid_columnconfigure(1, weight=1)
        self.template_manager_editor = editor

        ctk.CTkLabel(
            editor,
            textvariable=self.template_manager_status_var,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, columnspan=2, padx=14, pady=(14, 10), sticky="ew")

        ctk.CTkLabel(editor, text="이름").grid(row=1, column=0, padx=14, pady=8, sticky="w")
        ctk.CTkEntry(
            editor,
            textvariable=self.template_name_var,
            height=34,
        ).grid(row=1, column=1, padx=14, pady=8, sticky="ew")

        ctk.CTkLabel(editor, text="분류").grid(row=2, column=0, padx=14, pady=8, sticky="w")
        ctk.CTkEntry(
            editor,
            textvariable=self.template_subcategory_var,
            height=34,
        ).grid(row=2, column=1, padx=14, pady=8, sticky="ew")

        self.template_title_label = ctk.CTkLabel(editor, text="제목")
        self.template_title_label.grid(row=3, column=0, padx=14, pady=8, sticky="w")
        self.template_title_entry = ctk.CTkEntry(
            editor,
            textvariable=self.template_title_var,
            height=34,
        )
        self.template_title_entry.grid(row=3, column=1, padx=14, pady=8, sticky="ew")

        self.template_cc_label = ctk.CTkLabel(editor, text="환자 CC")
        self.template_cc_label.grid(row=4, column=0, padx=14, pady=8, sticky="nw")
        self.template_cc_text = ctk.CTkTextbox(editor, height=86, wrap="word")
        self.template_cc_text.grid(row=4, column=1, padx=14, pady=8, sticky="ew")
        self.enable_tab_focus_navigation(self.template_cc_text)

        self.template_diagnosis_label = ctk.CTkLabel(editor, text="진단명")
        self.template_diagnosis_label.grid(row=5, column=0, padx=14, pady=8, sticky="nw")
        self.template_diagnosis_text = ctk.CTkTextbox(editor, height=86, wrap="word")
        self.template_diagnosis_text.grid(row=5, column=1, padx=14, pady=8, sticky="ew")
        self.enable_tab_focus_navigation(self.template_diagnosis_text)

        self.template_plan_label = ctk.CTkLabel(editor, text="치료 계획")
        self.template_plan_label.grid(row=6, column=0, padx=14, pady=8, sticky="nw")
        self.template_plan_text = ctk.CTkTextbox(editor, height=110, wrap="word")
        self.template_plan_text.grid(row=6, column=1, padx=14, pady=8, sticky="ew")
        self.enable_tab_focus_navigation(self.template_plan_text)

        self.template_other_label = ctk.CTkLabel(editor, text="기타")
        self.template_other_label.grid(row=7, column=0, padx=14, pady=8, sticky="nw")
        self.template_other_text = ctk.CTkTextbox(editor, height=110, wrap="word")
        self.template_other_text.grid(row=7, column=1, padx=14, pady=8, sticky="ew")
        self.enable_tab_focus_navigation(self.template_other_text)

        self.template_content_label = ctk.CTkLabel(editor, text="내용")
        self.template_content_label.grid(row=8, column=0, padx=14, pady=8, sticky="nw")
        self.template_content_text = ctk.CTkTextbox(editor, height=260, wrap="word")
        self.template_content_text.grid(row=8, column=1, padx=14, pady=8, sticky="ew")
        self.enable_tab_focus_navigation(self.template_content_text)

        ctk.CTkLabel(editor, text="태그").grid(row=9, column=0, padx=14, pady=8, sticky="w")
        ctk.CTkEntry(
            editor,
            textvariable=self.template_tags_var,
            height=34,
        ).grid(row=9, column=1, padx=14, pady=8, sticky="ew")

        button_row = ctk.CTkFrame(editor, fg_color="transparent")
        button_row.grid(row=10, column=1, padx=14, pady=(8, 16), sticky="e")
        ctk.CTkButton(
            button_row,
            text="현재 입력폼 가져오기",
            width=138,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.fill_template_manager_from_current_form,
        ).grid(row=0, column=0, padx=(0, 8), sticky="e")
        ctk.CTkButton(
            button_row,
            text="복제",
            width=72,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.clone_selected_template_from_manager,
        ).grid(row=0, column=1, padx=(0, 8), sticky="e")
        ctk.CTkButton(
            button_row,
            text="삭제",
            width=72,
            fg_color=UI_DANGER,
            hover_color=UI_DANGER_HOVER,
            command=self.delete_selected_template_from_manager,
        ).grid(row=0, column=2, padx=(0, 8), sticky="e")
        ctk.CTkButton(
            button_row,
            text="저장",
            width=90,
            command=self.save_template_from_manager,
        ).grid(row=0, column=3, sticky="e")

        self.start_new_template()
        self.populate_template_manager()
        self.bring_popup_to_front(self.template_manager_window)

    @staticmethod
    def get_template_manager_target_value(target_kind: str) -> str:
        return "임상증례" if target_kind == "clinical" else "지식 기록"

    def get_template_manager_target_kind(self) -> str:
        if not hasattr(self, "template_manager_target_var"):
            return "clinical"
        value = self.template_manager_target_var.get()
        if value in {"clinical", "knowledge"}:
            return value
        return "clinical" if value == "임상증례" else "knowledge"

    def get_template_manager_target_label(self) -> str:
        return "임상증례" if self.get_template_manager_target_kind() == "clinical" else "지식 기록"

    def on_template_manager_target_changed(self) -> None:
        self.start_new_template()
        self.populate_template_manager()

    def populate_template_manager(self) -> None:
        if not hasattr(self, "template_manager_list_frame"):
            return

        target_kind = self.get_template_manager_target_kind()
        for child in self.template_manager_list_frame.winfo_children():
            child.destroy()

        templates = self.db.get_input_templates(target_kind)
        if not templates:
            ctk.CTkLabel(
                self.template_manager_list_frame,
                text="등록된 템플릿 없음",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        else:
            for row_index, template in enumerate(templates):
                selected = self.selected_template_id == int(template["id"])
                button_options = {
                    "text": template["name"],
                    "anchor": "w",
                    "height": 42,
                    "command": lambda template_id=int(template["id"]): (
                        self.load_template_into_manager(template_id)
                    ),
                }
                if selected:
                    button_options["fg_color"] = UI_PRIMARY
                    button_options["hover_color"] = UI_PRIMARY_HOVER
                button = ctk.CTkButton(
                    self.template_manager_list_frame,
                    **button_options,
                )
                button.grid(row=row_index, column=0, padx=8, pady=4, sticky="ew")

        self.sync_template_manager_field_visibility()
        self.apply_tailwind_widget_styles(self.template_manager_window)

    def sync_template_manager_field_visibility(self) -> None:
        target_kind = self.get_template_manager_target_kind()
        clinical_widgets = [
            self.template_title_label,
            self.template_title_entry,
            self.template_cc_label,
            self.template_cc_text,
            self.template_diagnosis_label,
            self.template_diagnosis_text,
            self.template_plan_label,
            self.template_plan_text,
            self.template_other_label,
            self.template_other_text,
        ]
        knowledge_widgets = [
            self.template_title_label,
            self.template_title_entry,
            self.template_content_label,
            self.template_content_text,
        ]

        if target_kind == "clinical":
            self.template_content_label.grid_remove()
            self.template_content_text.grid_remove()
            for widget in clinical_widgets:
                widget.grid()
            return

        for widget in clinical_widgets:
            widget.grid_remove()
        for widget in knowledge_widgets:
            widget.grid()

    def start_new_template(self) -> None:
        if not hasattr(self, "template_name_var"):
            return

        self.selected_template_id = None
        self.template_name_var.set("")
        self.template_title_var.set("")
        self.template_tags_var.set("")
        if self.get_template_manager_target_kind() == "clinical":
            self.template_subcategory_var.set(self.get_default_subcategory())
        else:
            self.template_subcategory_var.set(DEFAULT_KNOWLEDGE_SUBCATEGORY)
        for textbox in (
            self.template_cc_text,
            self.template_diagnosis_text,
            self.template_plan_text,
            self.template_other_text,
            self.template_content_text,
        ):
            self.set_textbox_value(textbox, "")
        self.template_manager_status_var.set(
            f"새 {self.get_template_manager_target_label()} 템플릿 작성 중"
        )
        self.sync_template_manager_field_visibility()

    def load_template_into_manager(self, template_id: int) -> None:
        template = self.db.get_input_template(template_id)
        if template is None:
            messagebox.showwarning("템플릿 없음", "선택한 템플릿을 찾을 수 없습니다.")
            self.populate_template_manager()
            return

        self.selected_template_id = int(template["id"])
        self.template_manager_target_var.set(
            self.get_template_manager_target_value(template["target_kind"])
        )
        self.template_name_var.set(template["name"])
        self.template_subcategory_var.set(template.get("subcategory_name") or "")
        self.template_title_var.set(template.get("title") or "")
        self.template_tags_var.set(template.get("tags") or "")
        self.set_textbox_value(self.template_cc_text, template.get("cc") or "")
        self.set_textbox_value(self.template_diagnosis_text, template.get("diagnosis") or "")
        self.set_textbox_value(self.template_plan_text, template.get("treatment_plan") or "")
        self.set_textbox_value(self.template_other_text, template.get("other_notes") or "")
        self.set_textbox_value(self.template_content_text, template.get("content") or "")
        self.template_manager_status_var.set(f"수정 중: {template['name']}")
        self.populate_template_manager()

    def fill_template_manager_from_current_form(self) -> None:
        target_kind = self.get_template_manager_target_kind()
        if target_kind == "clinical":
            self.template_subcategory_var.set(self.subcategory_var.get())
            self.template_title_var.set(self.case_title_var.get())
            self.template_tags_var.set(self.case_tags_var.get())
            sections = self.get_clinical_body_sections_from_form()
            self.set_textbox_value(self.template_cc_text, sections["cc"])
            self.set_textbox_value(self.template_diagnosis_text, sections["diagnosis"])
            self.set_textbox_value(self.template_plan_text, sections["treatment_plan"])
            self.set_textbox_value(self.template_other_text, sections["other_notes"])
            return

        current_kind = self.get_current_input_tab_kind()
        if current_kind is None or current_kind == "clinical":
            current_kind = next(
                (
                    category["kind"]
                    for category in self.main_categories
                    if category["kind"] != "clinical"
                    and category["kind"] in self.knowledge_textboxes
                ),
                None,
            )
        if current_kind is None:
            messagebox.showwarning("입력폼 없음", "가져올 지식 기록 입력폼이 없습니다.")
            return

        self.ensure_knowledge_state(current_kind)
        self.template_subcategory_var.set(self.knowledge_subcategory_vars[current_kind].get())
        self.template_title_var.set(self.knowledge_title_vars[current_kind].get())
        self.template_tags_var.set(self.knowledge_tag_vars[current_kind].get())
        self.set_textbox_value(
            self.template_content_text,
            self.get_textbox_value(self.knowledge_textboxes[current_kind]),
        )

    def get_current_input_tab_kind(self) -> str | None:
        if not hasattr(self, "input_tabs"):
            return None
        try:
            current_tab = self.input_tabs.get()
        except Exception:
            return None
        for kind, tab_name in self.tab_name_by_kind.items():
            if tab_name == current_tab:
                return kind
        return None

    def save_template_from_manager(self) -> None:
        target_kind = self.get_template_manager_target_kind()
        name = self.template_name_var.get()
        subcategory_name = self.template_subcategory_var.get()
        title = self.template_title_var.get().strip()
        cc = self.get_textbox_value(self.template_cc_text) if target_kind == "clinical" else ""
        diagnosis = (
            self.get_textbox_value(self.template_diagnosis_text)
            if target_kind == "clinical"
            else ""
        )
        treatment_plan = (
            self.get_textbox_value(self.template_plan_text)
            if target_kind == "clinical"
            else ""
        )
        other_notes = (
            self.get_textbox_value(self.template_other_text)
            if target_kind == "clinical"
            else ""
        )
        content = (
            self.get_textbox_value(self.template_content_text)
            if target_kind == "knowledge"
            else ""
        )
        tags = self.template_tags_var.get()

        if target_kind == "clinical" and not any([title, cc, diagnosis, treatment_plan, other_notes, tags]):
            messagebox.showwarning("템플릿 저장", "저장할 임상증례 템플릿 내용을 입력해 주세요.")
            return
        if target_kind == "knowledge" and not any([title, content, tags]):
            messagebox.showwarning("템플릿 저장", "저장할 지식 기록 템플릿 내용을 입력해 주세요.")
            return

        try:
            if self.selected_template_id is None:
                saved_name = self.db.upsert_input_template(
                    target_kind,
                    name,
                    subcategory_name=subcategory_name,
                    title=title,
                    cc=cc,
                    diagnosis=diagnosis,
                    treatment_plan=treatment_plan,
                    other_notes=other_notes,
                    content=content,
                    tags=tags,
                )
                saved_template = self.db.get_input_template_by_name(target_kind, saved_name)
                if saved_template:
                    self.selected_template_id = int(saved_template["id"])
            else:
                saved_name = self.db.update_input_template(
                    self.selected_template_id,
                    target_kind,
                    name,
                    subcategory_name=subcategory_name,
                    title=title,
                    cc=cc,
                    diagnosis=diagnosis,
                    treatment_plan=treatment_plan,
                    other_notes=other_notes,
                    content=content,
                    tags=tags,
                )

            self.template_name_var.set(saved_name)
            self.template_manager_status_var.set(f"수정 중: {saved_name}")
            if target_kind == "clinical":
                self.case_template_var.set(saved_name)
            else:
                for template_var in self.knowledge_template_vars.values():
                    template_var.set(saved_name)
            self.refresh_template_menus(target_kind)
            self.populate_template_manager()
            messagebox.showinfo("템플릿 저장", f"{saved_name} 템플릿을 저장했습니다.")
        except Exception as exc:
            messagebox.showerror("템플릿 저장 실패", str(exc))

    def clone_selected_template_from_manager(self) -> None:
        if self.selected_template_id is None:
            messagebox.showwarning("템플릿 선택", "복제할 템플릿을 먼저 선택해 주세요.")
            return

        try:
            cloned = self.db.clone_input_template(self.selected_template_id)
            self.refresh_template_menus(cloned["target_kind"])
            self.load_template_into_manager(int(cloned["id"]))
            messagebox.showinfo("템플릿 복제", f"{cloned['name']} 템플릿을 만들었습니다.")
        except Exception as exc:
            messagebox.showerror("템플릿 복제 실패", str(exc))

    def delete_selected_template_from_manager(self) -> None:
        if self.selected_template_id is None:
            messagebox.showwarning("템플릿 선택", "삭제할 템플릿을 먼저 선택해 주세요.")
            return

        template = self.db.get_input_template(self.selected_template_id)
        if template is None:
            messagebox.showwarning("템플릿 없음", "선택한 템플릿을 찾을 수 없습니다.")
            self.start_new_template()
            self.populate_template_manager()
            return

        confirmed = messagebox.askyesno(
            "템플릿 삭제",
            f"{template['name']} 템플릿을 삭제할까요?",
        )
        if not confirmed:
            return

        try:
            deleted_name = self.db.delete_input_template(self.selected_template_id)
            self.start_new_template()
            self.refresh_template_menus(template["target_kind"])
            if template["target_kind"] == "clinical":
                self.case_template_var.set(TEMPLATE_PLACEHOLDER)
            else:
                for template_var in self.knowledge_template_vars.values():
                    template_var.set(TEMPLATE_PLACEHOLDER)
            self.populate_template_manager()
            messagebox.showinfo("템플릿 삭제", f"{deleted_name} 템플릿을 삭제했습니다.")
        except Exception as exc:
            messagebox.showerror("템플릿 삭제 실패", str(exc))

    def refresh_template_menus(self, target_kind: str | None = None) -> None:
        if target_kind in (None, "clinical") and hasattr(self, "case_template_menu"):
            self.case_template_menu.configure(values=self.get_template_options("clinical"))

        if target_kind in (None, "knowledge"):
            options = self.get_template_options("knowledge")
            for menu in self.knowledge_template_menus.values():
                menu.configure(values=options)

    def insert_quick_phrase(self, kind: str) -> None:
        phrase_name = (
            self.case_phrase_var.get()
            if kind == "clinical"
            else self.knowledge_phrase_vars[kind].get()
        )
        if not phrase_name or phrase_name == PHRASE_PLACEHOLDER:
            messagebox.showwarning("문구 선택", "삽입할 문구를 선택해 주세요.")
            return

        phrase_row = self.db.get_quick_phrase_by_name(phrase_name)
        if phrase_row is None:
            messagebox.showwarning("문구 없음", "선택한 문구를 찾을 수 없습니다.")
            return

        phrase = phrase_row["phrase"]
        if kind == "clinical":
            target = self.get_focused_clinical_textbox()
            if target is None:
                messagebox.showwarning(
                    "입력칸 선택",
                    "문구를 넣을 내용 칸을 먼저 클릭해 주세요.",
                )
                return
            _field_name, textbox = target
            self.insert_text_into_textbox(textbox, phrase)
            return

        textbox = self.knowledge_textboxes.get(kind)
        if textbox is None:
            return
        self.insert_text_into_textbox(textbox, phrase)

    def add_quick_phrase_from_dialog(self) -> None:
        name_dialog = ctk.CTkInputDialog(
            text="문구 이름을 입력하세요.",
            title="자주 쓰는 문구 추가",
        )
        name = name_dialog.get_input()
        if name is None:
            return

        phrase_dialog = ctk.CTkInputDialog(
            text="삽입할 문구를 입력하세요.",
            title="자주 쓰는 문구 추가",
        )
        phrase = phrase_dialog.get_input()
        if phrase is None:
            return

        try:
            added_name = self.db.add_quick_phrase(name, phrase)
            self.refresh_phrase_menus()
            self.case_phrase_var.set(added_name)
            for phrase_var in self.knowledge_phrase_vars.values():
                phrase_var.set(added_name)
            self.populate_phrase_manager_if_open()
            messagebox.showinfo("문구 추가", f"{added_name} 문구를 추가했습니다.")
        except Exception as exc:
            messagebox.showerror("문구 추가 실패", str(exc))

    def refresh_phrase_menus(self) -> None:
        options = self.get_phrase_options()
        if hasattr(self, "case_phrase_menu"):
            self.case_phrase_menu.configure(values=options)
        for menu in self.knowledge_phrase_menus.values():
            menu.configure(values=options)

    def populate_phrase_manager_if_open(self) -> None:
        phrase_window = getattr(self, "phrase_manager_window", None)
        if phrase_window is not None and phrase_window.winfo_exists():
            self.populate_phrase_manager()

    def open_phrase_manager(self) -> None:
        phrase_window = getattr(self, "phrase_manager_window", None)
        if phrase_window is not None and phrase_window.winfo_exists():
            self.populate_phrase_manager()
            self.bring_popup_to_front(phrase_window)
            return

        self.phrase_manager_window = ctk.CTkToplevel(self)
        self.phrase_manager_window.title("자주 쓰는 문구 관리")
        self.phrase_manager_window.geometry("820x560")
        self.phrase_manager_window.minsize(680, 460)
        self.style_popup_window(self.phrase_manager_window)
        self.phrase_manager_window.grid_columnconfigure(0, weight=1)
        self.phrase_manager_window.grid_rowconfigure(1, weight=1)

        self.selected_phrase_id: int | None = None
        self.phrase_name_var = StringVar()
        self.phrase_manager_status_var = StringVar(value="새 문구 작성 중")

        top_row = ctk.CTkFrame(self.phrase_manager_window, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=24, pady=(22, 12), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row,
            text="자주 쓰는 문구 관리",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top_row,
            text="새 문구",
            width=90,
            command=self.start_new_phrase,
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        content = ctk.CTkFrame(self.phrase_manager_window, fg_color="transparent")
        content.grid(row=1, column=0, padx=24, pady=(0, 24), sticky="nsew")
        content.grid_columnconfigure(0, weight=0)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        list_panel = ctk.CTkFrame(
            content,
            width=280,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        list_panel.grid(row=0, column=0, padx=(0, 12), sticky="ns")
        list_panel.grid_propagate(False)
        list_panel.grid_columnconfigure(0, weight=1)
        list_panel.grid_rowconfigure(1, weight=1)

        list_top = ctk.CTkFrame(list_panel, fg_color="transparent")
        list_top.grid(row=0, column=0, padx=12, pady=12, sticky="ew")
        list_top.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            list_top,
            text="문구 목록",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkButton(
            list_top,
            text="위",
            width=46,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=lambda: self.move_selected_phrase(-1),
        ).grid(row=0, column=1, padx=(6, 0), sticky="e")
        ctk.CTkButton(
            list_top,
            text="아래",
            width=54,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=lambda: self.move_selected_phrase(1),
        ).grid(row=0, column=2, padx=(6, 0), sticky="e")

        self.phrase_manager_list_frame = ctk.CTkScrollableFrame(
            list_panel,
            fg_color=UI_PANEL,
            corner_radius=10,
        )
        self.phrase_manager_list_frame.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")
        self.phrase_manager_list_frame.grid_columnconfigure(0, weight=1)

        editor = ctk.CTkScrollableFrame(
            content,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        editor.grid(row=0, column=1, sticky="nsew")
        editor.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            editor,
            textvariable=self.phrase_manager_status_var,
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, columnspan=2, padx=14, pady=(14, 10), sticky="ew")

        ctk.CTkLabel(editor, text="이름").grid(row=1, column=0, padx=14, pady=8, sticky="w")
        ctk.CTkEntry(
            editor,
            textvariable=self.phrase_name_var,
            height=34,
        ).grid(row=1, column=1, padx=14, pady=8, sticky="ew")

        ctk.CTkLabel(editor, text="문구").grid(row=2, column=0, padx=14, pady=8, sticky="nw")
        self.phrase_body_text = ctk.CTkTextbox(editor, height=260, wrap="word")
        self.phrase_body_text.grid(row=2, column=1, padx=14, pady=8, sticky="ew")
        self.enable_tab_focus_navigation(self.phrase_body_text)

        button_row = ctk.CTkFrame(editor, fg_color="transparent")
        button_row.grid(row=3, column=1, padx=14, pady=(8, 16), sticky="e")
        ctk.CTkButton(
            button_row,
            text="삭제",
            width=76,
            fg_color=UI_DANGER,
            hover_color=UI_DANGER_HOVER,
            command=self.delete_selected_phrase,
        ).grid(row=0, column=0, padx=(0, 8), sticky="e")
        ctk.CTkButton(
            button_row,
            text="저장",
            width=90,
            command=self.save_phrase_from_manager,
        ).grid(row=0, column=1, sticky="e")

        self.start_new_phrase()
        self.populate_phrase_manager()
        self.bring_popup_to_front(self.phrase_manager_window)

    def populate_phrase_manager(self) -> None:
        if not hasattr(self, "phrase_manager_list_frame"):
            return

        for child in self.phrase_manager_list_frame.winfo_children():
            child.destroy()

        phrases = self.db.get_quick_phrases()
        if not phrases:
            ctk.CTkLabel(
                self.phrase_manager_list_frame,
                text="등록된 문구 없음",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).grid(row=0, column=0, padx=10, pady=10, sticky="ew")
            return

        for row_index, phrase in enumerate(phrases):
            selected = self.selected_phrase_id == int(phrase["id"])
            button_options = {
                "text": phrase["name"],
                "anchor": "w",
                "height": 42,
                "command": lambda phrase_id=int(phrase["id"]): (
                    self.load_phrase_into_manager(phrase_id)
                ),
            }
            if selected:
                button_options["fg_color"] = UI_PRIMARY
                button_options["hover_color"] = UI_PRIMARY_HOVER
            ctk.CTkButton(
                self.phrase_manager_list_frame,
                **button_options,
            ).grid(row=row_index, column=0, padx=8, pady=4, sticky="ew")
        self.apply_tailwind_widget_styles(self.phrase_manager_window)

    def start_new_phrase(self) -> None:
        if not hasattr(self, "phrase_name_var"):
            return
        self.selected_phrase_id = None
        self.phrase_name_var.set("")
        self.set_textbox_value(self.phrase_body_text, "")
        self.phrase_manager_status_var.set("새 문구 작성 중")
        self.populate_phrase_manager()

    def load_phrase_into_manager(self, phrase_id: int) -> None:
        phrase = self.db.get_quick_phrase(phrase_id)
        if phrase is None:
            messagebox.showwarning("문구 없음", "선택한 문구를 찾을 수 없습니다.")
            self.start_new_phrase()
            self.populate_phrase_manager()
            return

        self.selected_phrase_id = int(phrase["id"])
        self.phrase_name_var.set(phrase["name"])
        self.set_textbox_value(self.phrase_body_text, phrase["phrase"])
        self.phrase_manager_status_var.set(f"수정 중: {phrase['name']}")
        self.populate_phrase_manager()

    def save_phrase_from_manager(self) -> None:
        name = self.phrase_name_var.get()
        phrase_text = self.get_textbox_value(self.phrase_body_text)

        try:
            if self.selected_phrase_id is None:
                saved_name = self.db.add_quick_phrase(name, phrase_text)
                saved_phrase = self.db.get_quick_phrase_by_name(saved_name)
                if saved_phrase:
                    self.selected_phrase_id = int(saved_phrase["id"])
            else:
                saved_name = self.db.update_quick_phrase(
                    self.selected_phrase_id,
                    name,
                    phrase_text,
                )
            self.phrase_name_var.set(saved_name)
            self.phrase_manager_status_var.set(f"수정 중: {saved_name}")
            self.refresh_phrase_menus()
            self.populate_phrase_manager()
            messagebox.showinfo("문구 저장", f"{saved_name} 문구를 저장했습니다.")
        except Exception as exc:
            messagebox.showerror("문구 저장 실패", str(exc))

    def delete_selected_phrase(self) -> None:
        if self.selected_phrase_id is None:
            messagebox.showwarning("문구 선택", "삭제할 문구를 먼저 선택해 주세요.")
            return

        phrase = self.db.get_quick_phrase(self.selected_phrase_id)
        if phrase is None:
            messagebox.showwarning("문구 없음", "선택한 문구를 찾을 수 없습니다.")
            self.start_new_phrase()
            self.populate_phrase_manager()
            return

        confirmed = messagebox.askyesno(
            "문구 삭제",
            f"{phrase['name']} 문구를 삭제할까요?",
        )
        if not confirmed:
            return

        try:
            deleted_name = self.db.delete_quick_phrase(self.selected_phrase_id)
            self.start_new_phrase()
            self.refresh_phrase_menus()
            self.case_phrase_var.set(PHRASE_PLACEHOLDER)
            for phrase_var in self.knowledge_phrase_vars.values():
                phrase_var.set(PHRASE_PLACEHOLDER)
            self.populate_phrase_manager()
            messagebox.showinfo("문구 삭제", f"{deleted_name} 문구를 삭제했습니다.")
        except Exception as exc:
            messagebox.showerror("문구 삭제 실패", str(exc))

    def move_selected_phrase(self, direction: int) -> None:
        if self.selected_phrase_id is None:
            messagebox.showwarning("문구 선택", "순서를 바꿀 문구를 먼저 선택해 주세요.")
            return

        try:
            self.db.move_quick_phrase(self.selected_phrase_id, direction)
            self.refresh_phrase_menus()
            self.populate_phrase_manager()
        except Exception as exc:
            messagebox.showerror("문구 이동 실패", str(exc))

    def insert_text_into_textbox(self, textbox: ctk.CTkTextbox, text: str) -> None:
        current = self.get_textbox_value(textbox)
        prefix = "\n" if current else ""
        textbox.insert("insert", f"{prefix}{text}")
        textbox.focus_set()

    def auto_generate_knowledge_title(self, kind: str) -> str:
        title = self.generate_knowledge_title(kind)
        self.knowledge_title_vars[kind].set(title)
        return title

    def generate_knowledge_title(self, kind: str) -> str:
        self.ensure_knowledge_state(kind)
        content = self.get_textbox_value(self.knowledge_textboxes[kind])
        ignored_headings = {
            "핵심 요약",
            "임상/업무 적용",
            "주의할 점",
            "추가로 확인할 자료",
        }
        for line in content.splitlines():
            cleaned = re.sub(r"\[\[image:[a-fA-F0-9]+\]\]", "", line)
            cleaned = cleaned.strip().strip("#").strip("-").strip()
            cleaned = cleaned.rstrip(":").strip()
            if not cleaned or cleaned in ignored_headings:
                continue
            return ArchiveDatabase.shorten(cleaned, max_len=34)

        subcategory = self.knowledge_subcategory_vars[kind].get() or DEFAULT_KNOWLEDGE_SUBCATEGORY
        return f"{subcategory} 메모 {datetime.now().strftime('%Y-%m-%d')}"

    def get_clinical_draft_payload(self) -> dict:
        body = self.get_clinical_body_text()
        sections = self.split_clinical_body_sections(body)
        return {
            "subcategory": self.subcategory_var.get(),
            "title": self.case_title_var.get(),
            "learning_stage": self.case_learning_stage_var.get(),
            "tags": self.case_tags_var.get(),
            "body": body,
            "cc": sections["cc"],
            "diagnosis": sections["diagnosis"],
            "treatment_plan": sections["treatment_plan"],
            "other_notes": sections["other_notes"],
            "pending_attachments": [
                str(path)
                for path in self.pending_attachments.get("clinical", [])
            ],
            "pending_inline_images": {
                field_name: {
                    token: str(path)
                    for token, path in token_map.items()
                }
                for field_name, token_map in self.pending_inline_images.items()
            },
        }

    def get_knowledge_draft_payload(self, kind: str) -> dict:
        self.ensure_knowledge_state(kind)
        return {
            "subcategory": self.knowledge_subcategory_vars[kind].get(),
            "title": self.knowledge_title_vars[kind].get(),
            "learning_stage": self.knowledge_stage_vars[kind].get(),
            "tags": self.knowledge_tag_vars[kind].get(),
            "content": self.get_textbox_value(self.knowledge_textboxes[kind]),
            "pending_attachments": [
                str(path)
                for path in self.pending_attachments.get(kind, [])
            ],
        }

    def save_clinical_draft(self, manual: bool = False) -> bool:
        if not self.has_clinical_form_content():
            if manual:
                messagebox.showwarning("임시 저장", "임시 저장할 내용이 없습니다.")
            return False

        self.db.save_form_draft("clinical", "clinical", self.get_clinical_draft_payload())
        self.update_draft_status_label("clinical", "임시저장 완료")
        if manual:
            messagebox.showinfo("임시 저장", "임상증례 입력 내용을 임시 저장했습니다.")
        return True

    def save_knowledge_draft(self, kind: str, manual: bool = False) -> bool:
        self.ensure_knowledge_state(kind)
        if not self.has_knowledge_form_content(kind):
            if manual:
                messagebox.showwarning("임시 저장", "임시 저장할 내용이 없습니다.")
            return False

        self.db.save_form_draft(kind, kind, self.get_knowledge_draft_payload(kind))
        self.update_draft_status_label(kind, "임시저장 완료")
        if manual:
            messagebox.showinfo("임시 저장", f"{self.get_category_label(kind)} 입력 내용을 임시 저장했습니다.")
        return True

    def save_all_drafts(self, manual: bool = False) -> int:
        saved_count = 0
        if hasattr(self, "cc_text") and self.save_clinical_draft(manual=False):
            saved_count += 1

        for category in self.main_categories:
            kind = category["kind"]
            if kind == "clinical" or kind not in self.knowledge_textboxes:
                continue
            if self.save_knowledge_draft(kind, manual=False):
                saved_count += 1

        if manual:
            messagebox.showinfo("임시 저장", f"입력 내용 {saved_count}개를 임시 저장했습니다.")
        return saved_count

    def confirm_leave_record_area(self) -> bool:
        if getattr(self, "current_workspace_view", "") != "record":
            return True

        changed_labels = self.get_changed_draft_labels()
        if not changed_labels:
            return True

        label_text = ", ".join(changed_labels[:4])
        if len(changed_labels) > 4:
            label_text += f" 외 {len(changed_labels) - 4}개"

        answer = messagebox.askyesnocancel(
            "작성 중인 내용",
            (
                "작성 중인 내용이 아직 임시저장되지 않았습니다.\n\n"
                f"대상: {label_text}\n\n"
                "이동하기 전에 임시저장할까요?\n\n"
                "예: 임시저장 후 이동\n"
                "아니오: 저장하지 않고 이동\n"
                "취소: 계속 작성"
            ),
        )
        if answer is None:
            return False
        if answer is False:
            return True

        try:
            saved_count = self.save_all_drafts(manual=False)
        except Exception as exc:
            messagebox.showerror("임시 저장 실패", str(exc))
            return False

        if saved_count <= 0:
            messagebox.showwarning("임시 저장", "임시 저장할 내용을 찾지 못했습니다.")
            return False
        return True

    def get_changed_draft_labels(self) -> list[str]:
        changed_labels: list[str] = []
        if hasattr(self, "cc_text") and self.has_clinical_form_content():
            payload = self.get_clinical_draft_payload()
            if self.is_draft_payload_changed("clinical", payload):
                changed_labels.append("임상증례")

        for category in self.main_categories:
            kind = category["kind"]
            if kind == "clinical" or kind not in self.knowledge_textboxes:
                continue
            if self.has_knowledge_form_content(kind):
                payload = self.get_knowledge_draft_payload(kind)
                if self.is_draft_payload_changed(kind, payload):
                    changed_labels.append(self.get_category_label(kind))
        return changed_labels

    def is_draft_payload_changed(self, draft_key: str, payload: dict) -> bool:
        draft = self.db.get_form_draft(draft_key)
        if draft is None:
            return True
        return self.normalize_draft_payload(payload) != self.normalize_draft_payload(
            draft.get("payload") or {}
        )

    @staticmethod
    def normalize_draft_payload(payload: dict) -> str:
        return json.dumps(payload or {}, ensure_ascii=False, sort_keys=True)

    def schedule_auto_save(self) -> None:
        self.auto_save_after_id = self.after(AUTO_SAVE_INTERVAL_MS, self.auto_save_drafts)

    def reschedule_auto_save(self) -> None:
        if self.auto_save_after_id is not None:
            try:
                self.after_cancel(self.auto_save_after_id)
            except Exception:
                pass
            self.auto_save_after_id = None
        self.schedule_auto_save()

    def auto_save_drafts(self) -> None:
        self.auto_save_after_id = None
        try:
            self.save_all_drafts(manual=False)
        finally:
            self.schedule_auto_save()

    def schedule_auto_backup_check(self, delay_ms: int = 3_600_000) -> None:
        if AUTO_BACKUP_INTERVAL_DAYS <= 0:
            self.auto_backup_after_id = None
            return
        self.auto_backup_after_id = self.after(delay_ms, self.auto_backup_if_due)

    def reschedule_auto_backup_check(self) -> None:
        if self.auto_backup_after_id is not None:
            try:
                self.after_cancel(self.auto_backup_after_id)
            except Exception:
                pass
            self.auto_backup_after_id = None
        self.schedule_auto_backup_check(delay_ms=5000)

    def auto_backup_if_due(self) -> None:
        self.auto_backup_after_id = None
        try:
            backup_path = self.create_auto_backup_if_due()
            if backup_path:
                self.last_auto_backup_error_message = None
                self.refresh_backup_manager_if_open()
        except Exception as exc:
            self.notify_auto_backup_failure(exc)
        finally:
            self.schedule_auto_backup_check()

    def create_auto_backup_if_due(self) -> Path | None:
        global APP_CONFIG

        if AUTO_BACKUP_INTERVAL_DAYS <= 0:
            return None

        now = datetime.now()
        last_backup_text = str(self.app_config.get("last_auto_backup_at") or "")
        last_backup_at = None
        if last_backup_text:
            try:
                last_backup_at = datetime.fromisoformat(last_backup_text)
            except ValueError:
                last_backup_at = None

        if last_backup_at and now - last_backup_at < timedelta(days=AUTO_BACKUP_INTERVAL_DAYS):
            return None

        backup_path = self.create_backup_zip("auto_backup")
        self.app_config["last_auto_backup_at"] = now.isoformat(timespec="seconds")
        save_app_config(self.app_config)
        APP_CONFIG = dict(self.app_config)
        return backup_path

    def notify_auto_backup_failure(self, exc: Exception) -> None:
        error_message = str(exc)
        if error_message == self.last_auto_backup_error_message:
            return
        self.last_auto_backup_error_message = error_message
        messagebox.showwarning(
            "자동 백업 실패",
            (
                "자동 백업을 완료하지 못했습니다.\n"
                "설정의 백업 목록 또는 점검 화면에서 저장 위치를 확인해 주세요.\n\n"
                f"오류: {error_message}"
            ),
        )

    def load_form_draft(self, kind: str) -> None:
        draft = self.db.get_form_draft(kind)
        if draft is None:
            messagebox.showinfo("임시저장 없음", "불러올 임시저장 내용이 없습니다.")
            return

        has_content = (
            self.has_clinical_form_content()
            if kind == "clinical"
            else self.has_knowledge_form_content(kind)
        )
        if has_content and not messagebox.askyesno(
            "임시저장 불러오기",
            "현재 입력 중인 내용을 임시저장 내용으로 덮어쓸까요?",
        ):
            return

        payload = draft["payload"]
        if kind == "clinical":
            self.subcategory_var.set(payload.get("subcategory") or self.get_default_subcategory())
            self.case_title_var.set(payload.get("title") or "")
            self.case_learning_stage_var.set(payload.get("learning_stage") or LEARNING_STAGES[0])
            self.case_tags_var.set(payload.get("tags") or "")
            body = payload.get("body")
            if body is None:
                body = self.make_clinical_body_from_sections(
                    payload.get("cc") or "",
                    payload.get("diagnosis") or "",
                    payload.get("treatment_plan") or "",
                    payload.get("other_notes") or "",
                )
            self.set_textbox_value(self.clinical_body_text, body)
            self.pending_attachments["clinical"] = [
                Path(path)
                for path in payload.get("pending_attachments", [])
                if Path(path).exists()
            ]
            self.refresh_pending_attachment_list("clinical")
            inline_images = payload.get("pending_inline_images", {})
            self.clear_pending_inline_images()
            merged_inline_images = {}
            for token_map in inline_images.values():
                merged_inline_images.update(
                    {
                        token: Path(path)
                        for token, path in token_map.items()
                        if Path(path).exists()
                    }
                )
            self.pending_inline_images["cc"] = merged_inline_images
        else:
            self.ensure_knowledge_state(kind)
            self.knowledge_subcategory_vars[kind].set(
                payload.get("subcategory") or self.get_default_knowledge_subcategory(kind)
            )
            self.knowledge_title_vars[kind].set(payload.get("title") or "")
            self.knowledge_stage_vars[kind].set(payload.get("learning_stage") or LEARNING_STAGES[0])
            self.knowledge_tag_vars[kind].set(payload.get("tags") or "")
            self.set_textbox_value(
                self.knowledge_textboxes[kind],
                payload.get("content") or "",
            )
            self.pending_attachments[kind] = [
                Path(path)
                for path in payload.get("pending_attachments", [])
                if Path(path).exists()
            ]
            self.refresh_pending_attachment_list(kind)

        self.update_draft_status_label(kind, f"불러옴: {draft['updated_at']}")

    def delete_form_draft(self, kind: str, show_message: bool = False) -> None:
        self.db.delete_form_draft(kind)
        self.update_draft_status_label(kind, "임시저장 없음")
        if show_message:
            messagebox.showinfo("임시저장 삭제", "임시저장 내용을 삭제했습니다.")

    def update_draft_status_label(self, kind: str, status: str) -> None:
        now = datetime.now().strftime("%H:%M")
        display_status = f"{status} ({now})" if "없음" not in status and ":" not in status else status
        if kind == "clinical":
            self.case_draft_status_var.set(display_status)
            return
        self.ensure_knowledge_state(kind)
        self.knowledge_draft_status_vars[kind].set(display_status)

    def refresh_draft_status_labels(self) -> None:
        if hasattr(self, "case_draft_status_var"):
            clinical_draft = self.db.get_form_draft("clinical")
            self.case_draft_status_var.set(
                f"임시저장 있음: {clinical_draft['updated_at']}"
                if clinical_draft
                else "임시저장 없음"
            )

        for category in self.main_categories:
            kind = category["kind"]
            if kind == "clinical":
                continue
            self.ensure_knowledge_state(kind)
            draft = self.db.get_form_draft(kind)
            self.knowledge_draft_status_vars[kind].set(
                f"임시저장 있음: {draft['updated_at']}"
                if draft
                else "임시저장 없음"
            )

    def build_selected_detail(self, parent: ctk.CTkFrame) -> None:
        detail = ctk.CTkFrame(
            parent,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        detail.grid(row=0, column=0, padx=28, pady=(26, 20), sticky="nsew")
        detail.grid_columnconfigure(0, weight=1)
        detail.grid_rowconfigure(3, weight=1, minsize=620)
        detail.grid_rowconfigure(4, weight=0, minsize=30)
        detail.grid_rowconfigure(5, weight=0, minsize=0)

        top_row = ctk.CTkFrame(detail, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 10))
        top_row.grid_columnconfigure(0, weight=1)

        self.detail_title = ctk.CTkLabel(
            top_row,
            text="선택한 항목",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        self.detail_title.grid(row=0, column=0, sticky="w")

        self.favorite_button = ctk.CTkButton(
            top_row,
            text="중요",
            width=86,
            state="disabled",
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.toggle_selected_favorite,
        )
        self.favorite_button.grid(row=0, column=1, padx=(8, 8), sticky="e")

        self.edit_button = ctk.CTkButton(
            top_row,
            text="수정",
            width=76,
            state="disabled",
            command=self.start_edit_selected,
        )
        self.edit_button.grid(row=0, column=2, padx=(0, 8), sticky="e")

        self.delete_button = ctk.CTkButton(
            top_row,
            text="삭제",
            width=76,
            state="disabled",
            fg_color=UI_DANGER,
            hover_color=UI_DANGER_HOVER,
            command=self.delete_selected_item,
        )
        self.delete_button.grid(row=0, column=3, padx=(0, 8), sticky="e")

        self.attach_button = ctk.CTkButton(
            top_row,
            text="파일 첨부",
            width=96,
            state="disabled",
            command=self.attach_files_to_selected,
        )
        self.attach_button.grid(row=0, column=4, padx=(0, 8), sticky="e")

        self.export_pdf_button = ctk.CTkButton(
            top_row,
            text="PDF 저장",
            width=88,
            state="disabled",
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.export_selected_item_pdf,
        )
        self.export_pdf_button.grid(row=0, column=5, padx=(0, 8), sticky="e")

        self.print_button = ctk.CTkButton(
            top_row,
            text="인쇄",
            width=70,
            state="disabled",
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.print_selected_item,
        )
        self.print_button.grid(row=0, column=6, sticky="e")

        self.detail_meta_frame = ctk.CTkFrame(
            detail,
            fg_color=UI_PANEL,
            corner_radius=12,
            border_width=1,
            border_color=UI_BORDER,
        )
        self.detail_meta_frame.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 6))
        self.detail_meta_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

        self.detail_view_options_row = ctk.CTkFrame(detail, fg_color="transparent")
        self.detail_view_options_row.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 4))
        self.detail_view_options_row.grid_columnconfigure(0, weight=1)

        image_size_row = ctk.CTkFrame(self.detail_view_options_row, fg_color="transparent")
        image_size_row.grid(row=0, column=1, sticky="e")
        ctk.CTkLabel(
            image_size_row,
            text="본문 이미지",
            text_color=UI_SUBTLE_TEXT,
        ).grid(row=0, column=0, padx=(0, 8))
        self.detail_image_size_control = ctk.CTkSegmentedButton(
            image_size_row,
            values=DETAIL_IMAGE_SIZE_OPTIONS,
            variable=self.detail_image_size_var,
            command=lambda _value: self.change_detail_image_size(),
        )
        self.detail_image_size_control.grid(row=0, column=1, sticky="e")

        self.detail_text = ctk.CTkTextbox(detail, height=1400, wrap="word")
        self.detail_text.grid(row=3, column=0, sticky="nsew", padx=18, pady=(0, 0))
        self.detail_text.configure(state="disabled")

        self.attachment_header = ctk.CTkFrame(detail, fg_color="transparent")
        self.attachment_header.grid_columnconfigure(0, weight=1)

        image_label = ctk.CTkLabel(
            self.attachment_header,
            textvariable=self.attachment_summary_var,
            font=ctk.CTkFont(size=9),
            text_color=UI_SUBTLE_TEXT,
        )
        image_label.grid(row=0, column=0, sticky="w")

        self.attachment_filter_control = ctk.CTkSegmentedButton(
            self.attachment_header,
            values=ATTACHMENT_FILTERS,
            variable=self.attachment_filter_var,
            command=lambda _value: self.apply_attachment_filter(),
        )
        self.attachment_filter_control.grid(row=0, column=1, sticky="e")
        self.attachment_filter_control.grid_remove()

        self.image_frame = ctk.CTkFrame(
            detail,
            height=30,
            fg_color=UI_PANEL,
            corner_radius=8,
        )
        self.image_frame.grid(row=4, column=0, sticky="ew", padx=18, pady=(2, 4))
        self.image_frame.grid_propagate(False)
        self.image_frame.grid_columnconfigure(0, weight=1)

    def refresh_results(self) -> None:
        for child in self.results_frame.winfo_children():
            child.destroy()

        main_categories = self.sync_main_categories()
        self.refresh_filter_options()
        clinical_subcategories = self.sync_clinical_subcategories()
        results = self.db.search(
            self.search_var.get(),
            self.stage_filter_var.get(),
            self.get_effective_tag_filter(),
            self.get_selected_filter_category_kind(),
            self.filter_subcategory_var.get(),
            self.favorites_only_var.get(),
            self.sort_var.get(),
        )
        self.last_search_results_count = len(results)
        self.update_search_result_summary(results)
        grouped_results = {
            category["kind"]: []
            for category in main_categories
        }
        for item in results:
            grouped_results.setdefault(item["kind"], []).append(item)

        row_index = 0
        if not self.has_active_search_context():
            row_index = self.render_recently_viewed_section(row_index)
        for category in main_categories:
            kind = category["kind"]
            label = category["name"]
            items = grouped_results.get(kind, [])
            collapsed = self.sidebar_collapsed.get(kind, False)
            header = ctk.CTkButton(
                self.results_frame,
                text=self.make_sidebar_header_text(label, len(items), collapsed),
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w",
                fg_color=UI_PANEL,
                hover_color=UI_NAV_HOVER,
                text_color=UI_TEXT,
                border_width=1,
                border_color=UI_BORDER,
                command=lambda selected_kind=kind: self.toggle_sidebar_category(selected_kind),
            )
            header.grid(
                row=row_index,
                column=0,
                padx=10,
                pady=(14 if row_index else 8, 4),
                sticky="ew",
            )
            row_index += 1

            if collapsed:
                continue

            if not items:
                empty_label = ctk.CTkLabel(
                    self.results_frame,
                    text="항목 없음",
                    text_color=UI_SUBTLE_TEXT,
                    anchor="w",
                )
                empty_label.grid(row=row_index, column=0, padx=18, pady=(0, 8), sticky="ew")
                row_index += 1
                continue

            if kind == "clinical":
                row_index = self.render_clinical_sidebar_groups(
                    items,
                    row_index,
                    clinical_subcategories,
                )
                continue

            row_index = self.render_knowledge_sidebar_groups(
                kind,
                items,
                row_index,
                self.sync_knowledge_subcategories(kind),
            )

        self.refresh_main_dashboard_if_visible()
        self.apply_tailwind_widget_styles(self.results_frame)

    def has_active_search_context(self) -> bool:
        return any(
            [
                self.search_var.get().strip(),
                self.stage_filter_var.get() != ALL_STAGE_FILTER,
                self.get_selected_filter_category_kind(),
                self.filter_subcategory_var.get() != ALL_FILTER,
                bool(self.get_effective_tag_filter()),
                self.favorites_only_var.get(),
            ]
        )

    def update_search_result_summary(self, results: list[dict]) -> None:
        if not hasattr(self, "search_result_summary_label"):
            return
        keyword = self.search_var.get().strip()
        parts: list[str] = []
        if keyword:
            parts.append(f"검색어 '{ArchiveDatabase.shorten(keyword, 24)}'")
        if self.stage_filter_var.get() != ALL_STAGE_FILTER:
            parts.append(f"학습 {self.stage_filter_var.get()}")
        category_name = self.filter_category_var.get()
        if category_name and category_name != ALL_FILTER:
            parts.append(f"카테고리 {category_name}")
        if self.filter_subcategory_var.get() != ALL_FILTER:
            parts.append(f"하위 {self.filter_subcategory_var.get()}")
        tag_filter = self.get_effective_tag_filter()
        if tag_filter:
            parts.append(f"태그 #{tag_filter}")
        if self.favorites_only_var.get():
            parts.append("중요만")

        result_text = f"결과 {len(results)}개"
        if parts:
            summary = f"{result_text} · " + " · ".join(parts)
        else:
            summary = f"전체 항목 · {result_text}"
        summary += f" · {self.sort_var.get()}"
        self.search_result_summary_label.configure(text=summary)

    def render_recently_viewed_section(self, row_index: int) -> int:
        recent_items = self.db.get_recently_viewed_items(limit=8)
        header = ctk.CTkButton(
            self.results_frame,
            text=self.make_sidebar_header_text(
                "최근 본 항목",
                len(recent_items),
                self.recent_views_collapsed,
            ),
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
            fg_color=UI_PANEL,
            hover_color=UI_NAV_HOVER,
            text_color=UI_TEXT,
            border_width=1,
            border_color=UI_BORDER,
            command=self.toggle_recent_views,
        )
        header.grid(row=row_index, column=0, padx=10, pady=(8, 4), sticky="ew")
        row_index += 1

        if self.recent_views_collapsed:
            return row_index

        if not recent_items:
            ctk.CTkLabel(
                self.results_frame,
                text="최근 본 항목 없음",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).grid(row=row_index, column=0, padx=18, pady=(0, 8), sticky="ew")
            return row_index + 1

        for item in recent_items:
            button = ctk.CTkButton(
                self.results_frame,
                text=self.make_result_button_text(item, item.get("title") or "제목 없음"),
                anchor="w",
                height=self.get_result_button_height(item),
                fg_color="transparent",
                hover_color=UI_NAV_HOVER,
                text_color=UI_TEXT,
                command=lambda selected=item: self.show_item(selected),
            )
            button.grid(row=row_index, column=0, padx=8, pady=4, sticky="ew")
            row_index += 1

        return row_index

    def render_clinical_sidebar_groups(
        self,
        items: list[dict],
        row_index: int,
        clinical_subcategories: list[str],
    ) -> int:
        grouped_by_subcategory = {
            subcategory: []
            for subcategory in clinical_subcategories
        }
        for item in items:
            grouped_by_subcategory.setdefault(item.get("subcategory", "기타"), []).append(item)

        for subcategory in clinical_subcategories:
            subcategory_items = grouped_by_subcategory.get(subcategory, [])
            collapsed = self.clinical_subcategory_collapsed.get(subcategory, False)
            sub_label = ctk.CTkButton(
                self.results_frame,
                text=self.make_sidebar_header_text(subcategory, len(subcategory_items), collapsed),
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
                fg_color="transparent",
                hover_color=UI_NAV_HOVER,
                text_color=UI_SUBTLE_TEXT,
                command=lambda selected=subcategory: self.toggle_clinical_subcategory(selected),
            )
            sub_label.grid(row=row_index, column=0, padx=16, pady=(8, 2), sticky="ew")
            row_index += 1

            if collapsed:
                continue

            if not subcategory_items:
                empty_label = ctk.CTkLabel(
                    self.results_frame,
                    text="항목 없음",
                    text_color=UI_SUBTLE_TEXT,
                    anchor="w",
                )
                empty_label.grid(row=row_index, column=0, padx=28, pady=(0, 4), sticky="ew")
                row_index += 1
                continue

            for item in subcategory_items:
                button_text = self.make_result_button_text(item, item.get("title") or "제목 없음")
                button = ctk.CTkButton(
                    self.results_frame,
                    text=button_text,
                    anchor="w",
                    height=self.get_result_button_height(item),
                    fg_color="transparent",
                    hover_color=UI_NAV_HOVER,
                    text_color=UI_TEXT,
                    command=lambda selected=item: self.show_item(selected),
                )
                button.grid(row=row_index, column=0, padx=(22, 8), pady=4, sticky="ew")
                row_index += 1

        extra_subcategories = [
            subcategory
            for subcategory in grouped_by_subcategory
            if subcategory not in clinical_subcategories
        ]
        for subcategory in extra_subcategories:
            extra_items = grouped_by_subcategory[subcategory]
            collapsed = self.clinical_subcategory_collapsed.get(subcategory, False)
            sub_label = ctk.CTkButton(
                self.results_frame,
                text=self.make_sidebar_header_text(subcategory, len(extra_items), collapsed),
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
                fg_color="transparent",
                hover_color=UI_NAV_HOVER,
                text_color=UI_SUBTLE_TEXT,
                command=lambda selected=subcategory: self.toggle_clinical_subcategory(selected),
            )
            sub_label.grid(row=row_index, column=0, padx=16, pady=(8, 2), sticky="ew")
            row_index += 1
            if collapsed:
                continue
            for item in extra_items:
                button_text = self.make_result_button_text(item, item.get("title") or "제목 없음")
                button = ctk.CTkButton(
                    self.results_frame,
                    text=button_text,
                    anchor="w",
                    height=self.get_result_button_height(item),
                    fg_color="transparent",
                    hover_color=UI_NAV_HOVER,
                    text_color=UI_TEXT,
                    command=lambda selected=item: self.show_item(selected),
                )
                button.grid(row=row_index, column=0, padx=(22, 8), pady=4, sticky="ew")
                row_index += 1

        return row_index

    def render_knowledge_sidebar_groups(
        self,
        kind: str,
        items: list[dict],
        row_index: int,
        subcategories: list[str],
    ) -> int:
        grouped_by_subcategory = {
            subcategory: []
            for subcategory in subcategories
        }
        for item in items:
            grouped_by_subcategory.setdefault(
                item.get("subcategory", DEFAULT_KNOWLEDGE_SUBCATEGORY),
                [],
            ).append(item)

        for subcategory in subcategories:
            subcategory_items = grouped_by_subcategory.get(subcategory, [])
            collapsed = self.knowledge_subcategory_collapsed.get((kind, subcategory), False)
            sub_label = ctk.CTkButton(
                self.results_frame,
                text=self.make_sidebar_header_text(subcategory, len(subcategory_items), collapsed),
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
                fg_color="transparent",
                hover_color=UI_NAV_HOVER,
                text_color=UI_SUBTLE_TEXT,
                command=lambda selected=subcategory: self.toggle_knowledge_subcategory(
                    kind,
                    selected,
                ),
            )
            sub_label.grid(row=row_index, column=0, padx=16, pady=(8, 2), sticky="ew")
            row_index += 1

            if collapsed:
                continue

            if not subcategory_items:
                empty_label = ctk.CTkLabel(
                    self.results_frame,
                    text="항목 없음",
                    text_color=UI_SUBTLE_TEXT,
                    anchor="w",
                )
                empty_label.grid(row=row_index, column=0, padx=28, pady=(0, 4), sticky="ew")
                row_index += 1
                continue

            for item in subcategory_items:
                button_text = self.make_result_button_text(item, item.get("title") or "제목 없음")
                button = ctk.CTkButton(
                    self.results_frame,
                    text=button_text,
                    anchor="w",
                    height=self.get_result_button_height(item),
                    fg_color="transparent",
                    hover_color=UI_NAV_HOVER,
                    text_color=UI_TEXT,
                    command=lambda selected=item: self.show_item(selected),
                )
                button.grid(row=row_index, column=0, padx=(22, 8), pady=4, sticky="ew")
                row_index += 1

        extra_subcategories = [
            subcategory
            for subcategory in grouped_by_subcategory
            if subcategory not in subcategories
        ]
        for subcategory in extra_subcategories:
            extra_items = grouped_by_subcategory[subcategory]
            collapsed = self.knowledge_subcategory_collapsed.get((kind, subcategory), False)
            sub_label = ctk.CTkButton(
                self.results_frame,
                text=self.make_sidebar_header_text(subcategory, len(extra_items), collapsed),
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
                fg_color="transparent",
                hover_color=UI_NAV_HOVER,
                text_color=UI_SUBTLE_TEXT,
                command=lambda selected=subcategory: self.toggle_knowledge_subcategory(
                    kind,
                    selected,
                ),
            )
            sub_label.grid(row=row_index, column=0, padx=16, pady=(8, 2), sticky="ew")
            row_index += 1
            if collapsed:
                continue
            for item in extra_items:
                button_text = self.make_result_button_text(item, item.get("title") or "제목 없음")
                button = ctk.CTkButton(
                    self.results_frame,
                    text=button_text,
                    anchor="w",
                    height=self.get_result_button_height(item),
                    fg_color="transparent",
                    hover_color=UI_NAV_HOVER,
                    text_color=UI_TEXT,
                    command=lambda selected=item: self.show_item(selected),
                )
                button.grid(row=row_index, column=0, padx=(22, 8), pady=4, sticky="ew")
                row_index += 1

        return row_index

    def make_result_button_text(self, item: dict, base_text: str) -> str:
        title = self.highlight_text_for_display(base_text, self.search_var.get())
        if not self.should_show_search_match(item):
            return title

        lines = [title]
        matched_fields = item.get("search_matched_fields") or []
        if matched_fields:
            lines.append(f"매칭: {' · '.join(matched_fields[:4])}")
        preview = item.get("search_preview") or item.get("search_match") or ""
        if preview:
            preview = ArchiveDatabase.shorten(preview, 72)
            lines.append(f"미리보기: {self.highlight_text_for_display(preview, self.search_var.get())}")
        return "\n".join(lines)

    def should_show_search_match(self, item: dict) -> bool:
        if not self.search_var.get().strip():
            return False
        return bool(item.get("search_preview") or item.get("search_match") or item.get("search_matched_fields"))

    def get_result_button_height(self, item: dict) -> int:
        return 78 if self.should_show_search_match(item) else 42

    @staticmethod
    def highlight_text_for_display(text: str, keyword: str) -> str:
        highlighted = text or ""
        for term in ArchiveDatabase.get_search_terms(keyword):
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            highlighted = pattern.sub(lambda match: f"【{match.group(0)}】", highlighted)
        return highlighted

    @staticmethod
    def make_sidebar_header_text(label: str, count: int, collapsed: bool = False) -> str:
        marker = ">" if collapsed else "v"
        return f"{marker} {label} ({count})"

    @staticmethod
    def clean_clinical_section_heading(line: str) -> str:
        cleaned = re.sub(r"^[\s#\-\*\[\(]+", "", line or "")
        cleaned = re.sub(r"[\]\):\s]+$", "", cleaned)
        return re.sub(r"\s+", " ", cleaned).strip().casefold()

    @classmethod
    def split_clinical_body_sections(cls, body: str) -> dict[str, str]:
        sections = {
            "cc": [],
            "diagnosis": [],
            "treatment_plan": [],
            "other_notes": [],
        }
        current_field = "cc"
        found_heading = False

        for line in (body or "").splitlines():
            heading_key = CLINICAL_SECTION_ALIASES.get(
                cls.clean_clinical_section_heading(line)
            )
            if heading_key:
                current_field = heading_key
                found_heading = True
                continue
            sections[current_field].append(line)

        if not found_heading:
            return {
                "cc": (body or "").strip(),
                "diagnosis": "",
                "treatment_plan": "",
                "other_notes": "",
            }

        return {
            field_name: "\n".join(lines).strip()
            for field_name, lines in sections.items()
        }

    @staticmethod
    def make_clinical_body_from_sections(
        cc: str = "",
        diagnosis: str = "",
        treatment_plan: str = "",
        other_notes: str = "",
        include_empty_sections: bool = False,
    ) -> str:
        values = {
            "cc": cc or "",
            "diagnosis": diagnosis or "",
            "treatment_plan": treatment_plan or "",
            "other_notes": other_notes or "",
        }
        filled_count = sum(1 for value in values.values() if value.strip())
        if not include_empty_sections and filled_count <= 1 and values["cc"].strip():
            return values["cc"].strip()

        chunks: list[str] = []
        for field_name, label, _db_field in DETAIL_CLINICAL_SECTIONS:
            value = values[field_name].strip()
            if include_empty_sections or value:
                chunks.append(f"{label}\n{value}".rstrip())
        return "\n\n".join(chunks).strip()

    def get_clinical_body_text(self) -> str:
        textbox = getattr(self, "clinical_body_text", None)
        return self.get_textbox_value(textbox) if textbox is not None else ""

    def get_clinical_body_sections_from_form(self) -> dict[str, str]:
        return self.split_clinical_body_sections(self.get_clinical_body_text())

    def toggle_sidebar_category(self, kind: str) -> None:
        self.sidebar_collapsed[kind] = not self.sidebar_collapsed.get(kind, False)
        self.refresh_results()

    def toggle_recent_views(self) -> None:
        self.recent_views_collapsed = not self.recent_views_collapsed
        self.refresh_results()

    def toggle_clinical_subcategory(self, subcategory: str) -> None:
        self.clinical_subcategory_collapsed[subcategory] = not self.clinical_subcategory_collapsed.get(
            subcategory,
            False,
        )
        self.refresh_results()

    def toggle_knowledge_subcategory(self, kind: str, subcategory: str) -> None:
        key = (kind, subcategory)
        self.knowledge_subcategory_collapsed[key] = not self.knowledge_subcategory_collapsed.get(
            key,
            False,
        )
        self.refresh_results()

    def open_trash_window(self) -> None:
        trash_window = getattr(self, "trash_window", None)
        if trash_window is not None and trash_window.winfo_exists():
            self.populate_trash_list()
            self.bring_popup_to_front(trash_window)
            return

        self.trash_window = ctk.CTkToplevel(self)
        self.trash_window.title("휴지통")
        self.trash_window.geometry("820x600")
        self.trash_window.minsize(640, 420)
        self.style_popup_window(self.trash_window)
        self.trash_window.grid_columnconfigure(0, weight=1)
        self.trash_window.grid_rowconfigure(1, weight=1)

        top_row = ctk.CTkFrame(self.trash_window, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=24, pady=(22, 12), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row,
            text="휴지통",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top_row,
            text="새로고침",
            width=90,
            command=self.populate_trash_list,
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        self.trash_list_frame = ctk.CTkScrollableFrame(
            self.trash_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        self.trash_list_frame.grid(row=1, column=0, padx=24, pady=(0, 24), sticky="nsew")
        self.trash_list_frame.grid_columnconfigure(0, weight=1)

        self.populate_trash_list()
        self.bring_popup_to_front(self.trash_window)

    def populate_trash_list(self) -> None:
        list_frame = getattr(self, "trash_list_frame", None)
        if list_frame is None:
            return

        for child in list_frame.winfo_children():
            child.destroy()

        trashed_items = self.db.get_trashed_items()
        if not trashed_items:
            ctk.CTkLabel(
                list_frame,
                text="휴지통이 비어 있습니다.",
                text_color=UI_SUBTLE_TEXT,
            ).grid(row=0, column=0, padx=12, pady=18, sticky="w")
            return

        for row_index, item in enumerate(trashed_items):
            row_frame = ctk.CTkFrame(
                list_frame,
                fg_color=UI_SURFACE,
                corner_radius=14,
                border_width=1,
                border_color=UI_BORDER,
            )
            row_frame.grid(row=row_index, column=0, padx=6, pady=6, sticky="ew")
            row_frame.grid_columnconfigure(0, weight=1)

            title = item.get("title") or "제목 없음"
            category = item.get("category_name") or "카테고리"
            subcategory = item.get("subcategory") or "기본"
            deleted_at = item.get("deleted_at") or "삭제일 없음"
            learning_stage = item.get("learning_stage") or LEARNING_STAGES[0]

            ctk.CTkLabel(
                row_frame,
                text=f"{category} > {subcategory}",
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
            ).grid(row=0, column=0, padx=(12, 8), pady=(10, 2), sticky="ew")

            ctk.CTkLabel(
                row_frame,
                text=f"{title}\n{learning_stage} | 삭제일: {deleted_at}",
                anchor="w",
                justify="left",
            ).grid(row=1, column=0, padx=(12, 8), pady=(0, 10), sticky="ew")

            ctk.CTkButton(
                row_frame,
                text="복원",
                width=70,
                command=lambda selected=item: self.restore_item_from_trash(selected),
            ).grid(row=0, column=1, rowspan=2, padx=6, pady=10)

            ctk.CTkButton(
                row_frame,
                text="영구 삭제",
                width=86,
                fg_color=UI_DANGER,
                hover_color=UI_DANGER_HOVER,
                command=lambda selected=item: self.permanently_delete_from_trash(selected),
            ).grid(row=0, column=2, rowspan=2, padx=(0, 10), pady=10)

    def restore_item_from_trash(self, item: dict) -> None:
        try:
            self.db.restore_trashed_item(item["kind"], int(item["id"]))
            self.refresh_after_trash_change()
            messagebox.showinfo("복원 완료", "항목을 복원했습니다.")
        except Exception as exc:
            messagebox.showerror("복원 실패", str(exc))

    def permanently_delete_from_trash(self, item: dict) -> None:
        title = item.get("title") or "선택한 항목"
        confirmed = messagebox.askyesno(
            "영구 삭제",
            (
                f"{title} 항목을 영구 삭제할까요?\n"
                "영구 삭제하면 복원할 수 없고 첨부 파일 복사본도 함께 삭제됩니다."
            ),
        )
        if not confirmed:
            return

        try:
            file_paths = self.db.permanently_delete_item(item["kind"], int(item["id"]))
            deleted_files = self.delete_archived_files(file_paths)
            self.refresh_after_trash_change()
            message = "항목을 영구 삭제했습니다."
            if deleted_files:
                message += f"\n첨부 파일 {deleted_files}개도 함께 삭제했습니다."
            messagebox.showinfo("영구 삭제 완료", message)
        except Exception as exc:
            messagebox.showerror("영구 삭제 실패", str(exc))

    def refresh_after_trash_change(self) -> None:
        self.refresh_results()
        self.refresh_category_manager_if_open()
        self.refresh_tag_manager_if_open()
        self.refresh_trash_window_if_open()
        self.refresh_learning_dashboard_if_open()
        self.refresh_maintenance_window_if_open()

    def refresh_trash_window_if_open(self) -> None:
        trash_window = getattr(self, "trash_window", None)
        if trash_window is not None and trash_window.winfo_exists():
            self.populate_trash_list()
            self.apply_tailwind_widget_styles(trash_window)

    def open_learning_dashboard(self) -> None:
        dashboard_window = getattr(self, "learning_dashboard_window", None)
        if dashboard_window is not None and dashboard_window.winfo_exists():
            self.populate_learning_dashboard()
            self.bring_popup_to_front(dashboard_window)
            return

        self.learning_dashboard_window = ctk.CTkToplevel(self)
        self.learning_dashboard_window.title("학습 현황")
        self.learning_dashboard_window.geometry("900x680")
        self.learning_dashboard_window.minsize(720, 520)
        self.style_popup_window(self.learning_dashboard_window)
        self.learning_dashboard_window.grid_columnconfigure(0, weight=1)
        self.learning_dashboard_window.grid_rowconfigure(1, weight=1)

        top_row = ctk.CTkFrame(self.learning_dashboard_window, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=24, pady=(22, 12), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row,
            text="학습 현황",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top_row,
            text="새로고침",
            width=90,
            command=self.populate_learning_dashboard,
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        self.learning_dashboard_tabs = ctk.CTkTabview(
            self.learning_dashboard_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
            segmented_button_fg_color=UI_BG,
            segmented_button_selected_color=UI_PRIMARY,
            segmented_button_selected_hover_color=UI_PRIMARY_HOVER,
            segmented_button_unselected_color=UI_BG,
            segmented_button_unselected_hover_color=UI_NAV_HOVER,
            text_color=UI_TEXT,
        )
        self.learning_dashboard_tabs.grid(
            row=1,
            column=0,
            padx=24,
            pady=(0, 24),
            sticky="nsew",
        )

        for tab_name in ("요약", "복습 리스트", "체화 기록"):
            self.learning_dashboard_tabs.add(tab_name)

        self.learning_summary_tab = self.learning_dashboard_tabs.tab("요약")
        self.learning_review_tab = self.learning_dashboard_tabs.tab("복습 리스트")
        self.learning_completion_tab = self.learning_dashboard_tabs.tab("체화 기록")

        for tab in (
            self.learning_summary_tab,
            self.learning_review_tab,
            self.learning_completion_tab,
        ):
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)

        self.populate_learning_dashboard()
        self.bring_popup_to_front(self.learning_dashboard_window)

    def populate_learning_dashboard(self) -> None:
        dashboard_window = getattr(self, "learning_dashboard_window", None)
        if dashboard_window is None or not dashboard_window.winfo_exists():
            return
        if not hasattr(self, "learning_summary_tab"):
            return

        self.render_learning_summary_tab()
        self.render_review_candidates_tab()
        self.render_completion_history_tab()
        self.apply_tailwind_widget_styles(dashboard_window)

    def render_learning_summary_tab(self) -> None:
        tab = self.learning_summary_tab
        for child in tab.winfo_children():
            child.destroy()

        container = ctk.CTkScrollableFrame(
            tab,
            fg_color=UI_SURFACE,
            corner_radius=12,
            border_width=1,
            border_color=UI_BORDER,
        )
        container.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)

        counts = self.db.get_learning_stage_counts()
        total_count = sum(counts.values())
        ctk.CTkLabel(
            container,
            text=f"전체 학습 항목 {total_count}개",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=12, pady=(12, 8), sticky="ew")

        for row_index, stage in enumerate(LEARNING_STAGES, start=1):
            count = counts.get(stage, 0)
            ratio = count / total_count if total_count else 0
            row_frame = ctk.CTkFrame(
                container,
                fg_color=UI_SURFACE,
                corner_radius=12,
                border_width=1,
                border_color=UI_BORDER,
            )
            row_frame.grid(row=row_index, column=0, padx=8, pady=6, sticky="ew")
            row_frame.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row_frame,
                text=stage,
                width=120,
                anchor="w",
                font=ctk.CTkFont(size=14, weight="bold"),
            ).grid(row=0, column=0, padx=12, pady=12, sticky="w")

            progress = ctk.CTkProgressBar(row_frame)
            progress.grid(row=0, column=1, padx=8, pady=12, sticky="ew")
            progress.set(ratio)

            ctk.CTkLabel(
                row_frame,
                text=f"{count}개 / {ratio * 100:.0f}%",
                width=90,
                anchor="e",
            ).grid(row=0, column=2, padx=8, pady=12, sticky="e")

            ctk.CTkButton(
                row_frame,
                text="목록 보기",
                width=86,
                command=lambda selected_stage=stage: self.apply_learning_stage_filter(
                    selected_stage
                ),
            ).grid(row=0, column=3, padx=(0, 12), pady=12, sticky="e")

        stats = self.db.get_monthly_creation_stats(months=12)
        max_count = max([stat["count"] for stat in stats], default=0)
        monthly_title_row = len(LEARNING_STAGES) + 2

        ctk.CTkLabel(
            container,
            text="최근 12개월 작성량",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=monthly_title_row, column=0, padx=12, pady=(22, 8), sticky="ew")

        for offset, stat in enumerate(stats, start=monthly_title_row + 1):
            ratio = stat["count"] / max_count if max_count else 0
            row_frame = ctk.CTkFrame(container, fg_color="transparent")
            row_frame.grid(row=offset, column=0, padx=8, pady=3, sticky="ew")
            row_frame.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row_frame,
                text=stat["month"],
                width=82,
                anchor="w",
            ).grid(row=0, column=0, padx=(4, 8), pady=4, sticky="w")

            progress = ctk.CTkProgressBar(row_frame)
            progress.grid(row=0, column=1, padx=8, pady=4, sticky="ew")
            progress.set(ratio)

            ctk.CTkLabel(
                row_frame,
                text=f"{stat['count']}개",
                width=54,
                anchor="e",
            ).grid(row=0, column=2, padx=(8, 4), pady=4, sticky="e")

    def render_review_candidates_tab(self) -> None:
        tab = self.learning_review_tab
        for child in tab.winfo_children():
            child.destroy()

        list_frame = ctk.CTkScrollableFrame(
            tab,
            fg_color=UI_SURFACE,
            corner_radius=12,
            border_width=1,
            border_color=UI_BORDER,
        )
        list_frame.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        list_frame.grid_columnconfigure(0, weight=1)

        review_items = self.db.get_review_candidates(days=30, limit=30)
        ctk.CTkLabel(
            list_frame,
            text="30일 이상 열어보지 않은 복습 후보",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=12, pady=(12, 8), sticky="ew")

        if not review_items:
            ctk.CTkLabel(
                list_frame,
                text="복습 후보가 없습니다.",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).grid(row=1, column=0, padx=12, pady=16, sticky="ew")
            return

        for row_index, item in enumerate(review_items, start=1):
            row_frame = ctk.CTkFrame(
                list_frame,
                fg_color=UI_SURFACE,
                corner_radius=14,
                border_width=1,
                border_color=UI_BORDER,
            )
            row_frame.grid(row=row_index, column=0, padx=8, pady=6, sticky="ew")
            row_frame.grid_columnconfigure(0, weight=1)

            title = item.get("title") or "제목 없음"
            category = item.get("category_name") or "카테고리"
            subcategory = item.get("subcategory") or "기본"
            stage = item.get("learning_stage") or LEARNING_STAGES[0]
            reason = item.get("review_reason") or ""
            reference = item.get("review_reference_at") or ""

            ctk.CTkLabel(
                row_frame,
                text=f"{category} > {subcategory}",
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
            ).grid(row=0, column=0, padx=12, pady=(10, 2), sticky="ew")

            ctk.CTkLabel(
                row_frame,
                text=f"{title}\n{stage} | {reason} | 기준일: {reference}",
                anchor="w",
                justify="left",
            ).grid(row=1, column=0, padx=12, pady=(0, 10), sticky="ew")

            ctk.CTkButton(
                row_frame,
                text="열기",
                width=72,
                command=lambda selected=item: self.open_dashboard_item(selected),
            ).grid(row=0, column=1, rowspan=2, padx=(6, 12), pady=10)

    def render_completion_history_tab(self) -> None:
        tab = self.learning_completion_tab
        for child in tab.winfo_children():
            child.destroy()

        list_frame = ctk.CTkScrollableFrame(
            tab,
            fg_color=UI_SURFACE,
            corner_radius=12,
            border_width=1,
            border_color=UI_BORDER,
        )
        list_frame.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        list_frame.grid_columnconfigure(0, weight=1)

        history_items = self.db.get_completion_history(limit=50)
        ctk.CTkLabel(
            list_frame,
            text="체화 완료 전환 기록",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=12, pady=(12, 8), sticky="ew")

        if not history_items:
            ctk.CTkLabel(
                list_frame,
                text="아직 체화 완료로 전환된 기록이 없습니다.",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).grid(row=1, column=0, padx=12, pady=16, sticky="ew")
            return

        for row_index, history in enumerate(history_items, start=1):
            row_frame = ctk.CTkFrame(
                list_frame,
                fg_color=UI_SURFACE,
                corner_radius=14,
                border_width=1,
                border_color=UI_BORDER,
            )
            row_frame.grid(row=row_index, column=0, padx=8, pady=6, sticky="ew")
            row_frame.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row_frame,
                text=f"{history['category_name']} | {history['changed_at']}",
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
            ).grid(row=0, column=0, padx=12, pady=(10, 2), sticky="ew")

            ctk.CTkLabel(
                row_frame,
                text=(
                    f"{history['item_title']}\n"
                    f"{history['old_stage']} -> {history['new_stage']}"
                ),
                anchor="w",
                justify="left",
            ).grid(row=1, column=0, padx=12, pady=(0, 10), sticky="ew")

            ctk.CTkButton(
                row_frame,
                text="열기",
                width=72,
                command=lambda selected=history: self.open_dashboard_item(
                    {
                        "kind": selected["item_kind"],
                        "id": int(selected["item_id"]),
                    }
                ),
            ).grid(row=0, column=1, rowspan=2, padx=(6, 12), pady=10)

    def apply_learning_stage_filter(self, stage: str) -> None:
        self.stage_filter_var.set(stage)
        if hasattr(self, "stage_filter_control"):
            self.stage_filter_control.set(stage)
        self.refresh_results()

    def open_dashboard_item(self, item: dict) -> None:
        self.show_item(
            {
                "kind": item["kind"],
                "id": int(item["id"]),
            }
        )
        self.populate_learning_dashboard()

    def refresh_learning_dashboard_if_open(self) -> None:
        dashboard_window = getattr(self, "learning_dashboard_window", None)
        if dashboard_window is not None and dashboard_window.winfo_exists():
            self.populate_learning_dashboard()
            self.apply_tailwind_widget_styles(dashboard_window)

    def open_category_manager(self) -> None:
        category_window = getattr(self, "category_manager_window", None)
        if category_window is not None and category_window.winfo_exists():
            self.refresh_category_manager_if_open()
            self.bring_popup_to_front(category_window)
            return

        self.category_manager_window = ctk.CTkToplevel(self)
        self.category_manager_window.title("카테고리 관리")
        self.category_manager_window.geometry("760x620")
        self.category_manager_window.minsize(620, 460)
        self.style_popup_window(self.category_manager_window)
        self.category_manager_window.grid_columnconfigure(0, weight=1)
        self.category_manager_window.grid_rowconfigure(1, weight=1)

        top_row = ctk.CTkFrame(self.category_manager_window, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=24, pady=(22, 12), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row,
            text="카테고리 관리",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=UI_TEXT,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top_row,
            text="새로고침",
            width=90,
            command=self.refresh_category_manager_if_open,
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        manager_tabs = ctk.CTkTabview(
            self.category_manager_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
            segmented_button_fg_color=UI_BG,
            segmented_button_selected_color=UI_PRIMARY,
            segmented_button_selected_hover_color=UI_PRIMARY_HOVER,
            segmented_button_unselected_color=UI_BG,
            segmented_button_unselected_hover_color=UI_NAV_HOVER,
            text_color=UI_TEXT,
        )
        manager_tabs.grid(row=1, column=0, padx=24, pady=(0, 24), sticky="nsew")
        manager_tabs.add("마스터")
        manager_tabs.add("하위 카테고리")
        self.category_manager_tabs = manager_tabs

        master_tab = manager_tabs.tab("마스터")
        master_tab.grid_columnconfigure(0, weight=1)
        master_tab.grid_rowconfigure(1, weight=1)

        master_input_row = ctk.CTkFrame(master_tab, fg_color="transparent")
        master_input_row.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        master_input_row.grid_columnconfigure(0, weight=1)

        self.new_master_category_var = StringVar()
        self.new_master_category_entry = ctk.CTkEntry(
            master_input_row,
            textvariable=self.new_master_category_var,
            placeholder_text="새 마스터 카테고리명 입력",
            height=36,
        )
        self.new_master_category_entry.grid(row=0, column=0, sticky="ew")
        self.new_master_category_entry.bind(
            "<Return>",
            lambda _event: self.add_master_category_from_manager(),
        )
        ctk.CTkButton(
            master_input_row,
            text="추가",
            width=82,
            command=self.add_master_category_from_manager,
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        self.master_category_list_frame = ctk.CTkScrollableFrame(
            master_tab,
            fg_color=UI_PANEL,
            corner_radius=14,
        )
        self.master_category_list_frame.grid(row=1, column=0, padx=8, pady=(0, 8), sticky="nsew")
        self.master_category_list_frame.grid_columnconfigure(0, weight=1)

        subcategory_tab = manager_tabs.tab("하위 카테고리")
        subcategory_tab.grid_columnconfigure(0, weight=1)
        subcategory_tab.grid_rowconfigure(2, weight=1)

        selector_row = ctk.CTkFrame(subcategory_tab, fg_color="transparent")
        selector_row.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        selector_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(selector_row, text="마스터").grid(row=0, column=0, padx=(0, 8), sticky="w")
        self.subcategory_master_var = StringVar()
        self.subcategory_master_menu = ctk.CTkOptionMenu(
            selector_row,
            values=[],
            variable=self.subcategory_master_var,
            command=lambda _value: self.populate_subcategory_manager_list(),
            width=220,
        )
        self.subcategory_master_menu.grid(row=0, column=1, sticky="w")

        subcategory_input_row = ctk.CTkFrame(subcategory_tab, fg_color="transparent")
        subcategory_input_row.grid(row=1, column=0, padx=8, pady=(0, 8), sticky="ew")
        subcategory_input_row.grid_columnconfigure(0, weight=1)

        self.new_subcategory_var = StringVar()
        self.new_subcategory_entry = ctk.CTkEntry(
            subcategory_input_row,
            textvariable=self.new_subcategory_var,
            placeholder_text="새 하위 카테고리명 입력",
            height=36,
        )
        self.new_subcategory_entry.grid(row=0, column=0, sticky="ew")
        self.new_subcategory_entry.bind(
            "<Return>",
            lambda _event: self.add_subcategory_from_manager(),
        )
        ctk.CTkButton(
            subcategory_input_row,
            text="추가",
            width=82,
            command=self.add_subcategory_from_manager,
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        self.subcategory_manager_list_frame = ctk.CTkScrollableFrame(
            subcategory_tab,
            fg_color=UI_PANEL,
            corner_radius=14,
        )
        self.subcategory_manager_list_frame.grid(
            row=2,
            column=0,
            padx=8,
            pady=(0, 8),
            sticky="nsew",
        )
        self.subcategory_manager_list_frame.grid_columnconfigure(0, weight=1)

        self.refresh_category_manager_if_open()
        self.new_master_category_entry.focus()
        self.bring_popup_to_front(self.category_manager_window)

    def populate_master_category_list(self) -> None:
        list_frame = getattr(self, "master_category_list_frame", None)
        if list_frame is None:
            return

        for child in list_frame.winfo_children():
            child.destroy()

        category_rows = self.db.get_main_category_overview()
        if not category_rows:
            ctk.CTkLabel(
                list_frame,
                text="등록된 마스터 카테고리가 없습니다.",
                text_color=UI_SUBTLE_TEXT,
            ).grid(row=0, column=0, padx=12, pady=18, sticky="w")
            return

        for row_index, category_row in enumerate(category_rows):
            category_id = int(category_row["id"])
            category_name = category_row["name"]
            category_kind = category_row["category_kind"]
            item_count = int(category_row["item_count"] or 0)
            subcategory_count = int(category_row["subcategory_count"] or 0)
            is_system_category = category_kind in SYSTEM_CATEGORY_KINDS

            row_frame = ctk.CTkFrame(
                list_frame,
                fg_color=UI_SURFACE,
                corner_radius=14,
                border_width=1,
                border_color=UI_BORDER,
            )
            row_frame.grid(row=row_index, column=0, padx=6, pady=6, sticky="ew")
            row_frame.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row_frame,
                text=category_name,
                font=ctk.CTkFont(size=15, weight="bold"),
                text_color=UI_TEXT,
                anchor="w",
            ).grid(row=0, column=0, padx=(12, 8), pady=10, sticky="ew")

            fixed_text = "기본" if is_system_category else "사용자"
            ctk.CTkLabel(
                row_frame,
                text=f"{fixed_text} | 항목 {item_count}개 | 하위 {subcategory_count}개",
                anchor="w",
                text_color=UI_SUBTLE_TEXT,
            ).grid(row=0, column=1, padx=8, pady=10, sticky="w")

            ctk.CTkButton(
                row_frame,
                text="이름 변경",
                width=86,
                fg_color=UI_SECONDARY,
                hover_color=UI_SECONDARY_HOVER,
                command=lambda category=category_id, name=category_name: (
                    self.rename_master_category_from_manager(category, name)
                ),
            ).grid(row=0, column=2, padx=6, pady=10)

            delete_state = "normal" if (not is_system_category and item_count == 0) else "disabled"
            delete_color = UI_DANGER if delete_state == "normal" else UI_MUTED
            ctk.CTkButton(
                row_frame,
                text="삭제",
                width=62,
                state=delete_state,
                fg_color=delete_color,
                hover_color=UI_DANGER_HOVER if delete_state == "normal" else UI_MUTED_HOVER,
                command=lambda category=category_id, name=category_name: (
                    self.delete_master_category_from_manager(category, name)
                ),
            ).grid(row=0, column=3, padx=(0, 10), pady=10)

    def populate_subcategory_master_menu(self) -> None:
        menu = getattr(self, "subcategory_master_menu", None)
        selected_var = getattr(self, "subcategory_master_var", None)
        if menu is None or selected_var is None:
            return

        category_names = [category["name"] for category in self.main_categories]
        menu.configure(values=category_names)
        if category_names and selected_var.get() not in category_names:
            selected_var.set(category_names[0])

    def get_selected_manager_category(self) -> dict | None:
        selected_name = getattr(self, "subcategory_master_var", StringVar()).get()
        for category in self.main_categories:
            if category["name"] == selected_name:
                return category
        return self.main_categories[0] if self.main_categories else None

    def populate_subcategory_manager_list(self) -> None:
        list_frame = getattr(self, "subcategory_manager_list_frame", None)
        if list_frame is None:
            return

        for child in list_frame.winfo_children():
            child.destroy()

        category = self.get_selected_manager_category()
        if category is None:
            ctk.CTkLabel(
                list_frame,
                text="마스터 카테고리를 먼저 선택해 주세요.",
                text_color=UI_SUBTLE_TEXT,
            ).grid(row=0, column=0, padx=12, pady=18, sticky="w")
            return

        subcategory_rows = self.db.get_subcategory_overview_for_main_category(int(category["id"]))
        if not subcategory_rows:
            ctk.CTkLabel(
                list_frame,
                text="등록된 하위 카테고리가 없습니다.",
                text_color=UI_SUBTLE_TEXT,
            ).grid(row=0, column=0, padx=12, pady=18, sticky="w")
            return

        for row_index, subcategory_row in enumerate(subcategory_rows):
            subcategory_id = int(subcategory_row["id"])
            subcategory_name = subcategory_row["name"]
            item_count = int(subcategory_row["item_count"] or 0)

            row_frame = ctk.CTkFrame(
                list_frame,
                fg_color=UI_SURFACE,
                corner_radius=14,
                border_width=1,
                border_color=UI_BORDER,
            )
            row_frame.grid(row=row_index, column=0, padx=6, pady=6, sticky="ew")
            row_frame.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row_frame,
                text=subcategory_name,
                font=ctk.CTkFont(size=15, weight="bold"),
                text_color=UI_TEXT,
                anchor="w",
            ).grid(row=0, column=0, padx=(12, 8), pady=10, sticky="ew")

            ctk.CTkLabel(
                row_frame,
                text=f"항목 {item_count}개",
                anchor="w",
                text_color=UI_SUBTLE_TEXT,
            ).grid(row=0, column=1, padx=8, pady=10, sticky="w")

            ctk.CTkButton(
                row_frame,
                text="이름 변경",
                width=86,
                fg_color=UI_SECONDARY,
                hover_color=UI_SECONDARY_HOVER,
                command=lambda subcategory=subcategory_id, name=subcategory_name: (
                    self.rename_subcategory_from_manager(subcategory, name)
                ),
            ).grid(row=0, column=2, padx=6, pady=10)

            delete_state = "normal" if item_count == 0 else "disabled"
            delete_color = UI_DANGER if delete_state == "normal" else UI_MUTED
            ctk.CTkButton(
                row_frame,
                text="삭제",
                width=62,
                state=delete_state,
                fg_color=delete_color,
                hover_color=UI_DANGER_HOVER if delete_state == "normal" else UI_MUTED_HOVER,
                command=lambda subcategory=subcategory_id, name=subcategory_name: (
                    self.delete_subcategory_from_manager(subcategory, name)
                ),
            ).grid(row=0, column=3, padx=(0, 10), pady=10)

    def add_master_category_from_manager(self) -> None:
        category_var = getattr(self, "new_master_category_var", None)
        if category_var is None:
            return

        try:
            added_category = self.db.add_main_category(category_var.get())
            category_var.set("")
            self.refresh_after_category_change(rebuild_tabs=True)
            self.subcategory_master_var.set(added_category["name"])
            self.populate_subcategory_manager_list()
            messagebox.showinfo("추가 완료", f"{added_category['name']} 마스터 카테고리를 추가했습니다.")
        except Exception as exc:
            messagebox.showerror("추가 실패", str(exc))

    def rename_master_category_from_manager(self, category_id: int, old_name: str) -> None:
        dialog = ctk.CTkInputDialog(
            text=f"새 마스터 카테고리 이름을 입력하세요.\n현재 이름: {old_name}",
            title="마스터 카테고리 이름 변경",
        )
        new_name = dialog.get_input()
        if new_name is None:
            return

        try:
            updated_name = self.db.rename_main_category(category_id, new_name)
            self.refresh_after_category_change(rebuild_tabs=True)
            self.subcategory_master_var.set(updated_name)
            self.populate_subcategory_manager_list()
            messagebox.showinfo(
                "변경 완료",
                f"{old_name} 마스터 카테고리를 {updated_name}(으)로 변경했습니다.",
            )
        except Exception as exc:
            messagebox.showerror("변경 실패", str(exc))

    def delete_master_category_from_manager(self, category_id: int, category_name: str) -> None:
        confirmed = messagebox.askyesno(
            "마스터 카테고리 삭제",
            (
                f"{category_name} 마스터 카테고리를 삭제할까요?\n"
                "기본 마스터 카테고리와 저장된 항목이 있는 카테고리는 삭제할 수 없습니다."
            ),
        )
        if not confirmed:
            return

        try:
            deleted_name = self.db.delete_main_category(category_id)
            self.refresh_after_category_change(rebuild_tabs=True)
            messagebox.showinfo("삭제 완료", f"{deleted_name} 마스터 카테고리를 삭제했습니다.")
        except Exception as exc:
            messagebox.showerror("삭제 실패", str(exc))

    def add_subcategory_from_manager(self) -> None:
        category = self.get_selected_manager_category()
        category_var = getattr(self, "new_subcategory_var", None)
        if category is None or category_var is None:
            return

        try:
            added_name = self.db.add_subcategory_for_main_category(
                int(category["id"]),
                category_var.get(),
            )
            category_var.set("")
            self.refresh_after_category_change(rebuild_tabs=True)
            self.subcategory_master_var.set(category["name"])
            self.populate_subcategory_manager_list()
            messagebox.showinfo("추가 완료", f"{added_name} 하위 카테고리를 추가했습니다.")
        except Exception as exc:
            messagebox.showerror("추가 실패", str(exc))

    def rename_subcategory_from_manager(self, subcategory_id: int, old_name: str) -> None:
        category = self.get_selected_manager_category()
        if category is None:
            return

        dialog = ctk.CTkInputDialog(
            text=f"새 하위 카테고리 이름을 입력하세요.\n현재 이름: {old_name}",
            title="하위 카테고리 이름 변경",
        )
        new_name = dialog.get_input()
        if new_name is None:
            return

        try:
            updated_name = self.db.rename_subcategory_for_main_category(
                int(category["id"]),
                subcategory_id,
                new_name,
            )
            self.refresh_after_category_change(rebuild_tabs=True)
            self.subcategory_master_var.set(category["name"])
            self.populate_subcategory_manager_list()
            messagebox.showinfo(
                "변경 완료",
                f"{old_name} 하위 카테고리를 {updated_name}(으)로 변경했습니다.",
            )
        except Exception as exc:
            messagebox.showerror("변경 실패", str(exc))

    def delete_subcategory_from_manager(self, subcategory_id: int, subcategory_name: str) -> None:
        category = self.get_selected_manager_category()
        if category is None:
            return

        confirmed = messagebox.askyesno(
            "하위 카테고리 삭제",
            (
                f"{category['name']} > {subcategory_name} 하위 카테고리를 삭제할까요?\n"
                "저장된 항목이 있는 하위 카테고리는 삭제할 수 없습니다."
            ),
        )
        if not confirmed:
            return

        try:
            deleted_name = self.db.delete_subcategory_for_main_category(
                int(category["id"]),
                subcategory_id,
            )
            self.refresh_after_category_change(rebuild_tabs=True)
            self.subcategory_master_var.set(category["name"])
            self.populate_subcategory_manager_list()
            messagebox.showinfo("삭제 완료", f"{deleted_name} 하위 카테고리를 삭제했습니다.")
        except Exception as exc:
            messagebox.showerror("삭제 실패", str(exc))

    def refresh_after_category_change(self, rebuild_tabs: bool = False) -> None:
        self.db.mark_search_index_dirty()
        self.sync_main_categories()
        self.sync_clinical_subcategories()
        for category in self.main_categories:
            if category["kind"] != "clinical":
                self.sync_knowledge_subcategories(category["kind"])
        if rebuild_tabs and hasattr(self, "input_tabs"):
            self.rebuild_input_tabs()
        self.refresh_results()
        self.refresh_category_manager_if_open()
        if self.selected_item:
            self.show_item(self.selected_item)
        self.refresh_learning_dashboard_if_open()

    def refresh_category_manager_if_open(self) -> None:
        category_window = getattr(self, "category_manager_window", None)
        if category_window is None or not category_window.winfo_exists():
            return
        self.sync_main_categories()
        self.populate_master_category_list()
        self.populate_subcategory_master_menu()
        self.populate_subcategory_manager_list()
        self.apply_tailwind_widget_styles(category_window)

    def open_tag_manager(self) -> None:
        tag_window = getattr(self, "tag_manager_window", None)
        if tag_window is not None and tag_window.winfo_exists():
            self.populate_tag_manager_list()
            self.bring_popup_to_front(tag_window)
            return

        self.tag_manager_window = ctk.CTkToplevel(self)
        self.tag_manager_window.title("태그 관리")
        self.tag_manager_window.geometry("720x560")
        self.tag_manager_window.minsize(560, 420)
        self.style_popup_window(self.tag_manager_window)
        self.tag_manager_window.grid_columnconfigure(0, weight=1)
        self.tag_manager_window.grid_rowconfigure(1, weight=1)

        top_row = ctk.CTkFrame(self.tag_manager_window, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=24, pady=(22, 12), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row,
            text="태그 관리",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top_row,
            text="새로고침",
            width=90,
            command=self.populate_tag_manager_list,
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        self.tag_manager_list_frame = ctk.CTkScrollableFrame(
            self.tag_manager_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        self.tag_manager_list_frame.grid(row=1, column=0, padx=24, pady=(0, 24), sticky="nsew")
        self.tag_manager_list_frame.grid_columnconfigure(0, weight=1)

        self.populate_tag_manager_list()
        self.bring_popup_to_front(self.tag_manager_window)

    def populate_tag_manager_list(self) -> None:
        list_frame = getattr(self, "tag_manager_list_frame", None)
        if list_frame is None:
            return

        for child in list_frame.winfo_children():
            child.destroy()

        tag_rows = self.db.get_tag_overview()
        if not tag_rows:
            ctk.CTkLabel(
                list_frame,
                text="아직 등록된 태그가 없습니다.",
                text_color=UI_SUBTLE_TEXT,
            ).grid(row=0, column=0, padx=12, pady=18, sticky="w")
            return

        for row_index, tag_row in enumerate(tag_rows):
            tag_id = int(tag_row["id"])
            tag_name = tag_row["name"]
            total_count = int(tag_row["total_count"] or 0)
            clinical_count = int(tag_row["clinical_count"] or 0)
            disease_count = int(tag_row["disease_count"] or 0)
            management_count = int(tag_row["management_count"] or 0)
            custom_count = int(tag_row["custom_count"] or 0)

            row_frame = ctk.CTkFrame(
                list_frame,
                fg_color=UI_SURFACE,
                corner_radius=12,
                border_width=1,
                border_color=UI_BORDER,
            )
            row_frame.grid(row=row_index, column=0, padx=6, pady=6, sticky="ew")
            row_frame.grid_columnconfigure(1, weight=1)

            ctk.CTkButton(
                row_frame,
                text=f"#{tag_name}",
                width=150,
                anchor="w",
                command=lambda name=tag_name: self.set_tag_filter(name),
            ).grid(row=0, column=0, padx=(10, 8), pady=10, sticky="w")

            ctk.CTkLabel(
                row_frame,
                text=(
                    f"전체 {total_count}  |  "
                    f"임상 {clinical_count}  "
                    f"전신 {disease_count}  "
                    f"경영 {management_count}  "
                    f"기타 {custom_count}"
                ),
                anchor="w",
            ).grid(row=0, column=1, padx=8, pady=10, sticky="ew")

            ctk.CTkButton(
                row_frame,
                text="이름 변경",
                width=86,
                fg_color=UI_SECONDARY,
                hover_color=UI_SECONDARY_HOVER,
                command=lambda tag=tag_id, name=tag_name: self.rename_tag_from_manager(tag, name),
            ).grid(row=0, column=2, padx=6, pady=10)

            ctk.CTkButton(
                row_frame,
                text="삭제",
                width=62,
                fg_color=UI_DANGER,
                hover_color=UI_DANGER_HOVER,
                command=lambda tag=tag_id, name=tag_name: self.delete_tag_from_manager(tag, name),
            ).grid(row=0, column=3, padx=(0, 10), pady=10)

    def set_tag_filter(self, tag_name: str) -> None:
        self.active_tag_filter = tag_name
        self.filter_tag_var.set(tag_name)
        self.tag_filter_status_var.set(f"태그 필터: #{tag_name}")
        self.clear_tag_filter_button.configure(state="normal")
        self.refresh_results()

    def clear_tag_filter(self) -> None:
        self.active_tag_filter = None
        self.filter_tag_var.set("")
        self.tag_filter_status_var.set("태그 필터: 없음")
        if hasattr(self, "clear_tag_filter_button"):
            self.clear_tag_filter_button.configure(state="disabled")
        self.refresh_results()

    def rename_tag_from_manager(self, tag_id: int, old_name: str) -> None:
        dialog = ctk.CTkInputDialog(
            text=f"새 태그 이름을 입력하세요.\n현재 이름: {old_name}",
            title="태그 이름 변경",
        )
        new_name = dialog.get_input()
        if new_name is None:
            return

        try:
            updated_name = self.db.rename_tag(tag_id, new_name)
            if self.active_tag_filter and self.active_tag_filter.casefold() == old_name.casefold():
                self.set_tag_filter(updated_name)
            else:
                self.refresh_results()
            self.populate_tag_manager_list()
            messagebox.showinfo("변경 완료", f"태그 이름을 #{updated_name}(으)로 변경했습니다.")
        except Exception as exc:
            messagebox.showerror("변경 실패", str(exc))

    def delete_tag_from_manager(self, tag_id: int, tag_name: str) -> None:
        confirmed = messagebox.askyesno(
            "태그 삭제",
            (
                f"#{tag_name} 태그를 모든 항목에서 제거할까요?\n"
                "항목 자체는 삭제되지 않습니다."
            ),
        )
        if not confirmed:
            return

        try:
            self.db.delete_tag(tag_id)
            if self.active_tag_filter and self.active_tag_filter.casefold() == tag_name.casefold():
                self.clear_tag_filter()
            else:
                self.refresh_results()
            self.populate_tag_manager_list()
            messagebox.showinfo("삭제 완료", f"#{tag_name} 태그를 삭제했습니다.")
        except Exception as exc:
            messagebox.showerror("삭제 실패", str(exc))

    def refresh_tag_manager_if_open(self) -> None:
        tag_window = getattr(self, "tag_manager_window", None)
        if tag_window is not None and tag_window.winfo_exists():
            self.populate_tag_manager_list()
            self.apply_tailwind_widget_styles(tag_window)

    def get_detail_item_key(self, item: dict | None = None) -> str | None:
        target = item or self.selected_item
        if not target:
            return None
        return f"{target['kind']}:{int(target['id'])}"

    def remember_detail_scroll_position(self) -> None:
        detail_key = self.get_detail_item_key()
        if not detail_key or not hasattr(self, "detail_text"):
            return
        try:
            self.detail_scroll_positions[detail_key] = float(self.detail_text.yview()[0])
        except Exception:
            try:
                self.detail_scroll_positions[detail_key] = float(
                    self.detail_text._textbox.yview()[0]
                )
            except Exception:
                pass

    def restore_detail_scroll_position(self, detail_key: str | None) -> None:
        if not detail_key or detail_key not in self.detail_scroll_positions:
            return
        position = self.detail_scroll_positions[detail_key]
        try:
            self.detail_text.yview_moveto(position)
        except Exception:
            try:
                self.detail_text._textbox.yview_moveto(position)
            except Exception:
                pass

    def rerender_selected_detail(self) -> None:
        if not self.selected_item:
            return
        self.remember_detail_scroll_position()
        self.show_item(
            {
                "kind": self.selected_item["kind"],
                "id": self.selected_item["id"],
            },
            record_view=False,
        )

    def change_detail_image_size(self) -> None:
        self.rerender_selected_detail()

    def render_detail_metadata(self, full_item: dict) -> None:
        for child in self.detail_meta_frame.winfo_children():
            child.destroy()

        tags = ", ".join(full_item["tags"]) if full_item.get("tags") else "없음"
        title = full_item.get("title") or "제목 없음"
        meta_items = [
            ("카테고리", full_item.get("category_name") or full_item.get("kind") or "-"),
            ("하위", full_item.get("subcategory") or "-"),
            ("학습 단계", full_item.get("learning_stage") or LEARNING_STAGES[0]),
            ("작성", full_item.get("created_at") or "-"),
            ("수정", full_item.get("updated_at") or "-"),
        ]
        for column, (label, value) in enumerate(meta_items):
            cell = ctk.CTkFrame(self.detail_meta_frame, fg_color="transparent")
            cell.grid(row=0, column=column, padx=12, pady=(10, 6), sticky="ew")
            ctk.CTkLabel(
                cell,
                text=label,
                text_color=UI_SUBTLE_TEXT,
                font=ctk.CTkFont(size=11),
                anchor="w",
            ).pack(fill="x")
            ctk.CTkLabel(
                cell,
                text=ArchiveDatabase.shorten(str(value), 30),
                text_color=UI_TEXT,
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
            ).pack(fill="x", pady=(2, 0))

        ctk.CTkLabel(
            self.detail_meta_frame,
            text=f"태그: {tags}",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=1, column=0, columnspan=5, padx=12, pady=(0, 10), sticky="ew")
        self.detail_title.configure(text=title)

    def show_item(self, item: dict, record_view: bool = True) -> None:
        self.remember_detail_scroll_position()
        full_item = self.db.get_item(item["kind"], item["id"])
        if full_item is None:
            messagebox.showwarning("항목 없음", "선택한 항목을 찾을 수 없습니다.")
            self.refresh_results()
            return

        if not self.show_detail_area():
            return
        if record_view:
            self.db.record_item_view(item["kind"], int(item["id"]))
        self.selected_item = {
            "kind": item["kind"],
            "id": item["id"],
            "is_favorite": bool(full_item.get("is_favorite")),
        }
        self.current_detail_full_item = full_item
        detail_key = self.get_detail_item_key(self.selected_item)
        self.favorite_button.configure(
            state="normal",
            text="중요 해제" if full_item.get("is_favorite") else "중요",
        )
        self.edit_button.configure(state="normal")
        self.delete_button.configure(state="normal")
        self.export_pdf_button.configure(state="normal")
        self.print_button.configure(state="normal")
        self.detail_text.configure(state="normal")
        self.detail_text.delete("1.0", "end")
        self.render_detail_metadata(full_item)

        if full_item["kind"] == "clinical":
            self.attach_button.configure(state="normal")
            self.render_clinical_detail_text(full_item)
            self.render_attachments(full_item["attachments"])
        else:
            self.attach_button.configure(state="normal")
            self.detail_text.insert(
                "1.0",
                (
                    "[내용]\n"
                    f"{full_item['content'] or '내용 없음'}"
                ),
            )
            self.render_attachments(full_item["attachments"])

        self.apply_detail_search_highlight(self.search_var.get())
        self.detail_text.configure(state="disabled")
        self.refresh_results()
        self.refresh_learning_dashboard_if_open()
        self.after_idle(lambda key=detail_key: self.restore_detail_scroll_position(key))

    def render_clinical_detail_text(self, full_item: dict) -> None:
        self.inline_detail_images.clear()
        inline_attachments = {
            attachment["inline_token"]: attachment
            for attachment in full_item["attachments"]
            if attachment.get("file_category") == "inline_image"
            and attachment.get("inline_token")
        }

        for section_key, title, field_name in DETAIL_CLINICAL_SECTIONS:
            self.detail_text.insert("end", f"[{title}]\n")
            content = full_item.get(field_name) or "내용 없음"
            self.insert_text_with_inline_images(content, inline_attachments)
            self.detail_text.insert("end", "\n\n")

    def apply_detail_search_highlight(self, keyword: str) -> None:
        terms = ArchiveDatabase.get_search_terms(keyword)
        if not terms:
            return

        try:
            self.detail_text.tag_config(
                "search_highlight",
                background="#fff2a8",
                foreground="#111111",
            )
            self.detail_text.tag_remove("search_highlight", "1.0", "end")
            for term in terms:
                start_index = "1.0"
                while True:
                    match_index = self.detail_text.search(
                        term,
                        start_index,
                        nocase=True,
                        stopindex="end",
                    )
                    if not match_index:
                        break
                    end_index = f"{match_index}+{len(term)}c"
                    self.detail_text.tag_add("search_highlight", match_index, end_index)
                    start_index = end_index
        except Exception:
            return

    def insert_text_with_inline_images(self, text: str, inline_attachments: dict) -> None:
        pattern = re.compile(r"\[\[image:([a-fA-F0-9]+)\]\]")
        inline_image_attachments = [
            attachment
            for attachment in inline_attachments.values()
            if self.is_image_file(Path(attachment["file_path"]))
        ]
        cursor = 0
        for match in pattern.finditer(text or ""):
            self.detail_text.insert("end", text[cursor:match.start()])
            token = match.group(1)
            attachment = inline_attachments.get(token)
            if attachment:
                self.insert_inline_image_into_detail(
                    Path(attachment["file_path"]),
                    attachment,
                    inline_image_attachments,
                )
            else:
                self.detail_text.insert("end", f"[이미지 없음: {token}]")
            cursor = match.end()
        self.detail_text.insert("end", (text or "")[cursor:])

    def get_detail_inline_image_size(self) -> tuple[int, int]:
        return DETAIL_INLINE_IMAGE_SIZES.get(
            self.detail_image_size_var.get(),
            DETAIL_INLINE_IMAGE_SIZES["보통"],
        )

    def insert_inline_image_into_detail(
        self,
        image_path: Path,
        attachment: dict | None = None,
        image_attachments: list[dict] | None = None,
    ) -> None:
        if not image_path.exists() or not self.is_image_file(image_path):
            self.detail_text.insert("end", "[이미지 파일 없음]")
            return

        try:
            with Image.open(image_path) as image:
                image.thumbnail(self.get_detail_inline_image_size(), Image.Resampling.LANCZOS)
                preview = image.copy()
            photo = ImageTk.PhotoImage(preview)
            selected_attachment = attachment or {
                "file_path": str(image_path),
                "original_filename": image_path.name,
                "file_category": "inline_image",
                "caption": "",
                "markup_path": None,
                "rotation": 0,
            }
            preview_group = list(image_attachments or [selected_attachment])
            if selected_attachment not in preview_group:
                preview_group.insert(0, selected_attachment)
            text_widget = self.detail_text._textbox
            image_label = Label(
                text_widget,
                image=photo,
                borderwidth=0,
                cursor="hand2",
                highlightthickness=0,
            )
            try:
                image_label.configure(background=text_widget.cget("background"))
            except Exception:
                pass
            image_label.bind(
                "<Button-1>",
                lambda _event, selected=selected_attachment, images=preview_group: (
                    self.open_image_preview(selected, list(images))
                ),
            )
            image_label.bind(
                "<Double-Button-1>",
                lambda _event, selected=selected_attachment, images=preview_group: (
                    self.open_image_preview(selected, list(images))
                ),
            )
            self.inline_detail_images.append((photo, image_label))
            original_name = selected_attachment.get("original_filename") or image_path.name
            self.detail_text.insert("end", f"\n[본문 이미지] {original_name}\n")
            text_widget.window_create("end", window=image_label)
            self.detail_text.insert("end", "\n")
        except Exception:
            self.detail_text.insert("end", "[이미지 표시 실패]")

    def render_attachments(self, attachments: list[dict], update_cache: bool = True) -> None:
        if update_cache:
            self.current_attachments = attachments

        for child in self.image_frame.winfo_children():
            child.destroy()
        self.thumbnail_images.clear()

        display_attachments = [
            attachment
            for attachment in attachments
            if attachment.get("file_category") != "inline_image"
        ]
        inline_attachment_count = sum(
            1
            for attachment in attachments
            if attachment.get("file_category") == "inline_image"
        )
        attachments = self.filter_attachments(display_attachments)
        summary = f"첨부 파일 {len(display_attachments)}개"
        if inline_attachment_count:
            summary += f" · 본문 이미지 {inline_attachment_count}개"
        if len(attachments) != len(display_attachments):
            summary += f" / 표시 {len(attachments)}개"
        self.attachment_summary_var.set(summary)

        if not self.image_frame.winfo_ismapped():
            return

        image_attachments = [
            attachment
            for attachment in attachments
            if self.is_image_file(self.get_attachment_display_path(attachment))
        ]

        try:
            self.image_frame.configure(height=30)
            self.image_frame.grid_propagate(False)
        except Exception:
            pass

        if not attachments:
            ctk.CTkLabel(
                self.image_frame,
                text="첨부 파일 없음",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
                height=22,
            ).grid(row=0, column=0, padx=8, pady=2, sticky="ew")
            self.apply_tailwind_widget_styles(self.image_frame)
            return

        visible_names: list[str] = []
        for attachment in attachments[:4]:
            path = self.get_attachment_display_path(attachment)
            original_name = attachment.get("original_filename") or path.name
            visible_names.append(ArchiveDatabase.shorten(original_name, 24))
        strip_text = f"{summary} | " + " · ".join(visible_names)
        if len(attachments) > 4:
            strip_text += f" 외 {len(attachments) - 4}개"

        first_attachment = attachments[0]
        first_path = self.get_attachment_display_path(first_attachment)
        first_is_image = first_path.exists() and self.is_image_file(first_path)
        if first_is_image:
            open_command = lambda selected=first_attachment, images=image_attachments: (
                self.open_image_preview(selected, images)
            )
            open_text = "보기"
        else:
            open_command = lambda selected=first_attachment: self.open_attachment_file(selected)
            open_text = "열기"

        strip_label = ctk.CTkLabel(
            self.image_frame,
            text=strip_text,
            text_color=UI_TEXT,
            anchor="w",
            height=22,
        )
        strip_label.grid(row=0, column=0, padx=(8, 6), pady=2, sticky="ew")
        strip_label.bind("<Double-Button-1>", lambda _event: open_command())

        ctk.CTkButton(
            self.image_frame,
            text=open_text,
            width=46,
            height=22,
            command=open_command,
        ).grid(row=0, column=1, padx=(0, 4), pady=2)
        ctk.CTkButton(
            self.image_frame,
            text="메모",
            width=46,
            height=22,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=lambda selected=first_attachment: self.edit_attachment_caption(selected),
        ).grid(row=0, column=2, padx=(0, 4), pady=2)
        ctk.CTkButton(
            self.image_frame,
            text="삭제",
            width=46,
            height=22,
            fg_color=UI_DANGER,
            hover_color=UI_DANGER_HOVER,
            command=lambda selected=first_attachment: self.delete_attachment_from_detail(selected),
        ).grid(row=0, column=3, padx=(0, 6), pady=2)
        self.apply_tailwind_widget_styles(self.image_frame)
        return

        for index, attachment in enumerate(attachments):
            path = self.get_attachment_display_path(attachment)
            card = ctk.CTkFrame(
                self.image_frame,
                fg_color=UI_SURFACE,
                corner_radius=8,
                border_width=1,
                border_color=UI_BORDER,
            )
            card.grid(row=index, column=0, padx=3, pady=1, sticky="ew")
            card.grid_columnconfigure(2, weight=1)

            if not path.exists():
                ctk.CTkLabel(
                    card,
                    text="파일 없음",
                    text_color=UI_DANGER,
                    width=58,
                    height=24,
                ).grid(row=0, column=0, padx=4, pady=2)
                ctk.CTkLabel(
                    card,
                    text=ArchiveDatabase.shorten(str(path), 78),
                    anchor="w",
                ).grid(row=0, column=1, columnspan=2, padx=(0, 4), pady=2, sticky="ew")
                continue

            original_name = attachment["original_filename"] or path.name
            is_image = self.is_image_file(path)
            try:
                if is_image:
                    with Image.open(path) as image:
                        image = self.apply_attachment_rotation_to_image(
                            image,
                            attachment,
                        )
                        image.thumbnail((30, 20), Image.Resampling.LANCZOS)
                        preview = image.copy()
                    thumbnail = ctk.CTkImage(
                        light_image=preview,
                        dark_image=preview,
                        size=preview.size,
                    )
                    self.thumbnail_images.append(thumbnail)
                    thumbnail_label = ctk.CTkLabel(
                        card,
                        image=thumbnail,
                        text="",
                        width=34,
                        height=24,
                    )
                    thumbnail_label.grid(row=0, column=0, padx=(4, 4), pady=2)
                    thumbnail_label.bind(
                        "<Button-1>",
                        lambda _event, selected=attachment, images=image_attachments: (
                            self.open_image_preview(selected, images)
                        ),
                    )
                else:
                    file_label = ctk.CTkLabel(
                        card,
                        text="FILE",
                        width=34,
                        height=24,
                        font=ctk.CTkFont(size=10, weight="bold"),
                    )
                    file_label.grid(row=0, column=0, padx=(4, 4), pady=2)
                    file_label.bind(
                        "<Double-Button-1>",
                        lambda _event, selected=attachment: self.open_attachment_file(selected),
                    )

                filename_label = ctk.CTkLabel(
                    card,
                    text=ArchiveDatabase.shorten(original_name, 34),
                    anchor="w",
                )
                filename_label.grid(row=0, column=1, padx=(0, 4), pady=2, sticky="w")
                filename_label.bind(
                    "<Double-Button-1>",
                    lambda _event, selected=attachment: self.open_attachment_file(selected),
                )

                caption = attachment.get("caption") or ""
                caption_label = ctk.CTkLabel(
                    card,
                    text=ArchiveDatabase.shorten(caption, 46) if caption else "메모 없음",
                    anchor="w",
                )
                if not caption:
                    caption_label.configure(text_color=UI_SUBTLE_TEXT)
                caption_label.grid(row=0, column=2, padx=(0, 4), pady=2, sticky="ew")

                button_row = ctk.CTkFrame(card, fg_color="transparent")
                button_row.grid(row=0, column=3, padx=(0, 4), pady=2, sticky="e")
                ctk.CTkButton(
                    button_row,
                    text="메모",
                    width=42,
                    height=22,
                    fg_color=UI_MUTED,
                    hover_color=UI_MUTED_HOVER,
                    command=lambda selected=attachment: self.edit_attachment_caption(selected),
                ).grid(row=0, column=0, padx=(0, 4))
                if is_image:
                    ctk.CTkButton(
                        button_row,
                        text="확대",
                        width=42,
                        height=22,
                        command=lambda selected=attachment, images=image_attachments: (
                            self.open_image_preview(selected, images)
                        ),
                    ).grid(row=0, column=1, padx=(0, 4))
                else:
                    ctk.CTkButton(
                        button_row,
                        text="열기",
                        width=42,
                        height=22,
                        command=lambda selected=attachment: self.open_attachment_file(selected),
                    ).grid(row=0, column=1, padx=(0, 4))
                ctk.CTkButton(
                    button_row,
                    text="삭제",
                    width=42,
                    height=22,
                    fg_color=UI_DANGER,
                    hover_color=UI_DANGER_HOVER,
                    command=lambda selected=attachment: self.delete_attachment_from_detail(selected),
                ).grid(row=0, column=2)
            except Exception as exc:
                ctk.CTkLabel(
                    card,
                    text="표시 실패",
                    text_color=UI_DANGER,
                    width=76,
                    height=46,
                ).grid(row=0, column=0, padx=8, pady=8)
                ctk.CTkLabel(
                    card,
                    text=ArchiveDatabase.shorten(str(exc), 78),
                    anchor="w",
                ).grid(row=0, column=1, padx=(0, 8), pady=8, sticky="ew")
        self.apply_tailwind_widget_styles(self.image_frame)

    def apply_attachment_filter(self) -> None:
        self.render_attachments(self.current_attachments, update_cache=False)

    def filter_attachments(self, attachments: list[dict]) -> list[dict]:
        selected_filter = self.attachment_filter_var.get() or ATTACHMENT_FILTERS[0]
        if selected_filter == "전체":
            return attachments

        filtered: list[dict] = []
        for attachment in attachments:
            path = self.get_attachment_display_path(attachment)
            category = self.get_attachment_filter_category(path)
            if category == selected_filter:
                filtered.append(attachment)
        return filtered

    def get_attachment_filter_category(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix in IMAGE_EXTENSIONS:
            return "이미지"
        if suffix in PDF_EXTENSIONS:
            return "PDF"
        if suffix in DOCUMENT_EXTENSIONS:
            return "문서"
        return "기타"

    def get_attachment_display_path(self, attachment: dict) -> Path:
        markup_path = attachment.get("markup_path")
        if markup_path and Path(markup_path).exists():
            return Path(markup_path)
        return Path(attachment["file_path"])

    @staticmethod
    def apply_attachment_rotation_to_image(image: Image.Image, attachment: dict) -> Image.Image:
        rotation = int(attachment.get("rotation") or 0) % 360
        if rotation:
            return image.rotate(-rotation, expand=True)
        return image

    def edit_attachment_caption(self, attachment: dict) -> None:
        original_name = attachment.get("original_filename") or Path(attachment["file_path"]).name
        dialog = ctk.CTkInputDialog(
            text=f"{original_name}\n메모 또는 캡션을 입력하세요.",
            title="첨부 메모",
        )
        new_caption = dialog.get_input()
        if new_caption is None:
            return

        try:
            self.db.update_attachment_caption(attachment, new_caption)
            if self.selected_item:
                self.show_item(self.selected_item)
            messagebox.showinfo("저장 완료", "첨부 메모를 저장했습니다.")
        except Exception as exc:
            messagebox.showerror("저장 실패", str(exc))

    def delete_attachment_from_detail(self, attachment: dict) -> None:
        if not self.selected_item:
            messagebox.showwarning("항목 선택", "첨부 파일이 속한 항목을 찾을 수 없습니다.")
            return

        original_name = attachment.get("original_filename") or Path(attachment["file_path"]).name
        confirmed = messagebox.askyesno(
            "첨부 파일 삭제",
            f"{original_name} 파일을 이 항목에서 삭제할까요?",
        )
        if not confirmed:
            return

        try:
            if attachment.get("source") == "case_images":
                file_paths = self.db.delete_case_image(int(attachment["id"]))
            else:
                file_paths = self.db.delete_item_attachment(int(attachment["id"]))

            deleted_files = self.delete_archived_files(file_paths)
            self.show_item(self.selected_item)
            message = "첨부 파일 기록이 삭제되었습니다."
            if deleted_files:
                message += "\n복사된 파일도 함께 삭제했습니다."
            messagebox.showinfo("삭제 완료", message)
        except Exception as exc:
            messagebox.showerror("삭제 실패", str(exc))

    @staticmethod
    def is_image_file(path: Path) -> bool:
        return path.suffix.lower() in IMAGE_EXTENSIONS

    def open_attachment_file(self, attachment: dict) -> None:
        file_path = self.get_attachment_display_path(attachment)
        if self.is_image_file(file_path):
            image_attachments = [
                item
                for item in self.filter_attachments(self.current_attachments)
                if item.get("file_category") != "inline_image"
                and self.is_image_file(self.get_attachment_display_path(item))
            ]
            self.open_image_preview(attachment, image_attachments)
            return

        if not file_path.exists():
            messagebox.showwarning("파일 없음", "첨부 파일을 찾을 수 없습니다.")
            return

        try:
            os.startfile(str(file_path))
        except Exception as exc:
            messagebox.showerror("파일 열기 실패", str(exc))

    def open_export_window(self) -> None:
        export_window = getattr(self, "export_window", None)
        if export_window is not None and export_window.winfo_exists():
            self.refresh_export_category_menu()
            self.bring_popup_to_front(export_window)
            return

        self.export_window = ctk.CTkToplevel(self)
        self.export_window.title("카테고리 내보내기")
        self.export_window.geometry("560x300")
        self.export_window.minsize(500, 260)
        self.style_popup_window(self.export_window)
        self.export_window.grid_columnconfigure(0, weight=1)

        self.export_category_var = StringVar(value=self.get_export_category_options()[0])

        frame = ctk.CTkFrame(
            self.export_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        frame.grid(row=0, column=0, padx=24, pady=24, sticky="nsew")
        frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            frame,
            text="카테고리 내보내기",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, columnspan=2, padx=16, pady=(16, 12), sticky="w")

        ctk.CTkLabel(frame, text="카테고리").grid(row=1, column=0, padx=16, pady=10, sticky="w")
        self.export_category_menu = ctk.CTkOptionMenu(
            frame,
            values=self.get_export_category_options(),
            variable=self.export_category_var,
            width=220,
        )
        self.export_category_menu.grid(row=1, column=1, padx=16, pady=10, sticky="ew")

        ctk.CTkLabel(
            frame,
            text="첨부 이미지가 있는 항목은 이미지까지 포함해 보고서를 생성합니다.",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=2, column=0, columnspan=2, padx=16, pady=(2, 14), sticky="ew")

        button_row = ctk.CTkFrame(frame, fg_color="transparent")
        button_row.grid(row=3, column=1, padx=16, pady=(10, 18), sticky="e")
        ctk.CTkButton(
            button_row,
            text="PDF",
            width=80,
            command=lambda: self.export_category_report("pdf"),
        ).grid(row=0, column=0, padx=(0, 8), sticky="e")
        ctk.CTkButton(
            button_row,
            text="Markdown",
            width=100,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=lambda: self.export_category_report("markdown"),
        ).grid(row=0, column=1, padx=(0, 8), sticky="e")
        ctk.CTkButton(
            button_row,
            text="Word",
            width=80,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=lambda: self.export_category_report("word"),
        ).grid(row=0, column=2, sticky="e")

        self.bring_popup_to_front(self.export_window)

    def get_export_category_options(self) -> list[str]:
        self.sync_main_categories()
        options = [category["name"] for category in self.main_categories]
        return options or ["카테고리 없음"]

    def refresh_export_category_menu(self) -> None:
        if not hasattr(self, "export_category_menu"):
            return
        options = self.get_export_category_options()
        if self.export_category_var.get() not in options:
            self.export_category_var.set(options[0])
        self.export_category_menu.configure(values=options)

    def get_export_category_by_name(self, category_name: str) -> dict | None:
        self.sync_main_categories()
        return next(
            (
                category
                for category in self.main_categories
                if category["name"] == category_name
            ),
            None,
        )

    def get_category_export_items(self, kind: str) -> list[dict]:
        summary_items = self.db.search(
            "",
            category_filter=kind,
            sort_option=SORT_OPTIONS[1],
        )
        full_items: list[dict] = []
        for item in summary_items:
            full_item = self.db.get_item(item["kind"], int(item["id"]))
            if full_item is not None:
                full_items.append(full_item)
        return full_items

    def export_selected_item_pdf(self) -> None:
        full_item = self.get_selected_full_item()
        if full_item is None:
            return

        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        initial_name = self.sanitize_filename(self.get_item_export_title(full_item)) + ".pdf"
        selected_file = filedialog.asksaveasfilename(
            title="PDF 저장",
            initialdir=str(EXPORTS_DIR),
            initialfile=initial_name,
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
        )
        if not selected_file:
            return

        try:
            self.create_pdf_report(
                [full_item],
                Path(selected_file),
                self.get_item_export_title(full_item),
            )
            messagebox.showinfo("PDF 저장", f"PDF 파일을 저장했습니다.\n{selected_file}")
        except Exception as exc:
            messagebox.showerror("PDF 저장 실패", str(exc))

    def print_selected_item(self) -> None:
        full_item = self.get_selected_full_item()
        if full_item is None:
            return

        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        print_path = (
            EXPORTS_DIR
            / f"print_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}.pdf"
        )
        try:
            self.create_pdf_report(
                [full_item],
                print_path,
                self.get_item_export_title(full_item),
            )
            os.startfile(str(print_path), "print")
            messagebox.showinfo(
                "인쇄",
                "PDF를 생성하고 인쇄 명령을 보냈습니다.\n"
                "프린터 선택 창이 열리지 않으면 생성된 PDF를 직접 열어 인쇄해 주세요.\n\n"
                f"{print_path}",
            )
        except Exception as exc:
            messagebox.showerror("인쇄 실패", str(exc))

    def export_category_report(self, export_format: str) -> None:
        category = self.get_export_category_by_name(self.export_category_var.get())
        if category is None:
            messagebox.showwarning("카테고리 선택", "내보낼 카테고리를 선택해 주세요.")
            return

        items = self.get_category_export_items(category["kind"])
        if not items:
            messagebox.showinfo("내보내기", "선택한 카테고리에 내보낼 항목이 없습니다.")
            return

        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        extension = {
            "pdf": ".pdf",
            "markdown": ".md",
            "word": ".docx",
        }[export_format]
        filetypes = {
            "pdf": [("PDF", "*.pdf")],
            "markdown": [("Markdown", "*.md")],
            "word": [("Word", "*.docx")],
        }[export_format]
        title = f"{category['name']} 내보내기"
        initial_name = (
            self.sanitize_filename(f"{category['name']}_{datetime.now().strftime('%Y%m%d')}")
            + extension
        )
        selected_file = filedialog.asksaveasfilename(
            title=f"{category['name']} {export_format} 내보내기",
            initialdir=str(EXPORTS_DIR),
            initialfile=initial_name,
            defaultextension=extension,
            filetypes=filetypes,
        )
        if not selected_file:
            return

        output_path = Path(selected_file)
        try:
            if export_format == "pdf":
                self.create_pdf_report(items, output_path, title)
            elif export_format == "markdown":
                self.create_markdown_report(items, output_path, title)
            else:
                self.create_word_report(items, output_path, title)
            messagebox.showinfo("내보내기 완료", f"파일을 저장했습니다.\n{output_path}")
        except Exception as exc:
            messagebox.showerror("내보내기 실패", str(exc))

    def get_selected_full_item(self) -> dict | None:
        if not self.selected_item:
            messagebox.showwarning("항목 선택", "출력할 항목을 먼저 선택해 주세요.")
            return None
        full_item = self.db.get_item(self.selected_item["kind"], int(self.selected_item["id"]))
        if full_item is None:
            messagebox.showwarning("항목 없음", "선택한 항목을 찾을 수 없습니다.")
            self.refresh_results()
            return None
        return full_item

    def create_pdf_report(self, items: list[dict], output_path: Path, title: str) -> None:
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
            from reportlab.lib.units import mm
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            from reportlab.platypus import Image as PdfImage
            from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "PDF 생성을 위해 reportlab이 필요합니다.\n"
                "명령 프롬프트에서 python -m pip install reportlab 을 실행해 주세요."
            ) from exc

        output_path.parent.mkdir(parents=True, exist_ok=True)
        font_name = "Helvetica"
        korean_font_path = self.get_korean_font_path()
        if korean_font_path:
            try:
                pdfmetrics.registerFont(TTFont("MalgunGothic", str(korean_font_path)))
                font_name = "MalgunGothic"
            except Exception:
                font_name = "Helvetica"

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "DentalTitle",
            parent=styles["Title"],
            fontName=font_name,
            fontSize=18,
            leading=24,
            spaceAfter=10,
        )
        heading_style = ParagraphStyle(
            "DentalHeading",
            parent=styles["Heading2"],
            fontName=font_name,
            fontSize=14,
            leading=18,
            spaceBefore=8,
            spaceAfter=6,
            textColor=colors.HexColor("#1f4d4b"),
        )
        body_style = ParagraphStyle(
            "DentalBody",
            parent=styles["BodyText"],
            fontName=font_name,
            fontSize=10,
            leading=14,
            spaceAfter=6,
        )
        small_style = ParagraphStyle(
            "DentalSmall",
            parent=body_style,
            fontSize=9,
            textColor=colors.HexColor("#666666"),
        )

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            leftMargin=18 * mm,
            rightMargin=18 * mm,
            topMargin=16 * mm,
            bottomMargin=16 * mm,
        )

        story = [
            Paragraph(self.escape_pdf_text(title), title_style),
            Paragraph(
                self.escape_pdf_text(f"생성일: {datetime.now().strftime('%Y-%m-%d %H:%M')}"),
                small_style,
            ),
            Spacer(1, 8),
        ]

        with tempfile.TemporaryDirectory() as temp_dir_name:
            temp_dir = Path(temp_dir_name)
            for index, item in enumerate(items):
                if index:
                    story.append(PageBreak())
                story.append(Paragraph(self.escape_pdf_text(self.get_item_export_title(item)), heading_style))
                for section_title, section_text in self.get_item_export_sections(item):
                    story.append(Paragraph(self.escape_pdf_text(section_title), heading_style))
                    story.append(Paragraph(self.paragraph_text(section_text), body_style))
                    if item["kind"] == "clinical":
                        self.add_pdf_inline_images_for_section(
                            story,
                            item,
                            section_text,
                            temp_dir,
                            PdfImage,
                            Paragraph,
                            Spacer,
                            small_style,
                        )
                self.add_pdf_attachments(
                    story,
                    item,
                    temp_dir,
                    PdfImage,
                    Paragraph,
                    Spacer,
                    heading_style,
                    small_style,
                    doc.width,
                )
            doc.build(story)

    def add_pdf_inline_images_for_section(
        self,
        story: list,
        item: dict,
        section_text: str,
        temp_dir: Path,
        PdfImage,
        Paragraph,
        Spacer,
        small_style,
    ) -> None:
        for attachment in self.get_inline_attachments_for_text(item, section_text):
            image_path = self.prepare_export_image_path(attachment, temp_dir)
            if image_path is None:
                continue
            story.append(Paragraph(self.escape_pdf_text(self.get_attachment_label(attachment)), small_style))
            story.append(self.make_pdf_image(image_path, PdfImage, max_width=430, max_height=260))
            story.append(Spacer(1, 6))

    def add_pdf_attachments(
        self,
        story: list,
        item: dict,
        temp_dir: Path,
        PdfImage,
        Paragraph,
        Spacer,
        heading_style,
        small_style,
        doc_width: float,
    ) -> None:
        image_attachments = [
            attachment
            for attachment in item.get("attachments", [])
            if attachment.get("file_category") != "inline_image"
            if self.is_image_file(self.get_attachment_display_path(attachment))
        ]
        file_attachments = [
            attachment
            for attachment in item.get("attachments", [])
            if attachment.get("file_category") != "inline_image"
            if not self.is_image_file(self.get_attachment_display_path(attachment))
        ]

        if image_attachments:
            story.append(Paragraph("첨부 이미지", heading_style))
            for attachment in image_attachments:
                image_path = self.prepare_export_image_path(attachment, temp_dir)
                if image_path is None:
                    continue
                story.append(Paragraph(self.escape_pdf_text(self.get_attachment_label(attachment)), small_style))
                story.append(self.make_pdf_image(image_path, PdfImage, max_width=doc_width, max_height=320))
                story.append(Spacer(1, 8))

        if file_attachments:
            story.append(Paragraph("첨부 파일", heading_style))
            for attachment in file_attachments:
                path = self.get_attachment_display_path(attachment)
                story.append(
                    Paragraph(
                        self.escape_pdf_text(f"- {self.get_attachment_label(attachment)}: {path}"),
                        small_style,
                    )
                )

    @staticmethod
    def make_pdf_image(image_path: Path, PdfImage, max_width: float, max_height: float):
        with Image.open(image_path) as image:
            width, height = image.size
        scale = min(max_width / width, max_height / height, 1)
        return PdfImage(str(image_path), width=width * scale, height=height * scale)

    def create_markdown_report(self, items: list[dict], output_path: Path, title: str) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            f"# {title}",
            "",
            f"- 생성일: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
        ]
        for item in items:
            lines.extend([f"## {self.get_item_export_title(item)}", ""])
            for section_title, section_text in self.get_item_export_sections(item):
                lines.extend([f"### {section_title}", ""])
                lines.append(self.markdown_text_with_inline_images(item, section_text))
                lines.append("")
            lines.extend(self.get_markdown_attachment_lines(item))
            lines.append("")
        output_path.write_text("\n".join(lines), encoding="utf-8")

    def create_word_report(self, items: list[dict], output_path: Path, title: str) -> None:
        try:
            from docx import Document
            from docx.shared import Inches
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "Word 생성을 위해 python-docx가 필요합니다.\n"
                "명령 프롬프트에서 python -m pip install python-docx 을 실행해 주세요."
            ) from exc

        output_path.parent.mkdir(parents=True, exist_ok=True)
        document = Document()
        document.add_heading(title, 0)
        document.add_paragraph(f"생성일: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

        with tempfile.TemporaryDirectory() as temp_dir_name:
            temp_dir = Path(temp_dir_name)
            for index, item in enumerate(items):
                if index:
                    document.add_page_break()
                document.add_heading(self.get_item_export_title(item), level=1)
                for section_title, section_text in self.get_item_export_sections(item):
                    document.add_heading(section_title, level=2)
                    document.add_paragraph(self.remove_inline_tokens(section_text) or " ")
                    if item["kind"] == "clinical":
                        for attachment in self.get_inline_attachments_for_text(item, section_text):
                            self.add_word_image(document, attachment, temp_dir, Inches)
                self.add_word_attachments(document, item, temp_dir, Inches)
            document.save(str(output_path))

    def add_word_attachments(self, document, item: dict, temp_dir: Path, Inches) -> None:
        image_attachments = [
            attachment
            for attachment in item.get("attachments", [])
            if attachment.get("file_category") != "inline_image"
            if self.is_image_file(self.get_attachment_display_path(attachment))
        ]
        file_attachments = [
            attachment
            for attachment in item.get("attachments", [])
            if attachment.get("file_category") != "inline_image"
            if not self.is_image_file(self.get_attachment_display_path(attachment))
        ]
        if image_attachments:
            document.add_heading("첨부 이미지", level=2)
            for attachment in image_attachments:
                self.add_word_image(document, attachment, temp_dir, Inches)
        if file_attachments:
            document.add_heading("첨부 파일", level=2)
            for attachment in file_attachments:
                document.add_paragraph(
                    f"{self.get_attachment_label(attachment)}: {self.get_attachment_display_path(attachment)}",
                    style="List Bullet",
                )

    def add_word_image(self, document, attachment: dict, temp_dir: Path, Inches) -> None:
        image_path = self.prepare_export_image_path(attachment, temp_dir)
        if image_path is None:
            return
        document.add_paragraph(self.get_attachment_label(attachment))
        document.add_picture(str(image_path), width=Inches(5.8))

    def prepare_export_image_path(self, attachment: dict, temp_dir: Path) -> Path | None:
        source_path = self.get_attachment_display_path(attachment)
        if not source_path.exists() or not self.is_image_file(source_path):
            return None
        try:
            with Image.open(source_path) as image:
                image = self.apply_attachment_rotation_to_image(image, attachment)
                image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
                if image.mode not in {"RGB", "RGBA"}:
                    image = image.convert("RGB")
                output_path = temp_dir / f"{uuid.uuid4().hex}.png"
                image.save(output_path, format="PNG")
                return output_path
        except Exception:
            return None

    def get_item_export_title(self, item: dict) -> str:
        if item["kind"] == "clinical":
            label = item.get("title") or item.get("diagnosis") or item.get("cc") or f"증례 {item['id']}"
            return f"{item['category_name']} | {item['subcategory']} | {ArchiveDatabase.shorten(label, 42)}"
        title = item.get("title") or f"항목 {item['id']}"
        return f"{item['category_name']} | {item['subcategory']} | {title}"

    def get_item_export_sections(self, item: dict) -> list[tuple[str, str]]:
        tags = ", ".join(item.get("tags", [])) if item.get("tags") else "없음"
        meta = (
            f"저장일: {item.get('created_at', '')}\n"
            f"수정일: {item.get('updated_at', '')}\n"
            f"학습 단계: {item.get('learning_stage', LEARNING_STAGES[0])}\n"
            f"태그: {tags}"
        )
        if item["kind"] == "clinical":
            return [
                ("기본 정보", meta),
                ("제목", item.get("title", "")),
                ("환자 CC", item.get("cc", "")),
                ("진단명", item.get("diagnosis", "")),
                ("치료 계획", item.get("treatment_plan", "")),
                ("기타", item.get("other_notes", "")),
            ]
        return [
            ("기본 정보", meta),
            ("내용", item.get("content", "")),
        ]

    def get_inline_attachments_for_text(self, item: dict, text: str) -> list[dict]:
        tokens = re.findall(r"\[\[image:([a-fA-F0-9]+)\]\]", text or "")
        if not tokens:
            return []
        inline_by_token = {
            attachment.get("inline_token"): attachment
            for attachment in item.get("attachments", [])
            if attachment.get("inline_token")
        }
        return [
            inline_by_token[token]
            for token in tokens
            if token in inline_by_token
        ]

    def get_markdown_attachment_lines(self, item: dict) -> list[str]:
        attachments = item.get("attachments", [])
        if not attachments:
            return []
        lines = ["### 첨부 파일", ""]
        for attachment in attachments:
            if attachment.get("file_category") == "inline_image":
                continue
            path = self.get_attachment_display_path(attachment)
            label = self.get_attachment_label(attachment)
            if self.is_image_file(path):
                lines.extend([f"![{label}]({path.as_posix()})", ""])
            else:
                lines.append(f"- {label}: `{path}`")
        return lines

    def markdown_text_with_inline_images(self, item: dict, text: str) -> str:
        inline_by_token = {
            attachment.get("inline_token"): attachment
            for attachment in item.get("attachments", [])
            if attachment.get("inline_token")
        }

        def replace(match: re.Match) -> str:
            token = match.group(1)
            attachment = inline_by_token.get(token)
            if not attachment:
                return "[이미지 없음]"
            path = self.get_attachment_display_path(attachment)
            return f"![{self.get_attachment_label(attachment)}]({path.as_posix()})"

        return re.sub(r"\[\[image:([a-fA-F0-9]+)\]\]", replace, text or "")

    @staticmethod
    def remove_inline_tokens(text: str) -> str:
        return re.sub(r"\[\[image:[a-fA-F0-9]+\]\]", "", text or "").strip()

    def get_attachment_label(self, attachment: dict) -> str:
        label = attachment.get("caption") or attachment.get("original_filename") or Path(
            attachment["file_path"]
        ).name
        return " ".join(str(label).split())

    @staticmethod
    def sanitize_filename(value: str) -> str:
        sanitized = re.sub(r'[<>:"/\\|?*]+', "_", value)
        sanitized = re.sub(r"\s+", " ", sanitized).strip()
        return sanitized[:90] or "export"

    @staticmethod
    def escape_pdf_text(value: str) -> str:
        return html.escape(value or "").replace("\n", "<br/>")

    def paragraph_text(self, value: str) -> str:
        return self.escape_pdf_text(self.remove_inline_tokens(value) or " ")

    @staticmethod
    def get_korean_font_path() -> Path | None:
        candidates = [
            Path(r"C:\Windows\Fonts\malgun.ttf"),
            Path(r"C:\Windows\Fonts\malgunbd.ttf"),
            Path(r"C:\Windows\Fonts\NanumGothic.ttf"),
        ]
        return next((path for path in candidates if path.exists()), None)

    def open_image_preview(
        self,
        attachment: dict,
        image_attachments: list[dict] | None = None,
    ) -> None:
        image_attachments = image_attachments or [attachment]
        if attachment not in image_attachments:
            image_attachments.insert(0, attachment)

        self.preview_attachments = image_attachments
        self.preview_index = image_attachments.index(attachment)
        self.preview_zoom = 1.0
        self.preview_show_original = False
        self.mark_mode_enabled = False
        self.clear_marking_state()

        preview_window = ctk.CTkToplevel(self)
        self.preview_window = preview_window
        preview_window.title("이미지 보기")
        preview_window.geometry("1040x780")
        preview_window.minsize(720, 520)
        self.style_popup_window(preview_window)
        preview_window.grid_columnconfigure(0, weight=1)
        preview_window.grid_rowconfigure(1, weight=1)

        top_row = ctk.CTkFrame(preview_window, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=24, pady=(22, 10), sticky="ew")
        top_row.grid_columnconfigure(1, weight=1)

        self.preview_counter_label = ctk.CTkLabel(top_row, text="", anchor="w")
        self.preview_counter_label.grid(row=0, column=0, sticky="w")

        self.preview_caption_label = ctk.CTkLabel(top_row, text="", anchor="w")
        self.preview_caption_label.grid(row=0, column=1, padx=12, sticky="ew")

        ctk.CTkButton(
            top_row,
            text="이전",
            width=70,
            command=lambda: self.move_image_preview(-1),
        ).grid(row=0, column=2, padx=4)

        ctk.CTkButton(
            top_row,
            text="다음",
            width=70,
            command=lambda: self.move_image_preview(1),
        ).grid(row=0, column=3, padx=4)

        canvas_holder = ctk.CTkFrame(
            preview_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        canvas_holder.grid(row=1, column=0, padx=24, pady=8, sticky="nsew")
        canvas_holder.grid_columnconfigure(0, weight=1)
        canvas_holder.grid_rowconfigure(0, weight=1)

        self.preview_canvas = Canvas(
            canvas_holder,
            bg="black",
            cursor="fleur",
            highlightthickness=0,
            width=940,
            height=600,
        )
        self.preview_canvas.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.preview_canvas.bind("<ButtonPress-1>", self.start_image_mark)
        self.preview_canvas.bind("<B1-Motion>", self.draw_image_mark)
        self.preview_canvas.bind("<ButtonRelease-1>", self.finish_image_mark)
        self.preview_canvas.bind("<Control-MouseWheel>", self.handle_preview_mousewheel)

        control_row = ctk.CTkFrame(preview_window, fg_color="transparent")
        control_row.grid(row=2, column=0, padx=24, pady=(8, 22), sticky="ew")
        control_row.grid_columnconfigure(0, weight=1)

        self.preview_path_label = ctk.CTkLabel(control_row, text="", anchor="w", wraplength=920)
        self.preview_path_label.grid(row=0, column=0, sticky="w")

        tool_row = ctk.CTkFrame(control_row, fg_color="transparent")
        tool_row.grid(row=1, column=0, pady=(8, 0), sticky="e")

        ctk.CTkButton(
            tool_row,
            text="-",
            width=42,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=lambda: self.change_preview_zoom(-0.25),
        ).grid(row=0, column=0, padx=(0, 4))

        self.preview_zoom_label = ctk.CTkLabel(tool_row, text="100%", width=54)
        self.preview_zoom_label.grid(row=0, column=1, padx=(0, 4))

        ctk.CTkButton(
            tool_row,
            text="+",
            width=42,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=lambda: self.change_preview_zoom(0.25),
        ).grid(row=0, column=2, padx=(0, 4))

        ctk.CTkButton(
            tool_row,
            text="맞춤",
            width=58,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.reset_preview_zoom,
        ).grid(row=0, column=3, padx=(0, 8))

        self.preview_source_button = ctk.CTkButton(
            tool_row,
            text="원본 보기",
            width=82,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.toggle_preview_source,
        )
        self.preview_source_button.grid(row=0, column=4, padx=(0, 8))

        self.mark_color_menu = ctk.CTkOptionMenu(
            tool_row,
            width=74,
            values=list(MARKUP_COLOR_OPTIONS.keys()),
            variable=self.mark_color_var,
        )
        self.mark_color_menu.grid(row=0, column=5, padx=(0, 4))

        self.mark_width_menu = ctk.CTkOptionMenu(
            tool_row,
            width=74,
            values=MARKUP_WIDTH_OPTIONS,
            variable=self.mark_width_var,
        )
        self.mark_width_menu.grid(row=0, column=6, padx=(0, 8))

        self.undo_mark_button = ctk.CTkButton(
            tool_row,
            text="되돌리기",
            width=78,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.undo_last_mark_stroke,
        )
        self.undo_mark_button.grid(row=0, column=7, padx=(0, 4))

        self.mark_mode_button = ctk.CTkButton(
            tool_row,
            text="마킹 시작",
            width=90,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.toggle_mark_mode,
        )
        self.mark_mode_button.grid(row=0, column=8, padx=4)

        ctk.CTkButton(
            tool_row,
            text="마킹 저장",
            width=90,
            command=self.save_current_markup,
        ).grid(row=0, column=9, padx=4)

        ctk.CTkButton(
            tool_row,
            text="마킹 제거",
            width=90,
            fg_color=UI_MUTED,
            hover_color=UI_MUTED_HOVER,
            command=self.clear_saved_markup,
        ).grid(row=0, column=10, padx=4)

        ctk.CTkButton(
            tool_row,
            text="90도 회전",
            width=90,
            command=self.rotate_current_preview_image,
        ).grid(row=0, column=11, padx=4)

        ctk.CTkButton(
            tool_row,
            text="닫기",
            width=76,
            command=preview_window.destroy,
        ).grid(row=0, column=12, padx=(4, 0))

        self.bring_popup_to_front(preview_window)
        preview_window.update_idletasks()
        preview_window.after_idle(self.display_current_preview_image)
        preview_window.after(120, self.display_current_preview_image)

    def get_preview_canvas_size(self) -> tuple[int, int]:
        self.preview_window.update_idletasks()
        current_width = int(self.preview_canvas.winfo_width() or 0)
        current_height = int(self.preview_canvas.winfo_height() or 0)
        requested_width = int(self.preview_canvas.winfo_reqwidth() or 940)
        requested_height = int(self.preview_canvas.winfo_reqheight() or 600)
        window_width = int(self.preview_window.winfo_width() or 1040)
        window_height = int(self.preview_window.winfo_height() or 780)
        fallback_width = max(940, requested_width, window_width - 68)
        fallback_height = max(600, requested_height, window_height - 180)
        canvas_width = current_width if current_width >= 500 else fallback_width
        canvas_height = current_height if current_height >= 360 else fallback_height
        self.preview_canvas.configure(width=canvas_width, height=canvas_height)
        return canvas_width, canvas_height

    def attachment_has_markup(self, attachment: dict) -> bool:
        markup_path = attachment.get("markup_path")
        return bool(markup_path and Path(markup_path).exists())

    def get_preview_image_path(self, attachment: dict) -> Path:
        if self.preview_show_original:
            return Path(attachment["file_path"])
        return self.get_attachment_display_path(attachment)

    def toggle_preview_source(self) -> None:
        if not self.preview_attachments:
            return
        attachment = self.preview_attachments[self.preview_index]
        if not self.attachment_has_markup(attachment):
            return
        self.preview_show_original = not self.preview_show_original
        self.display_current_preview_image()

    def display_current_preview_image(self) -> None:
        if not self.preview_attachments:
            return

        attachment = self.preview_attachments[self.preview_index]
        image_path = self.get_preview_image_path(attachment)
        if not image_path.exists():
            messagebox.showwarning("파일 없음", "이미지 파일을 찾을 수 없습니다.")
            return

        try:
            with Image.open(image_path) as image:
                image = self.apply_attachment_rotation_to_image(image, attachment)
                full_image = image.copy()
        except Exception as exc:
            messagebox.showerror("이미지 열기 실패", str(exc))
            return

        canvas_width, canvas_height = self.get_preview_canvas_size()
        fit_scale = min(
            canvas_width / max(full_image.width, 1),
            canvas_height / max(full_image.height, 1),
        )
        display_scale = max(fit_scale * self.preview_zoom, 0.01)
        display_width = max(1, int(full_image.width * display_scale))
        display_height = max(1, int(full_image.height * display_scale))
        if (display_width, display_height) == full_image.size:
            preview = full_image
        else:
            preview = full_image.resize(
                (display_width, display_height),
                Image.Resampling.LANCZOS,
            )
        image_x = max((canvas_width - display_width) // 2, 0)
        image_y = max((canvas_height - display_height) // 2, 0)

        self.clear_marking_state()
        self.preview_display_info = {
            "full_width": full_image.width,
            "full_height": full_image.height,
            "preview_width": display_width,
            "preview_height": display_height,
            "image_x": image_x,
            "image_y": image_y,
            "canvas_width": canvas_width,
            "canvas_height": canvas_height,
        }
        self.preview_image_ref = ImageTk.PhotoImage(preview)
        self.preview_canvas.delete("all")
        self.preview_canvas.create_image(
            image_x,
            image_y,
            anchor="nw",
            image=self.preview_image_ref,
        )
        self.preview_canvas.configure(
            scrollregion=(
                0,
                0,
                max(display_width + image_x, canvas_width),
                max(display_height + image_y, canvas_height),
            )
        )

        original_name = attachment.get("original_filename") or image_path.name
        caption = attachment.get("caption") or "메모 없음"
        has_markup = self.attachment_has_markup(attachment)
        source_label = "원본" if self.preview_show_original or not has_markup else "마킹본"
        self.preview_window.title(original_name)
        self.preview_counter_label.configure(
            text=f"{self.preview_index + 1} / {len(self.preview_attachments)}"
        )
        self.preview_caption_label.configure(text=f"{caption} · {source_label}")
        self.preview_path_label.configure(text=f"{source_label}: {image_path}")
        if hasattr(self, "preview_source_button"):
            if has_markup:
                self.preview_source_button.configure(
                    state="normal",
                    text="마킹본 보기" if self.preview_show_original else "원본 보기",
                )
            else:
                self.preview_source_button.configure(state="disabled", text="원본 표시")
        if hasattr(self, "preview_zoom_label"):
            self.preview_zoom_label.configure(text=f"{int(self.preview_zoom * 100)}%")
        if hasattr(self, "mark_mode_button"):
            self.mark_mode_button.configure(text="마킹 시작")
        self.mark_mode_enabled = False
        if hasattr(self, "preview_canvas"):
            self.preview_canvas.configure(cursor="fleur")

    def move_image_preview(self, direction: int) -> None:
        if not self.preview_attachments:
            return
        self.preview_index = (self.preview_index + direction) % len(self.preview_attachments)
        self.display_current_preview_image()

    def change_preview_zoom(self, delta: float) -> None:
        self.preview_zoom = min(max(self.preview_zoom + delta, 0.5), 3.0)
        self.display_current_preview_image()

    def reset_preview_zoom(self) -> None:
        self.preview_zoom = 1.0
        self.display_current_preview_image()

    def handle_preview_mousewheel(self, event):
        self.change_preview_zoom(0.25 if event.delta > 0 else -0.25)
        return "break"

    def toggle_mark_mode(self) -> None:
        self.mark_mode_enabled = not self.mark_mode_enabled
        self.mark_mode_button.configure(
            text="마킹 중지" if self.mark_mode_enabled else "마킹 시작"
        )
        self.last_mark_point = None
        if hasattr(self, "preview_canvas"):
            self.preview_canvas.configure(
                cursor="crosshair" if self.mark_mode_enabled else "fleur"
            )

    def clear_marking_state(self) -> None:
        self.mark_points.clear()
        self.mark_lines.clear()
        self.mark_strokes.clear()
        self.current_mark_stroke.clear()
        self.last_mark_point = None

    def get_current_mark_color(self) -> str:
        return MARKUP_COLOR_OPTIONS.get(self.mark_color_var.get(), "#ff2d2d")

    def get_current_mark_width(self) -> int:
        return MARKUP_WIDTH_PIXELS.get(self.mark_width_var.get(), 4)

    def redraw_unsaved_mark_lines(self) -> None:
        if not hasattr(self, "preview_canvas"):
            return
        self.preview_canvas.delete("unsaved_mark")
        for x1, y1, x2, y2, color, width in self.mark_lines:
            self.preview_canvas.create_line(
                x1,
                y1,
                x2,
                y2,
                fill=color,
                width=width,
                capstyle="round",
                smooth=True,
                tags=("unsaved_mark",),
            )

    def undo_last_mark_stroke(self) -> None:
        if not self.mark_strokes:
            messagebox.showinfo("되돌릴 마킹 없음", "되돌릴 임시 마킹이 없습니다.")
            return
        last_stroke = self.mark_strokes.pop()
        if last_stroke:
            del self.mark_lines[-len(last_stroke):]
        self.current_mark_stroke.clear()
        self.last_mark_point = None
        self.redraw_unsaved_mark_lines()

    def get_preview_canvas_point(self, event) -> tuple[int, int]:
        return (
            int(self.preview_canvas.canvasx(event.x)),
            int(self.preview_canvas.canvasy(event.y)),
        )

    def clamp_preview_point_to_image(self, x: int, y: int) -> tuple[int, int]:
        image_x = int(self.preview_display_info.get("image_x", 0))
        image_y = int(self.preview_display_info.get("image_y", 0))
        preview_width = int(self.preview_display_info.get("preview_width", 1))
        preview_height = int(self.preview_display_info.get("preview_height", 1))
        return (
            max(image_x, min(x, image_x + preview_width)),
            max(image_y, min(y, image_y + preview_height)),
        )

    def is_preview_point_on_image(self, x: int, y: int) -> bool:
        image_x = int(self.preview_display_info.get("image_x", 0))
        image_y = int(self.preview_display_info.get("image_y", 0))
        preview_width = int(self.preview_display_info.get("preview_width", 1))
        preview_height = int(self.preview_display_info.get("preview_height", 1))
        return (
            image_x <= x <= image_x + preview_width
            and image_y <= y <= image_y + preview_height
        )

    def start_image_mark(self, event) -> None:
        if not self.mark_mode_enabled:
            self.preview_canvas.scan_mark(event.x, event.y)
            return
        x, y = self.get_preview_canvas_point(event)
        if not self.is_preview_point_on_image(x, y):
            self.last_mark_point = None
            return
        self.current_mark_stroke = []
        self.last_mark_point = self.clamp_preview_point_to_image(x, y)

    def draw_image_mark(self, event) -> None:
        if not self.mark_mode_enabled:
            self.preview_canvas.scan_dragto(event.x, event.y, gain=1)
            return
        if self.last_mark_point is None:
            return
        x1, y1 = self.last_mark_point
        x2, y2 = self.clamp_preview_point_to_image(*self.get_preview_canvas_point(event))
        color = self.get_current_mark_color()
        width = self.get_current_mark_width()
        self.preview_canvas.create_line(
            x1,
            y1,
            x2,
            y2,
            fill=color,
            width=width,
            capstyle="round",
            smooth=True,
            tags=("unsaved_mark",),
        )
        line = (x1, y1, x2, y2, color, width)
        self.mark_lines.append(line)
        self.current_mark_stroke.append(line)
        self.last_mark_point = (x2, y2)

    def finish_image_mark(self, _event) -> None:
        if self.current_mark_stroke:
            self.mark_strokes.append(list(self.current_mark_stroke))
            self.current_mark_stroke.clear()
        self.last_mark_point = None

    def save_current_markup(self) -> None:
        if not self.preview_attachments:
            return
        if not self.mark_lines:
            messagebox.showwarning("마킹 없음", "저장할 마킹이 없습니다.")
            return

        attachment = self.preview_attachments[self.preview_index]
        confirm_message = "현재 화면의 임시 마킹을 새 편집본으로 저장할까요?"
        if self.attachment_has_markup(attachment):
            confirm_message += "\n기존 마킹본은 새 마킹본으로 교체됩니다."
        if self.preview_show_original:
            confirm_message += "\n현재는 원본 보기를 기준으로 저장합니다."
        if not messagebox.askyesno("마킹 저장", confirm_message):
            return

        image_path = self.get_preview_image_path(attachment)
        if not image_path.exists():
            messagebox.showwarning("파일 없음", "이미지 파일을 찾을 수 없습니다.")
            return

        try:
            with Image.open(image_path) as image:
                image = self.apply_attachment_rotation_to_image(image, attachment).copy()
                image = image.convert("RGB")
                draw = ImageDraw.Draw(image)
                image_x = int(self.preview_display_info.get("image_x", 0))
                image_y = int(self.preview_display_info.get("image_y", 0))
                preview_width = max(int(self.preview_display_info.get("preview_width", 1)), 1)
                preview_height = max(int(self.preview_display_info.get("preview_height", 1)), 1)
                scale_x = image.width / preview_width
                scale_y = image.height / preview_height
                for x1, y1, x2, y2, color, width in self.mark_lines:
                    line_width = max(1, int(width * max(scale_x, scale_y)))
                    draw.line(
                        (
                            int((x1 - image_x) * scale_x),
                            int((y1 - image_y) * scale_y),
                            int((x2 - image_x) * scale_x),
                            int((y2 - image_y) * scale_y),
                        ),
                        fill=ImageColor.getrgb(color),
                        width=line_width,
                    )

                ATTACHMENTS_DIR.mkdir(parents=True, exist_ok=True)
                markup_path = ATTACHMENTS_DIR / f"marked_{uuid.uuid4().hex}.png"
                image.save(markup_path, format="PNG")

            previous_markup = self.db.update_attachment_markup_path(attachment, markup_path)
            self.delete_archived_files([previous_markup] if previous_markup else [])
            attachment["markup_path"] = str(markup_path)
            attachment["rotation"] = 0
            self.preview_show_original = False
            self.db.update_attachment_rotation(attachment, 0)
            self.refresh_current_item_after_attachment_change()
            self.display_current_preview_image()
            messagebox.showinfo("마킹 저장", "마킹된 이미지 편집본을 저장했습니다.")
        except Exception as exc:
            messagebox.showerror("마킹 저장 실패", str(exc))

    def clear_saved_markup(self) -> None:
        if not self.preview_attachments:
            return
        attachment = self.preview_attachments[self.preview_index]
        if not attachment.get("markup_path"):
            messagebox.showinfo("마킹 없음", "저장된 마킹 편집본이 없습니다.")
            return

        confirmed = messagebox.askyesno(
            "마킹 제거",
            "저장된 마킹 편집본을 제거하고 원본 이미지로 되돌릴까요?",
        )
        if not confirmed:
            return

        try:
            previous_markup = self.db.update_attachment_markup_path(attachment, None)
            self.delete_archived_files([previous_markup] if previous_markup else [])
            attachment["markup_path"] = None
            self.preview_show_original = False
            self.refresh_current_item_after_attachment_change()
            self.display_current_preview_image()
            messagebox.showinfo("마킹 제거", "마킹 편집본을 제거했습니다.")
        except Exception as exc:
            messagebox.showerror("마킹 제거 실패", str(exc))

    def rotate_current_preview_image(self) -> None:
        if not self.preview_attachments:
            return
        attachment = self.preview_attachments[self.preview_index]
        new_rotation = (int(attachment.get("rotation") or 0) + 90) % 360
        try:
            self.db.update_attachment_rotation(attachment, new_rotation)
            attachment["rotation"] = new_rotation
            self.refresh_current_item_after_attachment_change()
            self.display_current_preview_image()
        except Exception as exc:
            messagebox.showerror("회전 실패", str(exc))

    def refresh_current_item_after_attachment_change(self) -> None:
        if self.selected_item:
            self.show_item(self.selected_item)

    def toggle_selected_favorite(self) -> None:
        if not self.selected_item:
            messagebox.showwarning("항목 선택", "중요 표시할 항목을 먼저 선택해 주세요.")
            return

        new_state = not bool(self.selected_item.get("is_favorite"))
        try:
            self.db.set_item_favorite(
                self.selected_item["kind"],
                int(self.selected_item["id"]),
                new_state,
            )
            self.selected_item["is_favorite"] = new_state
            self.favorite_button.configure(text="중요 해제" if new_state else "중요")
            self.refresh_results()
            self.show_item(self.selected_item)
        except Exception as exc:
            messagebox.showerror("중요 표시 실패", str(exc))

    def start_edit_selected(self) -> None:
        if not self.selected_item:
            messagebox.showwarning("항목 선택", "수정할 항목을 먼저 선택해 주세요.")
            return

        full_item = self.db.get_item(self.selected_item["kind"], self.selected_item["id"])
        if full_item is None:
            messagebox.showwarning("항목 없음", "선택한 항목을 찾을 수 없습니다.")
            self.refresh_results()
            return

        self.reset_edit_buttons()
        self.editing_item = {
            "kind": self.selected_item["kind"],
            "id": self.selected_item["id"],
        }

        self.show_record_area()

        if full_item["kind"] == "clinical":
            self.clear_pending_attachments("clinical")
            self.clear_pending_inline_images()
            self.input_tabs.set(self.tab_name_by_kind.get("clinical", full_item["category_name"]))
            self.subcategory_var.set(full_item["subcategory"])
            self.case_title_var.set(full_item["title"])
            self.case_learning_stage_var.set(full_item["learning_stage"] or LEARNING_STAGES[0])
            self.case_tags_var.set(", ".join(full_item["tags"]))
            self.set_textbox_value(
                self.clinical_body_text,
                self.make_clinical_body_from_sections(
                    full_item["cc"],
                    full_item["diagnosis"],
                    full_item["treatment_plan"],
                    full_item["other_notes"],
                ),
            )
            self.case_save_button.configure(text="수정 저장")
            return

        kind = full_item["kind"]
        self.ensure_knowledge_state(kind)
        self.sync_knowledge_subcategories(kind)
        tab_name = self.tab_name_by_kind.get(kind, full_item["category_name"])
        self.clear_pending_attachments(full_item["kind"])
        self.input_tabs.set(tab_name)
        self.knowledge_subcategory_vars[kind].set(full_item["subcategory"])
        self.knowledge_title_vars[kind].set(full_item["title"])
        self.knowledge_stage_vars[kind].set(
            full_item["learning_stage"] or LEARNING_STAGES[0]
        )
        self.knowledge_tag_vars[kind].set(", ".join(full_item["tags"]))
        self.set_textbox_value(
            self.knowledge_textboxes[kind],
            full_item["content"],
        )
        self.knowledge_save_buttons[kind].configure(text="수정 저장")

    def delete_selected_item(self) -> None:
        if not self.selected_item:
            messagebox.showwarning("항목 선택", "삭제할 항목을 먼저 선택해 주세요.")
            return

        full_item = self.db.get_item(self.selected_item["kind"], self.selected_item["id"])
        if full_item is None:
            messagebox.showwarning("항목 없음", "선택한 항목을 찾을 수 없습니다.")
            self.refresh_results()
            self.clear_detail_view()
            return

        label = full_item["category_name"]

        warning = f"선택한 {label} 항목을 휴지통으로 이동할까요?"
        if full_item["attachments"]:
            warning += "\n첨부 파일 복사본은 삭제하지 않고 함께 보존됩니다."

        if not messagebox.askyesno("삭제 확인", warning):
            return

        try:
            self.db.move_item_to_trash(full_item["kind"], int(full_item["id"]))
            self.clear_form(delete_draft=False)
            self.clear_all_knowledge_forms(delete_draft=False)
            self.clear_detail_view()
            self.refresh_results()
            self.refresh_category_manager_if_open()
            self.refresh_tag_manager_if_open()
            self.refresh_trash_window_if_open()
            self.refresh_learning_dashboard_if_open()
            self.refresh_maintenance_window_if_open()
            messagebox.showinfo("휴지통 이동", f"{label} 항목을 휴지통으로 이동했습니다.")
        except Exception as exc:
            messagebox.showerror("삭제 실패", str(exc))

    def delete_archived_files(self, file_paths: list[Path]) -> int:
        deleted_count = 0
        safe_roots = [IMAGES_DIR.resolve(), ATTACHMENTS_DIR.resolve()]

        for file_path in file_paths:
            try:
                resolved_path = file_path.resolve()
                if not any(resolved_path.is_relative_to(root) for root in safe_roots):
                    continue
                if resolved_path.exists() and resolved_path.is_file():
                    resolved_path.unlink()
                    deleted_count += 1
            except OSError:
                continue

        return deleted_count

    def clear_detail_view(self) -> None:
        self.selected_item = None
        self.editing_item = None
        self.current_detail_full_item = None
        self.detail_title.configure(text="선택한 항목")
        self.favorite_button.configure(state="disabled", text="중요")
        self.edit_button.configure(state="disabled")
        self.delete_button.configure(state="disabled")
        self.attach_button.configure(state="disabled")
        self.export_pdf_button.configure(state="disabled")
        self.print_button.configure(state="disabled")

        self.detail_text.configure(state="normal")
        self.detail_text.delete("1.0", "end")
        self.detail_text.configure(state="disabled")
        if hasattr(self, "detail_meta_frame"):
            for child in self.detail_meta_frame.winfo_children():
                child.destroy()
            ctk.CTkLabel(
                self.detail_meta_frame,
                text="왼쪽 목록에서 항목을 선택하세요.",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).grid(row=0, column=0, columnspan=5, padx=12, pady=12, sticky="ew")
        self.render_attachments([])

    def save_case(self) -> None:
        title = self.case_title_var.get().strip()
        clinical_body = self.get_clinical_body_text()
        sections = self.split_clinical_body_sections(clinical_body)
        cc = sections["cc"]
        diagnosis = sections["diagnosis"]
        treatment_plan = sections["treatment_plan"]
        other_notes = sections["other_notes"]
        learning_stage = self.case_learning_stage_var.get() or LEARNING_STAGES[0]
        tag_text = self.case_tags_var.get()

        is_editing = self.editing_item and self.editing_item["kind"] == "clinical"
        if is_editing:
            case_id = int(self.editing_item["id"])
            self.db.update_clinical_case(
                case_id,
                self.subcategory_var.get(),
                title,
                cc,
                diagnosis,
                treatment_plan,
                other_notes,
                learning_stage,
                tag_text,
            )
            message = "임상증례가 수정되었습니다."
        else:
            case_id = self.db.add_clinical_case(
                self.subcategory_var.get(),
                title,
                cc,
                diagnosis,
                treatment_plan,
                other_notes,
                learning_stage,
                tag_text,
            )
            message = "임상증례가 저장되었습니다."

        inline_count = self.save_pending_inline_images(case_id)
        attached_count = self.save_pending_attachments("clinical", case_id)
        if inline_count:
            message += f"\n본문 이미지 {inline_count}개가 함께 저장되었습니다."
        if attached_count:
            message += f"\n첨부 파일 {attached_count}개가 함께 저장되었습니다."

        removed_inline_files = self.cleanup_removed_inline_images(
            case_id,
            [clinical_body],
        )
        if removed_inline_files:
            message += f"\n본문에서 제거된 이미지 {removed_inline_files}개를 정리했습니다."

        self.clear_form()
        self.refresh_results()
        self.show_item({"kind": "clinical", "id": case_id})
        self.refresh_category_manager_if_open()
        self.refresh_tag_manager_if_open()
        self.refresh_learning_dashboard_if_open()
        self.refresh_maintenance_window_if_open()
        messagebox.showinfo("완료", message)

    def save_knowledge_item(self, kind: str, label: str) -> None:
        self.ensure_knowledge_state(kind)
        title = self.knowledge_title_vars[kind].get().strip()
        subcategory_name = self.knowledge_subcategory_vars[kind].get()
        content = self.get_textbox_value(self.knowledge_textboxes[kind])
        learning_stage = self.knowledge_stage_vars[kind].get() or LEARNING_STAGES[0]
        tag_text = self.knowledge_tag_vars[kind].get()
        if not title:
            title = self.generate_knowledge_title(kind)
            self.knowledge_title_vars[kind].set(title)

        is_editing = self.editing_item and self.editing_item["kind"] == kind
        if is_editing:
            item_id = int(self.editing_item["id"])
            self.db.update_knowledge_item(
                kind,
                item_id,
                subcategory_name,
                title,
                content,
                learning_stage,
                tag_text,
            )
            message = f"{label} 항목이 수정되었습니다."
        else:
            item_id = self.db.add_knowledge_item(
                kind,
                subcategory_name,
                title,
                content,
                learning_stage,
                tag_text,
            )
            message = f"{label} 항목이 저장되었습니다."

        attached_count = self.save_pending_attachments(kind, item_id)
        if attached_count:
            message += f"\n첨부 파일 {attached_count}개가 함께 저장되었습니다."

        self.clear_knowledge_form(kind)
        self.refresh_results()
        self.show_item({"kind": kind, "id": item_id})
        self.refresh_category_manager_if_open()
        self.refresh_tag_manager_if_open()
        self.refresh_learning_dashboard_if_open()
        self.refresh_maintenance_window_if_open()
        messagebox.showinfo("완료", message)

    def attach_files_to_selected(self) -> None:
        if not self.selected_item:
            messagebox.showwarning("항목 선택", "파일을 첨부할 항목을 먼저 선택해 주세요.")
            return

        selected_files = filedialog.askopenfilenames(
            title="첨부할 사진 또는 파일 선택",
            filetypes=[
                ("Common files", "*.jpg *.jpeg *.png *.gif *.bmp *.webp *.pdf *.doc *.docx *.xls *.xlsx *.ppt *.pptx *.txt"),
                ("Images", "*.jpg *.jpeg *.png *.gif *.bmp *.webp"),
                ("PDF", "*.pdf"),
                ("Office documents", "*.doc *.docx *.xls *.xlsx *.ppt *.pptx"),
                ("All files", "*.*"),
            ],
        )
        if not selected_files:
            return

        kind = self.selected_item["kind"]
        item_id = int(self.selected_item["id"])
        copied_count = 0
        for file_name in selected_files:
            source_path = Path(file_name)
            if not source_path.exists():
                continue
            destination_path = self.copy_attachment_to_archive(kind, item_id, source_path)
            self.db.add_item_attachment(
                kind,
                item_id,
                destination_path,
                source_path.name,
                self.get_file_category(source_path),
            )
            copied_count += 1

        self.show_item({"kind": kind, "id": item_id})
        self.refresh_maintenance_window_if_open()
        messagebox.showinfo("첨부 완료", f"파일 {copied_count}개가 첨부되었습니다.")

    def save_pending_attachments(self, kind: str, item_id: int) -> int:
        self.pending_attachments.setdefault(kind, [])
        copied_count = 0
        for source_path in self.pending_attachments[kind]:
            if not source_path.exists():
                continue
            destination_path = self.copy_attachment_to_archive(kind, item_id, source_path)
            self.db.add_item_attachment(
                kind,
                item_id,
                destination_path,
                source_path.name,
                self.get_file_category(source_path),
            )
            copied_count += 1
        return copied_count

    def save_pending_inline_images(self, case_id: int) -> int:
        copied_count = 0
        token_pattern = re.compile(r"\[\[image:([a-fA-F0-9]+)\]\]")
        for field_name, token_map in self.pending_inline_images.items():
            textbox = self.clinical_inline_textboxes.get(field_name)
            current_text = self.get_textbox_value(textbox) if textbox else ""
            active_tokens = set(token_pattern.findall(current_text))
            for token, source_path in token_map.items():
                if token not in active_tokens:
                    continue
                if not source_path.exists():
                    continue
                destination_path = self.copy_attachment_to_archive(
                    "clinical",
                    case_id,
                    source_path,
                )
                self.db.add_item_attachment(
                    "clinical",
                    case_id,
                    destination_path,
                    source_path.name,
                    "inline_image",
                    inline_token=token,
                    inline_field=field_name,
                )
                copied_count += 1
        return copied_count

    def cleanup_removed_inline_images(self, case_id: int, text_values: list[str]) -> int:
        token_pattern = re.compile(r"\[\[image:([a-fA-F0-9]+)\]\]")
        active_tokens: set[str] = set()
        for text in text_values:
            active_tokens.update(token_pattern.findall(text or ""))

        removed_paths = self.db.cleanup_unused_inline_images(case_id, active_tokens)
        return self.delete_archived_files(removed_paths)

    def copy_attachment_to_archive(self, kind: str, item_id: int, source_path: Path) -> Path:
        ATTACHMENTS_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_suffix = uuid.uuid4().hex[:8]
        extension = source_path.suffix.lower()
        destination_name = f"{kind}_{item_id}_{timestamp}_{unique_suffix}{extension}"
        destination_path = ATTACHMENTS_DIR / destination_name
        shutil.copy2(source_path, destination_path)
        return destination_path

    def get_file_category(self, source_path: Path) -> str:
        return "image" if self.is_image_file(source_path) else "file"

    def open_maintenance_window(self) -> None:
        if self.maintenance_window is not None and self.maintenance_window.winfo_exists():
            self.bring_popup_to_front(self.maintenance_window)
            return

        self.maintenance_window = ctk.CTkToplevel(self)
        self.maintenance_window.title("점검 및 복구")
        self.maintenance_window.geometry("980x700")
        self.maintenance_window.minsize(820, 560)
        self.style_popup_window(self.maintenance_window)
        self.maintenance_window.transient(self)
        self.maintenance_window.protocol("WM_DELETE_WINDOW", self.close_maintenance_window)

        container = ctk.CTkFrame(self.maintenance_window, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=24, pady=24)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(container, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="점검 및 복구",
            font=ctk.CTkFont(size=22, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        button_row = ctk.CTkFrame(header, fg_color="transparent")
        button_row.grid(row=0, column=1, sticky="e")
        ctk.CTkButton(
            button_row,
            text="점검 실행",
            width=104,
            command=self.run_maintenance_scan,
        ).grid(row=0, column=0, padx=(0, 8))
        ctk.CTkButton(
            button_row,
            text="백업하기",
            width=96,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.backup_archive,
        ).grid(row=0, column=1, padx=(0, 8))
        ctk.CTkButton(
            button_row,
            text="백업 목록",
            width=96,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_backup_manager_window,
        ).grid(row=0, column=2, padx=(0, 8))
        ctk.CTkButton(
            button_row,
            text="닫기",
            width=82,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.close_maintenance_window,
        ).grid(row=0, column=3)

        ctk.CTkLabel(
            container,
            text="DB 무결성, 저장 폴더, 백업 가능 여부, 누락 첨부 파일, 고아/중복 파일을 확인합니다.",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=1, column=0, pady=(6, 12), sticky="ew")

        self.maintenance_summary_frame = ctk.CTkFrame(container, fg_color="transparent")
        self.maintenance_summary_frame.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        self.maintenance_summary_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

        self.maintenance_detail_frame = ctk.CTkScrollableFrame(
            container,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        self.maintenance_detail_frame.grid(row=3, column=0, sticky="nsew")
        self.maintenance_detail_frame.grid_columnconfigure(0, weight=1)

        self.render_maintenance_empty_state()

    def close_maintenance_window(self) -> None:
        if self.maintenance_window is not None and self.maintenance_window.winfo_exists():
            self.maintenance_window.destroy()
        self.maintenance_window = None

    def render_maintenance_empty_state(self) -> None:
        for frame_name in ("maintenance_summary_frame", "maintenance_detail_frame"):
            frame = getattr(self, frame_name, None)
            if frame is None:
                continue
            for child in frame.winfo_children():
                child.destroy()

        ctk.CTkLabel(
            self.maintenance_summary_frame,
            text="아직 점검 전입니다.",
            anchor="w",
        ).grid(row=0, column=0, columnspan=5, padx=14, pady=14, sticky="ew")
        ctk.CTkLabel(
            self.maintenance_detail_frame,
            text="상단의 점검 실행 버튼을 누르면 DB, 저장 폴더, 백업 가능 여부, 첨부 연결 상태를 검사합니다.",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=0, column=0, padx=14, pady=14, sticky="ew")

    def run_maintenance_scan(self) -> None:
        if self.maintenance_window is None or not self.maintenance_window.winfo_exists():
            return

        for child in self.maintenance_summary_frame.winfo_children():
            child.destroy()
        for child in self.maintenance_detail_frame.winfo_children():
            child.destroy()

        ctk.CTkLabel(
            self.maintenance_summary_frame,
            text="점검 중입니다...",
            anchor="w",
        ).grid(row=0, column=0, columnspan=5, padx=14, pady=14, sticky="ew")
        self.maintenance_window.update_idletasks()

        try:
            report = self.build_maintenance_report()
        except Exception as exc:
            for child in self.maintenance_summary_frame.winfo_children():
                child.destroy()
            ctk.CTkLabel(
                self.maintenance_summary_frame,
                text=f"점검 실패: {exc}",
                text_color=UI_DANGER,
                anchor="w",
            ).grid(row=0, column=0, columnspan=5, padx=14, pady=14, sticky="ew")
            return

        self.maintenance_report = report
        self.render_maintenance_report(report)

    def build_maintenance_report(self) -> dict:
        self.db.conn.commit()

        integrity_messages = self.db.run_integrity_check()
        stored_references = self.db.get_stored_file_references()
        missing_files: list[dict] = []
        stored_existing_paths: set[str] = set()

        for reference in stored_references:
            file_path = Path(reference["path"])
            reference = {**reference, "path_obj": file_path}
            if file_path.exists():
                try:
                    stored_existing_paths.add(str(file_path.resolve()).casefold())
                except OSError:
                    stored_existing_paths.add(str(file_path.absolute()).casefold())
            else:
                missing_files.append(reference)

        archive_files = self.collect_archive_files()
        orphan_files: list[dict] = []
        for file_path in archive_files:
            try:
                resolved_key = str(file_path.resolve()).casefold()
                file_size = file_path.stat().st_size
            except OSError:
                continue
            if resolved_key not in stored_existing_paths:
                orphan_files.append(
                    {
                        "path": file_path,
                        "size": file_size,
                    }
                )

        duplicate_groups = self.find_duplicate_archive_files(archive_files)
        operational_checks = self.build_operational_checks()

        return {
            "created_at": datetime.now(),
            "db_path": DB_PATH,
            "images_dir": IMAGES_DIR,
            "attachments_dir": ATTACHMENTS_DIR,
            "integrity_messages": integrity_messages,
            "db_ok": integrity_messages == ["ok"],
            "stored_reference_count": len(stored_references),
            "archive_file_count": len(archive_files),
            "missing_files": missing_files,
            "orphan_files": orphan_files,
            "duplicate_groups": duplicate_groups,
            "operational_checks": operational_checks,
            "operational_ok": not any(
                check["level"] == "danger" for check in operational_checks
            ),
        }

    def build_operational_checks(self) -> list[dict]:
        checks: list[dict] = []

        def add_check(
            label: str,
            ok: bool,
            details: str,
            action: str,
            warning: bool = False,
        ) -> None:
            checks.append(
                {
                    "label": label,
                    "status": "정상" if ok and not warning else "확인 필요",
                    "level": "warning" if warning else ("ok" if ok else "danger"),
                    "details": details,
                    "action": action,
                }
            )

        add_check(
            "DB 파일",
            DB_PATH.exists() and DB_PATH.is_file(),
            str(DB_PATH),
            "설정에서 DB 저장 위치를 확인하거나 백업에서 복원하세요.",
        )

        checks.append(
            self.build_directory_write_check(
                "DB 폴더 쓰기",
                DB_PATH.parent,
                "DB가 저장된 폴더에 쓰기 권한이 필요합니다.",
            )
        )
        checks.append(
            self.build_directory_write_check(
                "이미지 폴더 쓰기",
                IMAGES_DIR,
                "본문 이미지와 과거 이미지 저장 폴더를 확인하세요.",
            )
        )
        checks.append(
            self.build_directory_write_check(
                "첨부 폴더 쓰기",
                ATTACHMENTS_DIR,
                "사진, PDF, 문서 첨부 파일 저장 폴더를 확인하세요.",
            )
        )
        checks.append(
            self.build_directory_write_check(
                "내보내기 폴더 쓰기",
                EXPORTS_DIR,
                "PDF, Markdown, Word 내보내기 저장 위치를 확인하세요.",
            )
        )
        checks.append(
            self.build_directory_write_check(
                "백업 폴더 쓰기",
                self.get_backup_dir(),
                "바탕화면 Archive_Backup 폴더 권한 또는 OneDrive 동기화 상태를 확인하세요.",
            )
        )

        snapshot_path = None
        try:
            snapshot_path = self.create_database_snapshot()
            add_check(
                "DB 스냅샷",
                snapshot_path.exists() and snapshot_path.stat().st_size > 0,
                "현재 DB 연결을 안전하게 백업용 스냅샷으로 복사할 수 있습니다.",
                "DB가 다른 프로그램에 의해 잠겨 있지 않은지 확인하세요.",
            )
        except Exception as exc:
            add_check(
                "DB 스냅샷",
                False,
                f"스냅샷 생성 실패: {exc}",
                "앱을 다시 실행한 뒤 점검하거나 백업 폴더/DB 권한을 확인하세요.",
            )
        finally:
            if snapshot_path is not None:
                snapshot_path.unlink(missing_ok=True)

        backup_records = self.get_backup_records()
        valid_backups = [record for record in backup_records if record.get("valid")]
        if valid_backups:
            latest_backup = valid_backups[0]
            age_days = (datetime.now() - latest_backup["modified_at"]).days
            stale_days = max(AUTO_BACKUP_INTERVAL_DAYS * 2, 30)
            is_stale = age_days > stale_days
            add_check(
                "최근 백업",
                True,
                (
                    f"최근 정상 백업: {latest_backup['name']} / "
                    f"{latest_backup['modified_at'].strftime('%Y-%m-%d %H:%M:%S')}"
                ),
                "백업 목록에서 새 백업을 생성하세요.",
                warning=is_stale,
            )
        else:
            add_check(
                "최근 백업",
                True,
                "정상 백업 ZIP을 아직 찾지 못했습니다.",
                "설정 > 백업하기 또는 백업 목록 > 새 백업을 실행하세요.",
                warning=True,
            )

        return checks

    def build_directory_write_check(self, label: str, path: Path, action: str) -> dict:
        try:
            path.mkdir(parents=True, exist_ok=True)
            test_path = path / f".dental_archive_write_test_{uuid.uuid4().hex}.tmp"
            test_path.write_text("ok", encoding="utf-8")
            test_path.unlink(missing_ok=True)
            return {
                "label": label,
                "status": "정상",
                "level": "ok",
                "details": str(path),
                "action": action,
            }
        except Exception as exc:
            return {
                "label": label,
                "status": "확인 필요",
                "level": "danger",
                "details": f"{path}\n오류: {exc}",
                "action": action,
            }

    def collect_archive_files(self) -> list[Path]:
        files: list[Path] = []
        seen: set[str] = set()
        for root in (IMAGES_DIR, ATTACHMENTS_DIR):
            if not root.exists():
                continue
            for file_path in root.rglob("*"):
                if not file_path.is_file():
                    continue
                try:
                    resolved_key = str(file_path.resolve()).casefold()
                except OSError:
                    resolved_key = str(file_path.absolute()).casefold()
                if resolved_key in seen:
                    continue
                seen.add(resolved_key)
                files.append(file_path)
        return files

    def find_duplicate_archive_files(self, file_paths: list[Path]) -> list[dict]:
        size_groups: dict[int, list[Path]] = {}
        for file_path in file_paths:
            try:
                file_size = file_path.stat().st_size
            except OSError:
                continue
            size_groups.setdefault(file_size, []).append(file_path)

        duplicate_groups: list[dict] = []
        for file_size, same_size_paths in size_groups.items():
            if len(same_size_paths) < 2:
                continue

            hash_groups: dict[str, list[Path]] = {}
            for file_path in same_size_paths:
                file_hash = self.get_file_sha256(file_path)
                if file_hash:
                    hash_groups.setdefault(file_hash, []).append(file_path)

            for file_hash, same_hash_paths in hash_groups.items():
                if len(same_hash_paths) < 2:
                    continue
                duplicate_groups.append(
                    {
                        "hash": file_hash,
                        "size": file_size,
                        "files": same_hash_paths,
                    }
                )

        return sorted(
            duplicate_groups,
            key=lambda group: (group["size"], len(group["files"])),
            reverse=True,
        )

    @staticmethod
    def get_file_sha256(file_path: Path) -> str | None:
        file_hash = hashlib.sha256()
        try:
            with file_path.open("rb") as source:
                for chunk in iter(lambda: source.read(1024 * 1024), b""):
                    file_hash.update(chunk)
        except OSError:
            return None
        return file_hash.hexdigest()

    def render_maintenance_report(self, report: dict) -> None:
        for child in self.maintenance_summary_frame.winfo_children():
            child.destroy()
        for child in self.maintenance_detail_frame.winfo_children():
            child.destroy()

        summary_items = [
            (
                "DB",
                "정상" if report["db_ok"] else "확인 필요",
                UI_SUCCESS if report["db_ok"] else UI_DANGER,
            ),
            (
                "실사용 QA",
                "통과" if report["operational_ok"] else "확인 필요",
                UI_SUCCESS if report["operational_ok"] else UI_DANGER,
            ),
            ("누락 파일", f"{len(report['missing_files'])}개", UI_DANGER if report["missing_files"] else UI_SUCCESS),
            ("고아 파일", f"{len(report['orphan_files'])}개", UI_WARNING if report["orphan_files"] else UI_SUCCESS),
            ("중복 그룹", f"{len(report['duplicate_groups'])}개", UI_WARNING if report["duplicate_groups"] else UI_SUCCESS),
        ]
        for index, (title, value, color) in enumerate(summary_items):
            card = ctk.CTkFrame(
                self.maintenance_summary_frame,
                fg_color=UI_SURFACE,
                corner_radius=14,
                border_width=1,
                border_color=UI_BORDER,
            )
            card.grid(row=0, column=index, padx=8, pady=10, sticky="ew")
            ctk.CTkLabel(card, text=title, text_color=UI_SUBTLE_TEXT).pack(anchor="w", padx=12, pady=(10, 2))
            ctk.CTkLabel(
                card,
                text=value,
                text_color=color,
                font=ctk.CTkFont(size=18, weight="bold"),
            ).pack(anchor="w", padx=12, pady=(0, 10))

        row = 0
        row = self.add_maintenance_info_section(report, row)
        row = self.add_operational_checks_section(report["operational_checks"], row)
        row = self.add_missing_files_section(report["missing_files"], row)
        row = self.add_orphan_files_section(report["orphan_files"], row)
        self.add_duplicate_files_section(report["duplicate_groups"], row)

    def add_maintenance_info_section(self, report: dict, row: int) -> int:
        section = self.make_maintenance_section(
            row,
            "기본 점검",
            f"점검 시각: {report['created_at'].strftime('%Y-%m-%d %H:%M:%S')}",
        )
        details = [
            f"DB 파일: {report['db_path']}",
            f"이미지 폴더: {report['images_dir']}",
            f"첨부 폴더: {report['attachments_dir']}",
            f"DB 파일 참조: {report['stored_reference_count']}개",
            f"첨부 폴더 실제 파일: {report['archive_file_count']}개",
        ]
        if report["db_ok"]:
            details.append("SQLite 무결성 검사: 정상")
        else:
            details.append("SQLite 무결성 검사: 확인 필요")
            details.extend(f"- {message}" for message in report["integrity_messages"])
        ctk.CTkLabel(section, text="\n".join(details), justify="left", anchor="w").pack(
            fill="x",
            padx=12,
            pady=(0, 12),
        )
        return row + 1

    def add_operational_checks_section(self, checks: list[dict], row: int) -> int:
        section = self.make_maintenance_section(
            row,
            "실사용 QA",
            "오늘 바로 기록, 첨부, 내보내기, 백업을 해도 되는지 확인합니다.",
        )
        if not checks:
            ctk.CTkLabel(
                section,
                text="실사용 점검 항목이 없습니다.",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 12))
            return row + 1

        color_by_level = {
            "ok": UI_SUCCESS,
            "warning": UI_WARNING,
            "danger": UI_DANGER,
        }
        for check in checks:
            item = ctk.CTkFrame(
                section,
                fg_color=UI_SURFACE,
                corner_radius=10,
                border_width=1,
                border_color=UI_BORDER,
            )
            item.pack(fill="x", padx=12, pady=(0, 8))
            item.grid_columnconfigure(0, weight=1)

            status_color = color_by_level.get(check["level"], UI_SUBTLE_TEXT)
            ctk.CTkLabel(
                item,
                text=check["label"],
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w",
            ).grid(row=0, column=0, padx=10, pady=(8, 2), sticky="ew")
            ctk.CTkLabel(
                item,
                text=check["status"],
                text_color=status_color,
                anchor="e",
            ).grid(row=0, column=1, padx=10, pady=(8, 2), sticky="e")

            ctk.CTkLabel(
                item,
                text=check["details"],
                text_color=UI_SUBTLE_TEXT,
                justify="left",
                anchor="w",
            ).grid(row=1, column=0, columnspan=2, padx=10, pady=(0, 4), sticky="ew")
            if check.get("level") != "ok" and check.get("action"):
                ctk.CTkLabel(
                    item,
                    text=f"해결: {check['action']}",
                    text_color=UI_TEXT,
                    justify="left",
                    anchor="w",
                ).grid(row=2, column=0, columnspan=2, padx=10, pady=(0, 8), sticky="ew")

        return row + 1

    def add_missing_files_section(self, missing_files: list[dict], row: int) -> int:
        section = self.make_maintenance_section(
            row,
            "누락 파일",
            "DB에는 기록되어 있지만 실제 파일이 없는 항목입니다.",
        )
        if not missing_files:
            ctk.CTkLabel(
                section,
                text="누락된 첨부 파일이 없습니다.",
                text_color=UI_SUCCESS,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 12))
            return row + 1

        for reference in missing_files[:100]:
            item = ctk.CTkFrame(section)
            item.pack(fill="x", padx=12, pady=(0, 8))
            item.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                item,
                text=(
                    f"{reference['owner_label']}\n"
                    f"{reference['display_name']} / {reference['column']}\n"
                    f"{reference['path']}"
                ),
                justify="left",
                anchor="w",
            ).grid(row=0, column=0, padx=10, pady=8, sticky="ew")
            ctk.CTkButton(
                item,
                text="다시 지정",
                width=92,
                command=lambda selected=reference: self.relink_missing_file(selected),
            ).grid(row=0, column=1, padx=10, pady=8)

        if len(missing_files) > 100:
            ctk.CTkLabel(
                section,
                text=f"나머지 {len(missing_files) - 100}개는 목록이 너무 길어 생략했습니다.",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 12))
        return row + 1

    def add_orphan_files_section(self, orphan_files: list[dict], row: int) -> int:
        section = self.make_maintenance_section(
            row,
            "고아 파일",
            "첨부 폴더 안에는 있지만 DB 어디에도 연결되지 않은 파일입니다.",
        )
        if not orphan_files:
            ctk.CTkLabel(
                section,
                text="연결되지 않은 고아 파일이 없습니다.",
                text_color=UI_SUCCESS,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 12))
            return row + 1

        for file_info in orphan_files[:100]:
            file_path = file_info["path"]
            item = ctk.CTkFrame(section)
            item.pack(fill="x", padx=12, pady=(0, 8))
            item.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                item,
                text=f"{file_path}\n{self.format_file_size(file_info['size'])}",
                justify="left",
                anchor="w",
            ).grid(row=0, column=0, padx=10, pady=8, sticky="ew")
            ctk.CTkButton(
                item,
                text="폴더 열기",
                width=86,
                fg_color=UI_SECONDARY,
                hover_color=UI_SECONDARY_HOVER,
                command=lambda selected=file_path: self.open_file_parent(selected),
            ).grid(row=0, column=1, padx=(10, 6), pady=8)
            ctk.CTkButton(
                item,
                text="삭제",
                width=72,
                fg_color=UI_DANGER,
                hover_color=UI_DANGER_HOVER,
                command=lambda selected=file_path: self.delete_orphan_file(selected),
            ).grid(row=0, column=2, padx=(6, 10), pady=8)

        if len(orphan_files) > 100:
            ctk.CTkLabel(
                section,
                text=f"나머지 {len(orphan_files) - 100}개는 목록이 너무 길어 생략했습니다.",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 12))
        return row + 1

    def add_duplicate_files_section(self, duplicate_groups: list[dict], row: int) -> int:
        section = self.make_maintenance_section(
            row,
            "중복 파일",
            "크기와 SHA-256 해시가 같은 파일 그룹입니다. 삭제는 직접 확인 후 진행하세요.",
        )
        if not duplicate_groups:
            ctk.CTkLabel(
                section,
                text="중복 파일 그룹이 없습니다.",
                text_color=UI_SUCCESS,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 12))
            return row + 1

        for group_index, group in enumerate(duplicate_groups[:50], start=1):
            item = ctk.CTkFrame(section)
            item.pack(fill="x", padx=12, pady=(0, 8))
            item.grid_columnconfigure(0, weight=1)
            file_lines = "\n".join(str(path) for path in group["files"])
            ctk.CTkLabel(
                item,
                text=(
                    f"그룹 {group_index} / {len(group['files'])}개 / "
                    f"{self.format_file_size(group['size'])}\n{file_lines}"
                ),
                justify="left",
                anchor="w",
            ).grid(row=0, column=0, padx=10, pady=8, sticky="ew")
            ctk.CTkButton(
                item,
                text="폴더 열기",
                width=86,
                fg_color=UI_SECONDARY,
                hover_color=UI_SECONDARY_HOVER,
                command=lambda selected=group["files"][0]: self.open_file_parent(selected),
            ).grid(row=0, column=1, padx=10, pady=8)

        if len(duplicate_groups) > 50:
            ctk.CTkLabel(
                section,
                text=f"나머지 {len(duplicate_groups) - 50}개 그룹은 목록이 너무 길어 생략했습니다.",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 12))
        return row + 1

    def make_maintenance_section(self, row: int, title: str, subtitle: str) -> ctk.CTkFrame:
        section = ctk.CTkFrame(
            self.maintenance_detail_frame,
            fg_color=UI_PANEL,
            corner_radius=12,
            border_width=1,
            border_color=UI_BORDER,
        )
        section.grid(row=row, column=0, padx=8, pady=(0, 12), sticky="ew")
        section.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            section,
            text=title,
            font=ctk.CTkFont(size=17, weight="bold"),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(12, 2))
        ctk.CTkLabel(
            section,
            text=subtitle,
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).pack(fill="x", padx=12, pady=(0, 10))
        return section

    def relink_missing_file(self, reference: dict) -> None:
        selected_file = filedialog.askopenfilename(
            parent=self.maintenance_window,
            title="누락된 파일 다시 지정",
            filetypes=[
                ("Common files", "*.jpg *.jpeg *.png *.gif *.bmp *.webp *.pdf *.doc *.docx *.xls *.xlsx *.ppt *.pptx *.txt"),
                ("Images", "*.jpg *.jpeg *.png *.gif *.bmp *.webp"),
                ("PDF", "*.pdf"),
                ("All files", "*.*"),
            ],
        )
        if not selected_file:
            return

        source_path = Path(selected_file)
        if not source_path.exists() or not source_path.is_file():
            messagebox.showwarning("파일 없음", "선택한 파일을 찾을 수 없습니다.")
            return

        try:
            new_path = self.copy_relinked_file_to_archive(source_path, reference)
            self.db.update_file_reference(
                reference["table"],
                int(reference["record_id"]),
                reference["column"],
                new_path,
            )
            self.refresh_current_detail_after_file_change()
            messagebox.showinfo("경로 복구", "누락 파일 경로를 새 파일로 연결했습니다.")
            self.run_maintenance_scan()
        except Exception as exc:
            messagebox.showerror("경로 복구 실패", str(exc))

    def copy_relinked_file_to_archive(self, source_path: Path, reference: dict) -> Path:
        target_root = (
            IMAGES_DIR
            if reference["table"] == "case_images" and reference["column"] == "file_path"
            else ATTACHMENTS_DIR
        )
        target_root.mkdir(parents=True, exist_ok=True)

        try:
            if source_path.resolve().is_relative_to(target_root.resolve()):
                return source_path
        except OSError:
            pass

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_suffix = uuid.uuid4().hex[:8]
        extension = source_path.suffix.lower()
        destination_name = (
            f"relinked_{reference['table']}_{reference['record_id']}_"
            f"{reference['column']}_{timestamp}_{unique_suffix}{extension}"
        )
        destination_path = target_root / destination_name
        shutil.copy2(source_path, destination_path)
        return destination_path

    def delete_orphan_file(self, file_path: Path) -> None:
        if not messagebox.askyesno(
            "고아 파일 삭제",
            f"DB에 연결되지 않은 파일을 삭제할까요?\n\n{file_path}",
        ):
            return

        deleted_count = self.delete_archived_files([file_path])
        if deleted_count:
            messagebox.showinfo("삭제 완료", "고아 파일을 삭제했습니다.")
        else:
            messagebox.showwarning("삭제 실패", "파일을 삭제하지 못했습니다.")
        self.run_maintenance_scan()

    def open_file_parent(self, file_path: Path) -> None:
        try:
            os.startfile(str(file_path.parent))
        except OSError as exc:
            messagebox.showerror("폴더 열기 실패", str(exc))

    def refresh_current_detail_after_file_change(self) -> None:
        if self.selected_item:
            self.show_item(self.selected_item)
        self.refresh_results()

    def refresh_maintenance_window_if_open(self) -> None:
        if self.maintenance_window is not None and self.maintenance_window.winfo_exists():
            if self.maintenance_report:
                self.run_maintenance_scan()
            else:
                self.render_maintenance_empty_state()
            self.apply_tailwind_widget_styles(self.maintenance_window)

    @staticmethod
    def format_file_size(size: int) -> str:
        value = float(size)
        for unit in ("B", "KB", "MB", "GB"):
            if value < 1024 or unit == "GB":
                return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
            value /= 1024
        return f"{size} B"

    def open_settings_window(self) -> None:
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.bring_popup_to_front(self.settings_window)
            return

        self.settings_window = ctk.CTkToplevel(self)
        self.settings_window.title("설정")
        self.settings_window.geometry("860x780")
        self.settings_window.minsize(760, 680)
        self.style_popup_window(self.settings_window)
        self.settings_window.transient(self)
        self.settings_window.protocol("WM_DELETE_WINDOW", self.close_settings_window)

        self.settings_db_path_var = StringVar(value=str(DB_PATH))
        self.settings_attachments_dir_var = StringVar(value=str(ATTACHMENTS_DIR))
        self.settings_auto_backup_days_var = StringVar(value=str(AUTO_BACKUP_INTERVAL_DAYS))
        self.settings_auto_save_seconds_var = StringVar(
            value=str(max(10, AUTO_SAVE_INTERVAL_MS // 1000))
        )
        self.settings_auto_lock_minutes_var = StringVar(
            value=str(self.security_auto_lock_seconds // 60)
        )

        container = ctk.CTkFrame(
            self.settings_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        container.pack(fill="both", expand=True, padx=24, pady=24)
        container.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            container,
            text="설정",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=UI_TEXT,
        ).grid(row=0, column=0, columnspan=3, sticky="w")

        ctk.CTkLabel(
            container,
            text="저장 위치를 변경하면 기존 파일은 새 위치로 복사되고 원본은 그대로 남습니다.",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=1, column=0, columnspan=3, pady=(6, 18), sticky="ew")

        self.add_settings_path_row(
            container,
            row=2,
            label="SQLite DB 저장 위치",
            variable=self.settings_db_path_var,
            command=self.browse_settings_db_path,
        )
        self.add_settings_path_row(
            container,
            row=3,
            label="첨부 파일 저장 폴더",
            variable=self.settings_attachments_dir_var,
            command=self.browse_settings_attachments_dir,
        )

        ctk.CTkLabel(container, text="자동 백업 주기").grid(
            row=4, column=0, padx=(0, 12), pady=10, sticky="w"
        )
        ctk.CTkEntry(
            container,
            textvariable=self.settings_auto_backup_days_var,
            width=120,
        ).grid(row=4, column=1, pady=10, sticky="w")
        ctk.CTkLabel(
            container,
            text="일 단위, 0이면 자동 백업 끄기",
            text_color=UI_SUBTLE_TEXT,
        ).grid(row=4, column=2, padx=(10, 0), pady=10, sticky="w")

        ctk.CTkLabel(container, text="자동 임시저장 간격").grid(
            row=5, column=0, padx=(0, 12), pady=10, sticky="w"
        )
        ctk.CTkEntry(
            container,
            textvariable=self.settings_auto_save_seconds_var,
            width=120,
        ).grid(row=5, column=1, pady=10, sticky="w")
        ctk.CTkLabel(
            container,
            text="초 단위, 최소 10초",
            text_color=UI_SUBTLE_TEXT,
        ).grid(row=5, column=2, padx=(10, 0), pady=10, sticky="w")

        ctk.CTkLabel(container, text="자동 잠금 시간").grid(
            row=6, column=0, padx=(0, 12), pady=10, sticky="w"
        )
        ctk.CTkEntry(
            container,
            textvariable=self.settings_auto_lock_minutes_var,
            width=120,
        ).grid(row=6, column=1, pady=10, sticky="w")
        ctk.CTkLabel(
            container,
            text="분 단위, 0이면 자동 잠금 끄기",
            text_color=UI_SUBTLE_TEXT,
        ).grid(row=6, column=2, padx=(10, 0), pady=10, sticky="w")

        ctk.CTkLabel(
            container,
            text=f"설정 파일: {APP_CONFIG_PATH}",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=7, column=0, columnspan=3, pady=(14, 10), sticky="ew")

        security_section = ctk.CTkFrame(
            container,
            fg_color=UI_PANEL,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        security_section.grid(row=8, column=0, columnspan=3, pady=(8, 10), sticky="ew")
        security_section.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            security_section,
            text="보안",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, columnspan=3, padx=12, pady=(12, 4), sticky="ew")
        if not self.security_lock_enabled:
            security_status = "비밀번호 잠금 꺼짐"
        elif self.password_is_configured():
            security_status = "비밀번호 잠금 사용 중"
        else:
            security_status = "비밀번호 미설정"
        password_action_text = (
            "비밀번호 변경" if self.password_is_configured() else "비밀번호 설정"
        )
        disable_lock_state = (
            "normal" if self.security_lock_enabled and self.password_is_configured() else "disabled"
        )
        ctk.CTkLabel(
            security_section,
            text=security_status,
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=1, column=0, padx=12, pady=(4, 12), sticky="ew")
        ctk.CTkButton(
            security_section,
            text=password_action_text,
            height=34,
            command=self.open_password_change_window,
        ).grid(row=1, column=1, padx=8, pady=(4, 12), sticky="ew")
        ctk.CTkButton(
            security_section,
            text="비밀번호 잠금 끄기",
            height=34,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            state=disable_lock_state,
            command=self.disable_password_lock,
        ).grid(row=1, column=2, padx=(0, 12), pady=(4, 12), sticky="ew")

        tool_section = ctk.CTkFrame(
            container,
            fg_color=UI_PANEL,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        tool_section.grid(row=9, column=0, columnspan=3, pady=(8, 10), sticky="ew")
        tool_section.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            tool_section,
            text="도구",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, columnspan=3, padx=12, pady=(12, 4), sticky="ew")

        tool_buttons = [
            ("휴지통", self.open_trash_window),
            ("백업하기", self.backup_archive),
            ("백업 목록", self.open_backup_manager_window),
            ("복원하기", self.restore_archive),
            ("PC 이전", self.open_migration_window),
            ("모바일 내보내기", self.export_mobile_package),
            ("점검", self.open_maintenance_window),
            ("태그 관리", self.open_tag_manager),
            ("내보내기", self.open_export_window),
        ]
        for index, (label, command) in enumerate(tool_buttons):
            button_options = {
                "text": label,
                "height": 34,
                "command": command,
            }
            if label != "백업하기":
                button_options.update(
                    {
                        "fg_color": UI_SECONDARY,
                        "hover_color": UI_SECONDARY_HOVER,
                    }
                )
            ctk.CTkButton(
                tool_section,
                **button_options,
            ).grid(
                row=1 + index // 3,
                column=index % 3,
                padx=10,
                pady=(6, 10 if index >= 3 else 4),
                sticky="ew",
            )

        app_section = ctk.CTkFrame(
            container,
            fg_color=UI_PANEL,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        app_section.grid(row=10, column=0, columnspan=3, pady=(8, 10), sticky="ew")
        app_section.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            app_section,
            text="앱 정보",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, padx=12, pady=(12, 2), sticky="ew")
        ctk.CTkLabel(
            app_section,
            text=f"{APP_NAME} v{APP_VERSION} · {APP_RELEASE_DATE}",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=1, column=0, padx=12, pady=(0, 12), sticky="ew")
        ctk.CTkButton(
            app_section,
            text="About",
            height=34,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_about_window,
        ).grid(row=1, column=1, padx=8, pady=(0, 12), sticky="ew")
        ctk.CTkButton(
            app_section,
            text="업데이트 기록",
            height=34,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_update_history_window,
        ).grid(row=1, column=2, padx=(0, 12), pady=(0, 12), sticky="ew")

        button_row = ctk.CTkFrame(container, fg_color="transparent")
        button_row.grid(row=11, column=0, columnspan=3, pady=(16, 0), sticky="e")

        ctk.CTkButton(
            button_row,
            text="취소",
            width=92,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.close_settings_window,
        ).grid(row=0, column=0, padx=(0, 8))
        ctk.CTkButton(
            button_row,
            text="저장",
            width=104,
            command=self.save_settings_from_window,
        ).grid(row=0, column=1)

    def add_settings_path_row(
        self,
        parent: ctk.CTkFrame,
        row: int,
        label: str,
        variable: StringVar,
        command,
    ) -> None:
        ctk.CTkLabel(parent, text=label).grid(
            row=row, column=0, padx=(0, 12), pady=10, sticky="w"
        )
        ctk.CTkEntry(parent, textvariable=variable).grid(
            row=row, column=1, pady=10, sticky="ew"
        )
        ctk.CTkButton(parent, text="찾기", width=76, command=command).grid(
            row=row, column=2, padx=(10, 0), pady=10
        )

    def browse_settings_db_path(self) -> None:
        current_path = Path(self.settings_db_path_var.get() or str(DB_PATH))
        initial_dir = current_path.parent if current_path.parent.exists() else Path.home()
        selected_file = filedialog.asksaveasfilename(
            parent=self.settings_window,
            title="SQLite DB 저장 위치 선택",
            initialdir=str(initial_dir),
            initialfile=current_path.name or "dental_archive.db",
            defaultextension=".db",
            filetypes=[
                ("SQLite DB", "*.db"),
                ("All files", "*.*"),
            ],
        )
        if selected_file:
            self.settings_db_path_var.set(selected_file)

    def browse_settings_attachments_dir(self) -> None:
        current_dir = Path(self.settings_attachments_dir_var.get() or str(ATTACHMENTS_DIR))
        initial_dir = current_dir if current_dir.exists() else Path.home()
        selected_dir = filedialog.askdirectory(
            parent=self.settings_window,
            title="첨부 파일 저장 폴더 선택",
            initialdir=str(initial_dir),
        )
        if selected_dir:
            self.settings_attachments_dir_var.set(selected_dir)

    def close_settings_window(self) -> None:
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.destroy()
        self.settings_window = None

    def save_settings_from_window(self) -> None:
        try:
            new_db_path = self.get_settings_path(
                self.settings_db_path_var.get(),
                "SQLite DB 저장 위치",
            )
            if new_db_path.suffix == "":
                new_db_path = new_db_path.with_suffix(".db")
            new_attachments_dir = self.get_settings_path(
                self.settings_attachments_dir_var.get(),
                "첨부 파일 저장 폴더",
            )
            auto_backup_days = self.get_settings_int(
                self.settings_auto_backup_days_var.get(),
                "자동 백업 주기",
                minimum=0,
            )
            auto_save_seconds = self.get_settings_int(
                self.settings_auto_save_seconds_var.get(),
                "자동 임시저장 간격",
                minimum=10,
            )
            auto_lock_minutes = self.get_settings_int(
                self.settings_auto_lock_minutes_var.get(),
                "자동 잠금 시간",
                minimum=0,
            )
        except ValueError as exc:
            messagebox.showwarning("설정 확인", str(exc))
            return

        db_changed = not self.paths_equal(DB_PATH, new_db_path)
        attachments_changed = not self.paths_equal(ATTACHMENTS_DIR, new_attachments_dir)

        if new_db_path.exists() and new_db_path.is_dir():
            messagebox.showwarning("설정 확인", "DB 저장 위치는 폴더가 아니라 .db 파일이어야 합니다.")
            return
        if new_attachments_dir.exists() and not new_attachments_dir.is_dir():
            messagebox.showwarning("설정 확인", "첨부 파일 저장 위치는 폴더여야 합니다.")
            return
        if attachments_changed and ATTACHMENTS_DIR.exists() and self.path_is_inside(
            new_attachments_dir,
            ATTACHMENTS_DIR,
        ):
            messagebox.showwarning(
                "설정 확인",
                "새 첨부 폴더는 현재 첨부 폴더 안쪽으로 지정할 수 없습니다.",
            )
            return
        if db_changed and new_db_path.exists():
            if not messagebox.askyesno(
                "DB 파일 덮어쓰기",
                (
                    "선택한 위치에 이미 DB 파일이 있습니다.\n"
                    "현재 DB를 그 위치로 복사하면서 기존 파일을 덮어쓸까요?"
                ),
            ):
                return
        if db_changed or attachments_changed:
            if not messagebox.askyesno(
                "설정 변경 확인",
                (
                    "저장 위치가 변경됩니다.\n"
                    "현재 DB와 첨부 파일은 새 위치로 복사하고 원본은 그대로 둡니다.\n\n"
                    "진행할까요?"
                ),
            ):
                return

        try:
            self.apply_app_settings(
                new_db_path,
                new_attachments_dir,
                auto_backup_days,
                auto_save_seconds,
                auto_lock_minutes,
            )
        except Exception as exc:
            messagebox.showerror("설정 저장 실패", str(exc))
            return

        self.close_settings_window()
        messagebox.showinfo("설정 저장", "설정을 저장했습니다.")

    def apply_app_settings(
        self,
        new_db_path: Path,
        new_attachments_dir: Path,
        auto_backup_days: int,
        auto_save_seconds: int,
        auto_lock_minutes: int,
    ) -> None:
        global APP_CONFIG

        previous_config = dict(self.app_config)
        old_db_path = DB_PATH
        old_attachments_dir = ATTACHMENTS_DIR
        db_changed = not self.paths_equal(old_db_path, new_db_path)
        attachments_changed = not self.paths_equal(old_attachments_dir, new_attachments_dir)

        new_config = dict(self.app_config)
        new_config["db_path"] = str(new_db_path)
        new_config["attachments_dir"] = str(new_attachments_dir)
        new_config["auto_backup_days"] = auto_backup_days
        new_config["auto_save_seconds"] = auto_save_seconds

        db_closed = False
        try:
            if attachments_changed:
                self.copy_storage_folder_contents(old_attachments_dir, new_attachments_dir)

            if db_changed:
                self.db.conn.commit()
                self.db.close()
                db_closed = True
                new_db_path.parent.mkdir(parents=True, exist_ok=True)
                if old_db_path.exists():
                    shutil.copy2(old_db_path, new_db_path)

            configure_storage_paths(new_config)
            DB_PATH.parent.mkdir(parents=True, exist_ok=True)
            IMAGES_DIR.mkdir(parents=True, exist_ok=True)
            ATTACHMENTS_DIR.mkdir(parents=True, exist_ok=True)
            EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

            if db_changed:
                self.db = ArchiveDatabase(DB_PATH)
                db_closed = False

            if attachments_changed:
                self.db.rewrite_stored_file_paths(old_attachments_dir, ATTACHMENTS_DIR)

            save_app_config(new_config)
            APP_CONFIG = dict(new_config)
            self.app_config = dict(new_config)
        except Exception:
            if db_closed:
                configure_storage_paths(previous_config)
                self.db = ArchiveDatabase(DB_PATH)
            raise

        self.reschedule_auto_save()
        self.reschedule_auto_backup_check()
        self.set_auto_lock_seconds(auto_lock_minutes * 60)
        self.refresh_after_storage_settings_change()

    def refresh_after_storage_settings_change(self) -> None:
        self.sync_main_categories()
        self.sync_clinical_subcategories()
        if hasattr(self, "input_tabs"):
            self.rebuild_input_tabs()
        self.refresh_results()
        self.refresh_draft_status_labels()
        self.refresh_category_manager_if_open()
        self.refresh_tag_manager_if_open()
        self.refresh_trash_window_if_open()
        self.refresh_learning_dashboard_if_open()
        self.refresh_maintenance_window_if_open()

    @staticmethod
    def get_settings_path(path_text: str, label: str) -> Path:
        cleaned = (path_text or "").strip().strip('"')
        if not cleaned:
            raise ValueError(f"{label}를 입력해 주세요.")
        return Path(cleaned).expanduser()

    @staticmethod
    def get_settings_int(value_text: str, label: str, minimum: int) -> int:
        try:
            value = int((value_text or "").strip())
        except ValueError as exc:
            raise ValueError(f"{label}은 숫자로 입력해 주세요.") from exc
        if value < minimum:
            raise ValueError(f"{label}은 {minimum} 이상이어야 합니다.")
        return value

    @staticmethod
    def paths_equal(left: Path, right: Path) -> bool:
        try:
            return left.resolve() == right.resolve()
        except OSError:
            return left.absolute() == right.absolute()

    @staticmethod
    def path_is_inside(path: Path, parent: Path) -> bool:
        try:
            path.resolve().relative_to(parent.resolve())
            return True
        except (OSError, ValueError):
            return False

    def copy_storage_folder_contents(self, source_dir: Path, target_dir: Path) -> int:
        target_dir.mkdir(parents=True, exist_ok=True)
        if not source_dir.exists():
            return 0

        copied_count = 0
        for source_path in source_dir.rglob("*"):
            if not source_path.is_file():
                continue
            relative_path = source_path.relative_to(source_dir)
            target_path = target_dir / relative_path
            if self.paths_equal(source_path, target_path):
                continue
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_path, target_path)
            copied_count += 1
        return copied_count

    def open_migration_window(self) -> None:
        if self.migration_window is not None and self.migration_window.winfo_exists():
            self.bring_popup_to_front(self.migration_window)
            return

        self.migration_window = ctk.CTkToplevel(self)
        self.migration_window.title("PC 이전 마법사")
        self.migration_window.geometry("860x560")
        self.migration_window.minsize(760, 500)
        self.style_popup_window(self.migration_window)
        self.migration_window.transient(self)
        self.migration_window.protocol("WM_DELETE_WINDOW", self.close_migration_window)

        container = ctk.CTkFrame(
            self.migration_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        container.pack(fill="both", expand=True, padx=24, pady=24)
        container.grid_columnconfigure((0, 1), weight=1)
        container.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            container,
            text="PC 이전 마법사",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, columnspan=2, padx=16, pady=(16, 4), sticky="ew")
        ctk.CTkLabel(
            container,
            text=(
                "기록, 이미지, 첨부 파일, 내보내기 폴더를 하나의 ZIP으로 묶고 "
                "새 PC에서 다시 가져옵니다."
            ),
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=1, column=0, columnspan=2, padx=16, pady=(0, 16), sticky="ew")

        export_card = self.build_migration_card(
            container,
            row=2,
            column=0,
            title="1. 이 PC에서 내보내기",
            description=(
                "현재 PC의 DB, 이미지, 첨부 파일, 내보내기 파일을 "
                "이전 패키지 ZIP으로 저장합니다."
            ),
            button_text="이전 패키지 만들기",
            command=self.export_migration_package,
            primary=True,
        )
        export_card.grid(row=2, column=0, padx=(16, 8), pady=(0, 16), sticky="nsew")

        import_card = self.build_migration_card(
            container,
            row=2,
            column=1,
            title="2. 새 PC에서 가져오기",
            description=(
                "이전 패키지 ZIP을 선택해 현재 앱 저장 위치로 복원합니다. "
                "진행 전 현재 상태를 안전 패키지로 먼저 보관합니다."
            ),
            button_text="패키지 가져오기",
            command=self.import_migration_package,
            primary=False,
        )
        import_card.grid(row=2, column=1, padx=(8, 16), pady=(0, 16), sticky="nsew")

        path_text = (
            f"현재 DB: {DB_PATH}\n"
            f"이미지: {IMAGES_DIR}\n"
            f"첨부 파일: {ATTACHMENTS_DIR}\n"
            f"내보내기: {EXPORTS_DIR}"
        )
        ctk.CTkLabel(
            container,
            text=path_text,
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
            justify="left",
        ).grid(row=3, column=0, columnspan=2, padx=16, pady=(0, 14), sticky="ew")

        button_row = ctk.CTkFrame(container, fg_color="transparent")
        button_row.grid(row=4, column=0, columnspan=2, padx=16, pady=(0, 16), sticky="e")
        ctk.CTkButton(
            button_row,
            text="닫기",
            width=96,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.close_migration_window,
        ).grid(row=0, column=0)

    def build_migration_card(
        self,
        parent: ctk.CTkFrame,
        row: int,
        column: int,
        title: str,
        description: str,
        button_text: str,
        command,
        primary: bool,
    ) -> ctk.CTkFrame:
        card = ctk.CTkFrame(
            parent,
            fg_color=UI_PANEL,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")
        ctk.CTkLabel(
            card,
            text=description,
            text_color=UI_SUBTLE_TEXT,
            anchor="nw",
            justify="left",
            wraplength=330,
        ).grid(row=1, column=0, padx=16, pady=(0, 16), sticky="nsew")

        button_options = {
            "text": button_text,
            "height": 38,
            "command": command,
        }
        if not primary:
            button_options.update(
                {
                    "fg_color": UI_SECONDARY,
                    "hover_color": UI_SECONDARY_HOVER,
                }
            )
        ctk.CTkButton(card, **button_options).grid(
            row=2,
            column=0,
            padx=16,
            pady=(0, 16),
            sticky="ew",
        )
        return card

    def close_migration_window(self) -> None:
        if self.migration_window is not None and self.migration_window.winfo_exists():
            self.migration_window.destroy()
        self.migration_window = None

    def get_default_migration_package_path(self, prefix: str = "DentalArchive_Transfer") -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return Path.home() / "Desktop" / f"{prefix}_{timestamp}.zip"

    def export_migration_package(self) -> None:
        default_path = self.get_default_migration_package_path()
        selected_file = filedialog.asksaveasfilename(
            parent=self.migration_window,
            title="이전 패키지 저장",
            initialdir=str(default_path.parent),
            initialfile=default_path.name,
            defaultextension=".zip",
            filetypes=[
                ("Dental Archive 이전 패키지", "*.zip"),
                ("All files", "*.*"),
            ],
        )
        if not selected_file:
            return

        package_path = Path(selected_file)
        if package_path.suffix.lower() != ".zip":
            package_path = package_path.with_suffix(".zip")

        try:
            package_path = self.create_migration_package(package_path)
            inspection = self.inspect_backup_zip(package_path)
            messagebox.showinfo(
                "이전 패키지 생성 완료",
                (
                    "새 PC로 옮길 이전 패키지를 만들었습니다.\n\n"
                    f"파일:\n{package_path}\n\n"
                    f"이미지 {inspection['image_count']}개 · "
                    f"첨부 {inspection['attachment_count']}개 · "
                    f"내보내기 {inspection.get('export_count', 0)}개"
                ),
            )
        except Exception as exc:
            messagebox.showerror("이전 패키지 생성 실패", str(exc))

    def import_migration_package(self) -> None:
        initial_dir = Path.home() / "Desktop"
        selected_file = filedialog.askopenfilename(
            parent=self.migration_window,
            title="가져올 이전 패키지 선택",
            initialdir=str(initial_dir),
            filetypes=[
                ("Dental Archive ZIP", "*.zip"),
                ("All files", "*.*"),
            ],
        )
        if not selected_file:
            return

        package_path = Path(selected_file)
        try:
            self.validate_backup_zip(package_path)
            inspection = self.inspect_backup_zip(package_path)
        except Exception as exc:
            messagebox.showerror("가져오기 불가", str(exc))
            return

        package_label = inspection.get("package_label") or "Dental Archive ZIP"
        confirmed = messagebox.askyesno(
            "PC 이전 가져오기 확인",
            (
                f"선택한 {package_label} 내용을 현재 앱 저장 위치로 가져옵니다.\n\n"
                "현재 DB, 이미지, 첨부 파일은 패키지 내용으로 교체됩니다.\n"
                "내보내기 폴더는 패키지에 포함된 경우 함께 복원됩니다.\n"
                "진행 전 현재 상태를 안전 이전 패키지로 먼저 보관합니다.\n\n"
                f"선택한 파일:\n{package_path}\n\n"
                "가져올까요?"
            ),
        )
        if not confirmed:
            return

        try:
            safety_path = self.get_backup_dir() / (
                f"pre_migration_import_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            )
            safety_package_path = self.create_migration_package(safety_path)
            self.restore_from_migration_package(package_path)
            self.reset_after_restore()
            self.refresh_backup_manager_if_open()
            messagebox.showinfo(
                "가져오기 완료",
                (
                    "이전 패키지를 현재 PC로 가져왔습니다.\n\n"
                    f"가져오기 전 안전 패키지:\n{safety_package_path}"
                ),
            )
        except Exception as exc:
            messagebox.showerror("가져오기 실패", str(exc))

    def create_migration_package(self, package_path: Path) -> Path:
        self.db.conn.commit()
        package_path = package_path.expanduser()
        package_path.parent.mkdir(parents=True, exist_ok=True)
        if package_path.exists():
            package_path.unlink()

        snapshot_path = self.create_database_snapshot()
        manifest = self.build_migration_manifest()
        try:
            with zipfile.ZipFile(package_path, "w", zipfile.ZIP_DEFLATED) as zip_file:
                zip_file.writestr(
                    "migration_manifest.json",
                    json.dumps(manifest, ensure_ascii=False, indent=2),
                )
                zip_file.write(snapshot_path, arcname="dental_archive.db")
                self.write_directory_to_zip(
                    zip_file,
                    IMAGES_DIR,
                    Path("Images"),
                    skip_paths={package_path},
                )
                self.write_directory_to_zip(
                    zip_file,
                    ATTACHMENTS_DIR,
                    Path("Attachments"),
                    skip_paths={package_path},
                )
                self.write_directory_to_zip(
                    zip_file,
                    EXPORTS_DIR,
                    Path("Exports"),
                    skip_paths={package_path},
                )
                if APP_CONFIG_PATH.exists():
                    zip_file.write(
                        APP_CONFIG_PATH,
                        arcname=str(Path("Settings") / "dental_archive_settings.json"),
                    )
        finally:
            snapshot_path.unlink(missing_ok=True)

        return package_path

    def get_default_mobile_package_path(self, prefix: str = "DentalArchive_Mobile") -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return Path.home() / "Desktop" / f"{prefix}_{timestamp}.zip"

    def export_mobile_package(self) -> None:
        default_path = self.get_default_mobile_package_path()
        selected_file = filedialog.asksaveasfilename(
            parent=self.settings_window,
            title="모바일 보기용 패키지 저장",
            initialdir=str(default_path.parent),
            initialfile=default_path.name,
            defaultextension=".zip",
            filetypes=[
                ("Dental Archive 모바일 패키지", "*.zip"),
                ("All files", "*.*"),
            ],
        )
        if not selected_file:
            return

        package_path = Path(selected_file)
        if package_path.suffix.lower() != ".zip":
            package_path = package_path.with_suffix(".zip")

        try:
            package_path = self.create_mobile_package(package_path)
            inspection = self.inspect_backup_zip(package_path)
            messagebox.showinfo(
                "모바일 패키지 생성 완료",
                (
                    "폰/태블릿 보기 전용 앱에서 가져올 패키지를 만들었습니다.\n\n"
                    f"파일:\n{package_path}\n\n"
                    f"이미지 {inspection['image_count']}개 · "
                    f"첨부 {inspection['attachment_count']}개"
                ),
            )
        except Exception as exc:
            messagebox.showerror("모바일 패키지 생성 실패", str(exc))

    def create_mobile_package(self, package_path: Path) -> Path:
        self.db.conn.commit()
        package_path = package_path.expanduser()
        package_path.parent.mkdir(parents=True, exist_ok=True)
        if package_path.exists():
            package_path.unlink()

        snapshot_path = self.create_database_snapshot()
        file_index = self.build_mobile_file_index()
        manifest = self.build_mobile_manifest(file_index)
        try:
            with zipfile.ZipFile(package_path, "w", zipfile.ZIP_DEFLATED) as zip_file:
                zip_file.writestr(
                    "mobile_manifest.json",
                    json.dumps(manifest, ensure_ascii=False, indent=2),
                )
                zip_file.writestr(
                    "mobile_file_index.json",
                    json.dumps(file_index, ensure_ascii=False, indent=2),
                )
                zip_file.write(snapshot_path, arcname="dental_archive.db")
                self.write_directory_to_zip(
                    zip_file,
                    IMAGES_DIR,
                    Path("Images"),
                    skip_paths={package_path},
                )
                self.write_directory_to_zip(
                    zip_file,
                    ATTACHMENTS_DIR,
                    Path("Attachments"),
                    skip_paths={package_path},
                )
        finally:
            snapshot_path.unlink(missing_ok=True)

        return package_path

    def build_mobile_manifest(self, file_index: list[dict]) -> dict:
        image_count = sum(1 for item in file_index if item["archive_path"].startswith("Images/"))
        attachment_count = sum(
            1 for item in file_index if item["archive_path"].startswith("Attachments/")
        )
        return {
            "package_type": "dental_archive_mobile_readonly",
            "readonly": True,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "app_name": APP_NAME,
            "app_version": APP_VERSION,
            "desktop_db_path": str(DB_PATH),
            "images_dir": str(IMAGES_DIR),
            "attachments_dir": str(ATTACHMENTS_DIR),
            "image_count": image_count,
            "attachment_count": attachment_count,
            "features": [
                "category_view",
                "search",
                "learning_stage_filter",
                "recent_items",
                "image_viewer",
                "document_open",
                "password_lock",
                "data_import",
            ],
        }

    def build_mobile_file_index(self) -> list[dict]:
        file_index: list[dict] = []
        self.add_mobile_file_index_entries(file_index, IMAGES_DIR, Path("Images"))
        self.add_mobile_file_index_entries(file_index, ATTACHMENTS_DIR, Path("Attachments"))
        return file_index

    def add_mobile_file_index_entries(
        self,
        file_index: list[dict],
        source_dir: Path,
        archive_root: Path,
    ) -> None:
        if not source_dir.exists():
            return

        for source_path in source_dir.rglob("*"):
            if not source_path.is_file():
                continue
            archive_path = archive_root / source_path.relative_to(source_dir)
            try:
                stat = source_path.stat()
                size = stat.st_size
                modified_at = datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds")
            except OSError:
                size = 0
                modified_at = ""
            original_path = str(source_path)
            file_index.append(
                {
                    "original_path": original_path,
                    "original_path_normalized": original_path.replace("\\", "/").lower(),
                    "archive_path": archive_path.as_posix(),
                    "size": size,
                    "modified_at": modified_at,
                }
            )

    def build_migration_manifest(self) -> dict:
        return {
            "package_type": "dental_archive_migration",
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "app_name": APP_NAME,
            "db_path": str(DB_PATH),
            "images_dir": str(IMAGES_DIR),
            "attachments_dir": str(ATTACHMENTS_DIR),
            "exports_dir": str(EXPORTS_DIR),
            "image_count": self.count_files_in_directory(IMAGES_DIR),
            "attachment_count": self.count_files_in_directory(ATTACHMENTS_DIR),
            "export_count": self.count_files_in_directory(EXPORTS_DIR),
        }

    @staticmethod
    def count_files_in_directory(directory: Path) -> int:
        if not directory.exists():
            return 0
        return sum(1 for path in directory.rglob("*") if path.is_file())

    def write_directory_to_zip(
        self,
        zip_file: zipfile.ZipFile,
        source_dir: Path,
        archive_root: Path,
        skip_paths: set[Path] | None = None,
    ) -> None:
        if not source_dir.exists():
            return

        skip_paths = skip_paths or set()
        for source_path in source_dir.rglob("*"):
            if not source_path.is_file():
                continue
            if any(self.paths_equal(source_path, skip_path) for skip_path in skip_paths):
                continue
            archive_name = archive_root / source_path.relative_to(source_dir)
            zip_file.write(source_path, arcname=str(archive_name))

    def backup_archive(self) -> None:
        try:
            backup_path = self.create_backup_zip("backup")
            self.refresh_backup_manager_if_open()
            messagebox.showinfo("백업 완료", f"백업 파일이 생성되었습니다.\n{backup_path}")
        except Exception as exc:
            messagebox.showerror("백업 실패", str(exc))

    def open_backup_manager_window(self) -> None:
        if self.backup_manager_window is not None and self.backup_manager_window.winfo_exists():
            self.bring_popup_to_front(self.backup_manager_window)
            self.refresh_backup_manager_window()
            return

        self.backup_manager_window = ctk.CTkToplevel(self)
        self.backup_manager_window.title("백업 목록")
        self.backup_manager_window.geometry("900x620")
        self.backup_manager_window.minsize(760, 520)
        self.style_popup_window(self.backup_manager_window)
        self.backup_manager_window.transient(self)
        self.backup_manager_window.protocol(
            "WM_DELETE_WINDOW",
            self.close_backup_manager_window,
        )

        container = ctk.CTkFrame(
            self.backup_manager_window,
            fg_color=UI_SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=UI_BORDER,
        )
        container.pack(fill="both", expand=True, padx=22, pady=22)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            container,
            text="백업 목록",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, padx=16, pady=(16, 4), sticky="ew")

        self.backup_manager_status_label = ctk.CTkLabel(
            container,
            text=f"저장 위치: {self.get_backup_dir()}",
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        )
        self.backup_manager_status_label.grid(
            row=1,
            column=0,
            padx=16,
            pady=(0, 12),
            sticky="ew",
        )

        action_row = ctk.CTkFrame(container, fg_color="transparent")
        action_row.grid(row=2, column=0, padx=16, pady=(0, 12), sticky="ew")
        action_row.grid_columnconfigure(4, weight=1)

        ctk.CTkButton(
            action_row,
            text="새 백업",
            width=90,
            command=self.backup_archive,
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")
        ctk.CTkButton(
            action_row,
            text="새로고침",
            width=90,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.refresh_backup_manager_window,
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")
        ctk.CTkButton(
            action_row,
            text="폴더 열기",
            width=90,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_backup_folder,
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")
        ctk.CTkButton(
            action_row,
            text="ZIP 선택 복원",
            width=110,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.restore_archive,
        ).grid(row=0, column=3, padx=(0, 6), sticky="w")

        self.backup_list_frame = ctk.CTkScrollableFrame(
            container,
            fg_color=UI_PANEL,
            corner_radius=12,
            border_width=1,
            border_color=UI_BORDER,
        )
        self.backup_list_frame.grid(row=3, column=0, padx=16, pady=(0, 16), sticky="nsew")
        self.backup_list_frame.grid_columnconfigure(0, weight=1)

        self.refresh_backup_manager_window()

    def close_backup_manager_window(self) -> None:
        if self.backup_manager_window is not None and self.backup_manager_window.winfo_exists():
            self.backup_manager_window.destroy()
        self.backup_manager_window = None

    def refresh_backup_manager_if_open(self) -> None:
        if self.backup_manager_window is not None and self.backup_manager_window.winfo_exists():
            self.refresh_backup_manager_window()

    def refresh_backup_manager_window(self) -> None:
        if self.backup_manager_window is None or not self.backup_manager_window.winfo_exists():
            return
        for child in self.backup_list_frame.winfo_children():
            child.destroy()

        records = self.get_backup_records()
        backup_dir = self.get_backup_dir()
        self.backup_manager_status_label.configure(
            text=f"저장 위치: {backup_dir} · 백업 {len(records)}개"
        )

        if not records:
            ctk.CTkLabel(
                self.backup_list_frame,
                text="아직 생성된 백업 파일이 없습니다.",
                text_color=UI_SUBTLE_TEXT,
                anchor="w",
            ).grid(row=0, column=0, padx=14, pady=14, sticky="ew")
            return

        for row, record in enumerate(records):
            self.add_backup_record_card(row, record)
        self.apply_tailwind_widget_styles(self.backup_manager_window)

    def get_backup_records(self) -> list[dict]:
        backup_dir = self.get_backup_dir()
        if not backup_dir.exists():
            return []

        records: list[dict] = []
        for backup_path in backup_dir.glob("*.zip"):
            try:
                stat = backup_path.stat()
            except OSError:
                continue
            inspection = self.inspect_backup_zip(backup_path)
            records.append(
                {
                    "path": backup_path,
                    "name": backup_path.name,
                    "kind": self.get_backup_kind_label(backup_path),
                    "size": stat.st_size,
                    "modified_at": datetime.fromtimestamp(stat.st_mtime),
                    **inspection,
                }
            )
        return sorted(records, key=lambda record: record["modified_at"], reverse=True)

    def inspect_backup_zip(self, backup_path: Path) -> dict:
        result = {
            "valid": False,
            "error": "",
            "image_count": 0,
            "attachment_count": 0,
            "export_count": 0,
            "settings_included": False,
            "package_label": "백업 ZIP",
        }
        try:
            with zipfile.ZipFile(backup_path, "r") as zip_file:
                safe_names: set[str] = set()
                for info in zip_file.infolist():
                    if info.is_dir():
                        continue
                    safe_path = self.get_safe_backup_member_path(info.filename)
                    safe_names.add(str(safe_path))
                    if safe_path.parts[0] == "Images":
                        result["image_count"] += 1
                    elif safe_path.parts[0] == "Attachments":
                        result["attachment_count"] += 1
                    elif safe_path.parts[0] == "Exports":
                        result["export_count"] += 1
                    elif safe_path.parts[0] == "Settings":
                        result["settings_included"] = True
                result["valid"] = "dental_archive.db" in safe_names
                if "migration_manifest.json" in safe_names:
                    result["package_label"] = "PC 이전 패키지"
                if "mobile_manifest.json" in safe_names:
                    result["package_label"] = "모바일 보기 패키지"
                if not result["valid"]:
                    result["error"] = "DB 파일 없음"
        except Exception as exc:
            result["error"] = str(exc)
        return result

    @staticmethod
    def get_backup_kind_label(backup_path: Path) -> str:
        name = backup_path.name
        if name.startswith("auto_backup_"):
            return "자동 백업"
        if name.startswith("pre_restore_"):
            return "복원 전 안전 백업"
        if name.startswith("pre_migration_import_"):
            return "이전 가져오기 전 안전 패키지"
        if name.startswith("backup_"):
            return "수동 백업"
        lower_name = name.lower()
        if lower_name.startswith("dentalarchive_transfer_") or lower_name.startswith("migration_"):
            return "PC 이전 패키지"
        if lower_name.startswith("dentalarchive_mobile_"):
            return "모바일 보기 패키지"
        return "백업"

    def add_backup_record_card(self, row: int, record: dict) -> None:
        card = ctk.CTkFrame(
            self.backup_list_frame,
            fg_color=UI_SURFACE,
            corner_radius=10,
            border_width=1,
            border_color=UI_BORDER,
        )
        card.grid(row=row, column=0, padx=10, pady=(10 if row == 0 else 0, 8), sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        title_row = ctk.CTkFrame(card, fg_color="transparent")
        title_row.grid(row=0, column=0, padx=12, pady=(10, 4), sticky="ew")
        title_row.grid_columnconfigure(0, weight=1)

        status_text = "정상" if record["valid"] else f"확인 필요: {record['error']}"
        status_color = UI_SUCCESS if record["valid"] else UI_DANGER
        ctk.CTkLabel(
            title_row,
            text=record["name"],
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=UI_TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(
            title_row,
            text=status_text,
            text_color=status_color,
            anchor="e",
        ).grid(row=0, column=1, padx=(10, 0), sticky="e")

        detail = (
            f"{record['kind']} · "
            f"{record['modified_at'].strftime('%Y-%m-%d %H:%M:%S')} · "
            f"{self.format_file_size(record['size'])} · "
            f"Images {record['image_count']} · Attachments {record['attachment_count']}"
        )
        if record.get("export_count"):
            detail += f" · Exports {record['export_count']}"
        if record.get("package_label") == "PC 이전 패키지":
            detail += " · 이전 패키지"
        if record.get("package_label") == "모바일 보기 패키지":
            detail += " · 모바일 보기용"
        ctk.CTkLabel(
            card,
            text=detail,
            text_color=UI_SUBTLE_TEXT,
            anchor="w",
        ).grid(row=1, column=0, padx=12, pady=(0, 10), sticky="ew")

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=0, column=1, rowspan=2, padx=12, pady=10, sticky="e")
        can_restore = record["valid"] and record.get("package_label") != "모바일 보기 패키지"
        ctk.CTkButton(
            button_row,
            text="복원",
            width=72,
            state="normal" if can_restore else "disabled",
            command=lambda path=record["path"]: self.restore_archive_from_path(path),
        ).grid(row=0, column=0, padx=(0, 6))
        ctk.CTkButton(
            button_row,
            text="폴더",
            width=64,
            fg_color=UI_SECONDARY,
            hover_color=UI_SECONDARY_HOVER,
            command=self.open_backup_folder,
        ).grid(row=0, column=1)

    def open_backup_folder(self) -> None:
        backup_dir = self.get_backup_dir()
        backup_dir.mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(str(backup_dir))
        except Exception as exc:
            messagebox.showerror("백업 폴더 열기 실패", str(exc))

    def restore_archive(self) -> None:
        backup_dir = self.get_backup_dir()
        initial_dir = backup_dir if backup_dir.exists() else Path.home() / "Desktop"
        selected_file = filedialog.askopenfilename(
            title="복원할 백업 ZIP 선택",
            initialdir=str(initial_dir),
            filetypes=[
                ("Backup ZIP", "*.zip"),
                ("All files", "*.*"),
            ],
        )
        if not selected_file:
            return

        self.restore_archive_from_path(Path(selected_file))

    def restore_archive_from_path(self, backup_path: Path) -> None:
        try:
            self.validate_backup_zip(backup_path)
        except Exception as exc:
            messagebox.showerror("복원 불가", str(exc))
            return
        inspection = self.inspect_backup_zip(backup_path)
        if inspection.get("package_label") == "모바일 보기 패키지":
            messagebox.showerror(
                "복원 불가",
                "모바일 보기 패키지는 폰/태블릿 앱에서 가져오는 용도입니다.",
            )
            return

        confirmed = messagebox.askyesno(
            "복원 확인",
            (
                "현재 DB와 이미지 폴더가 선택한 백업 내용으로 교체됩니다.\n"
                "진행 전에 현재 상태를 자동으로 안전 백업합니다.\n\n"
                f"선택한 파일:\n{backup_path}\n\n"
                "복원할까요?"
            ),
        )
        if not confirmed:
            return

        try:
            safety_backup_path = self.create_backup_zip("pre_restore")
            self.restore_from_backup_zip(backup_path)
            self.reset_after_restore()
            self.refresh_backup_manager_if_open()
            messagebox.showinfo(
                "복원 완료",
                (
                    "백업 파일에서 복원했습니다.\n\n"
                    f"복원 전 안전 백업:\n{safety_backup_path}"
                ),
            )
        except Exception as exc:
            messagebox.showerror("복원 실패", str(exc))

    def get_backup_dir(self) -> Path:
        return Path.home() / "Desktop" / "Archive_Backup"

    def create_backup_zip(self, prefix: str) -> Path:
        self.db.conn.commit()
        backup_dir = self.get_backup_dir()
        backup_dir.mkdir(parents=True, exist_ok=True)

        if prefix == "backup":
            timestamp = datetime.now().strftime("%Y%m%d")
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        backup_path = backup_dir / f"{prefix}_{timestamp}.zip"
        if backup_path.exists():
            backup_path = backup_dir / f"{prefix}_{timestamp}_{uuid.uuid4().hex[:6]}.zip"

        snapshot_path = self.create_database_snapshot()
        try:
            with zipfile.ZipFile(backup_path, "w", zipfile.ZIP_DEFLATED) as zip_file:
                zip_file.write(snapshot_path, arcname="dental_archive.db")
                if IMAGES_DIR.exists():
                    for image_file in IMAGES_DIR.rglob("*"):
                        if image_file.is_file():
                            archive_name = Path("Images") / image_file.relative_to(IMAGES_DIR)
                            zip_file.write(image_file, arcname=str(archive_name))
                if ATTACHMENTS_DIR.exists():
                    for attachment_file in ATTACHMENTS_DIR.rglob("*"):
                        if attachment_file.is_file():
                            archive_name = (
                                Path("Attachments")
                                / attachment_file.relative_to(ATTACHMENTS_DIR)
                            )
                            zip_file.write(attachment_file, arcname=str(archive_name))
        finally:
            snapshot_path.unlink(missing_ok=True)

        return backup_path

    def create_database_snapshot(self) -> Path:
        snapshot_path = Path(tempfile.gettempdir()) / f"dental_archive_{uuid.uuid4().hex}.db"
        snapshot_conn = sqlite3.connect(snapshot_path)
        try:
            self.db.conn.backup(snapshot_conn)
        finally:
            snapshot_conn.close()
        return snapshot_path

    def validate_backup_zip(self, backup_path: Path) -> None:
        if not backup_path.exists():
            raise ValueError("선택한 백업 파일을 찾을 수 없습니다.")
        if backup_path.suffix.lower() != ".zip":
            raise ValueError("ZIP 백업 파일만 복원할 수 있습니다.")

        try:
            with zipfile.ZipFile(backup_path, "r") as zip_file:
                members = [info for info in zip_file.infolist() if not info.is_dir()]
                safe_names = {
                    str(self.get_safe_backup_member_path(info.filename))
                    for info in members
                }
        except zipfile.BadZipFile as exc:
            raise ValueError("올바른 ZIP 파일이 아닙니다.") from exc

        if "dental_archive.db" not in safe_names:
            raise ValueError("백업 파일 안에 dental_archive.db가 없습니다.")

    def restore_from_backup_zip(self, backup_path: Path) -> None:
        self.db.close()
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_root = Path(temp_dir)
                with zipfile.ZipFile(backup_path, "r") as zip_file:
                    self.extract_backup_zip(zip_file, temp_root)

                self.restore_storage_from_extracted_archive(temp_root, restore_exports=False)
        finally:
            self.db = ArchiveDatabase(DB_PATH)

    def restore_from_migration_package(self, package_path: Path) -> None:
        self.db.close()
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_root = Path(temp_dir)
                with zipfile.ZipFile(package_path, "r") as zip_file:
                    self.extract_backup_zip(zip_file, temp_root)

                self.restore_storage_from_extracted_archive(
                    temp_root,
                    restore_exports=(temp_root / "Exports").exists(),
                )
        finally:
            self.db = ArchiveDatabase(DB_PATH)

    def restore_storage_from_extracted_archive(
        self,
        temp_root: Path,
        restore_exports: bool,
    ) -> None:
        restored_db = temp_root / "dental_archive.db"
        restored_images = temp_root / "Images"
        restored_attachments = temp_root / "Attachments"
        restored_exports = temp_root / "Exports"
        if not restored_db.exists():
            raise ValueError("백업 파일 안에 dental_archive.db가 없습니다.")

        ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
        if DB_PATH.exists():
            DB_PATH.unlink()
        shutil.copy2(restored_db, DB_PATH)

        self.replace_storage_directory(restored_images, IMAGES_DIR)
        self.replace_storage_directory(restored_attachments, ATTACHMENTS_DIR)
        if restore_exports:
            self.replace_storage_directory(restored_exports, EXPORTS_DIR)

    @staticmethod
    def replace_storage_directory(source_dir: Path, target_dir: Path) -> None:
        if target_dir.exists():
            shutil.rmtree(target_dir)
        if source_dir.exists():
            shutil.copytree(source_dir, target_dir)
        else:
            target_dir.mkdir(parents=True, exist_ok=True)

    def extract_backup_zip(self, zip_file: zipfile.ZipFile, temp_root: Path) -> None:
        for info in zip_file.infolist():
            if info.is_dir():
                continue

            safe_path = self.get_safe_backup_member_path(info.filename)
            target_path = temp_root.joinpath(*safe_path.parts)
            target_path.parent.mkdir(parents=True, exist_ok=True)

            with zip_file.open(info, "r") as source, target_path.open("wb") as target:
                shutil.copyfileobj(source, target)

    @staticmethod
    def get_safe_backup_member_path(member_name: str) -> PurePosixPath:
        normalized = member_name.replace("\\", "/")
        member_path = PurePosixPath(normalized)
        if (
            member_path.is_absolute()
            or not member_path.parts
            or ".." in member_path.parts
            or ":" in member_path.parts[0]
        ):
            raise ValueError("백업 파일 안에 안전하지 않은 경로가 있습니다.")

        if member_path.parts == ("dental_archive.db",):
            return member_path

        if member_path.parts == ("migration_manifest.json",):
            return member_path

        if member_path.parts == ("mobile_manifest.json",):
            return member_path

        if member_path.parts == ("mobile_file_index.json",):
            return member_path

        if member_path.parts[0] == "Images" and len(member_path.parts) > 1:
            return member_path

        if member_path.parts[0] == "Attachments" and len(member_path.parts) > 1:
            return member_path

        if member_path.parts[0] == "Exports" and len(member_path.parts) > 1:
            return member_path

        if member_path.parts == ("Settings", "dental_archive_settings.json"):
            return member_path

        raise ValueError("지원하지 않는 백업 파일 구조입니다.")

    def reset_after_restore(self) -> None:
        self.load_security_settings()
        self.reschedule_auto_lock()
        self.sync_main_categories()
        self.sync_clinical_subcategories()
        if hasattr(self, "input_tabs"):
            self.rebuild_input_tabs()
        self.clear_form()
        self.clear_all_knowledge_forms()
        self.clear_search()
        self.clear_detail_view()
        self.refresh_results()
        self.refresh_category_manager_if_open()
        self.refresh_tag_manager_if_open()
        self.refresh_learning_dashboard_if_open()
        self.refresh_maintenance_window_if_open()

    def clear_search(self) -> None:
        self.search_var.set("")
        self.stage_filter_var.set(ALL_STAGE_FILTER)
        self.filter_category_var.set(ALL_FILTER)
        self.filter_subcategory_var.set(ALL_FILTER)
        self.filter_tag_var.set("")
        self.saved_search_var.set(SAVED_SEARCH_PLACEHOLDER)
        self.sort_var.set(SORT_OPTIONS[0])
        self.favorites_only_var.set(False)
        self.active_tag_filter = None
        self.tag_filter_status_var.set("태그 필터: 없음")
        if hasattr(self, "stage_filter_control"):
            self.stage_filter_control.set(ALL_STAGE_FILTER)
        if hasattr(self, "clear_tag_filter_button"):
            self.clear_tag_filter_button.configure(state="disabled")
        self.refresh_filter_options()
        self.refresh_results()

    def clear_form(self, delete_draft: bool = True) -> None:
        self.subcategory_var.set(self.get_default_subcategory())
        self.case_title_var.set("")
        self.case_learning_stage_var.set(LEARNING_STAGES[0])
        self.case_tags_var.set("")
        self.case_template_var.set(TEMPLATE_PLACEHOLDER)
        self.case_phrase_var.set(PHRASE_PLACEHOLDER)
        if hasattr(self, "clinical_body_text"):
            self.clinical_body_text.delete("1.0", "end")
        self.clear_pending_inline_images()
        self.clear_pending_attachments("clinical")
        self.editing_item = None
        self.reset_edit_buttons()
        if delete_draft:
            self.delete_form_draft("clinical")

    def clear_knowledge_form(self, kind: str, delete_draft: bool = True) -> None:
        self.ensure_knowledge_state(kind)
        self.knowledge_title_vars[kind].set("")
        self.knowledge_subcategory_vars[kind].set(self.get_default_knowledge_subcategory(kind))
        self.knowledge_stage_vars[kind].set(LEARNING_STAGES[0])
        self.knowledge_tag_vars[kind].set("")
        self.knowledge_template_vars[kind].set(TEMPLATE_PLACEHOLDER)
        self.knowledge_phrase_vars[kind].set(PHRASE_PLACEHOLDER)
        textbox = self.knowledge_textboxes.get(kind)
        if textbox is not None:
            textbox.delete("1.0", "end")
        self.clear_pending_attachments(kind)
        self.editing_item = None
        self.reset_edit_buttons()
        if delete_draft:
            self.delete_form_draft(kind)

    def clear_all_knowledge_forms(self, delete_draft: bool = True) -> None:
        for category in self.main_categories:
            kind = category["kind"]
            if kind != "clinical":
                self.clear_knowledge_form(kind, delete_draft=delete_draft)

    def clear_pending_attachments(self, kind: str) -> None:
        self.pending_attachments.setdefault(kind, [])
        self.pending_attachments[kind].clear()
        self.refresh_pending_attachment_list(kind)

    def clear_pending_inline_images(self) -> None:
        for token_map in self.pending_inline_images.values():
            token_map.clear()

    def reset_edit_buttons(self) -> None:
        if hasattr(self, "case_save_button"):
            self.case_save_button.configure(text="증례 저장")

        for kind, button in self.knowledge_save_buttons.items():
            button.configure(text=f"{self.get_category_label(kind)} 저장")

    def enable_tab_focus_navigation(self, textbox: ctk.CTkTextbox) -> None:
        widgets = [textbox]
        inner_textbox = getattr(textbox, "_textbox", None)
        if inner_textbox is not None:
            widgets.append(inner_textbox)

        for widget in widgets:
            widget.bind("<Tab>", self.focus_next_from_textbox)
            widget.bind("<Shift-Tab>", self.focus_previous_from_textbox)
            widget.bind("<ISO_Left_Tab>", self.focus_previous_from_textbox)

    def focus_next_from_textbox(self, event) -> str:
        next_widget = event.widget.tk_focusNext()
        if next_widget is not None:
            next_widget.focus_set()
        return "break"

    def focus_previous_from_textbox(self, event) -> str:
        previous_widget = event.widget.tk_focusPrev()
        if previous_widget is not None:
            previous_widget.focus_set()
        return "break"

    @staticmethod
    def get_textbox_value(textbox: ctk.CTkTextbox) -> str:
        return textbox.get("1.0", "end").strip()

    @staticmethod
    def set_textbox_value(textbox: ctk.CTkTextbox, value: str) -> None:
        textbox.delete("1.0", "end")
        textbox.insert("1.0", value or "")

    def run_exit_auto_backup(self) -> bool:
        if AUTO_BACKUP_INTERVAL_DAYS <= 0:
            return True
        try:
            backup_path = self.create_auto_backup_if_due()
            if backup_path:
                self.last_auto_backup_error_message = None
                self.refresh_backup_manager_if_open()
            return True
        except Exception as exc:
            return messagebox.askyesno(
                "종료 전 자동 백업 실패",
                (
                    "앱 종료 전 자동 백업을 완료하지 못했습니다.\n"
                    "현재 DB는 그대로 유지되지만, 최신 백업이 없을 수 있습니다.\n\n"
                    f"오류: {exc}\n\n"
                    "그래도 종료할까요?"
                ),
            )

    def on_close(self) -> None:
        try:
            self.save_all_drafts(manual=False)
        except Exception:
            pass
        if not self.run_exit_auto_backup():
            return
        if self.search_after_id is not None:
            try:
                self.after_cancel(self.search_after_id)
            except Exception:
                pass
            self.search_after_id = None
        if self.auto_save_after_id is not None:
            try:
                self.after_cancel(self.auto_save_after_id)
            except Exception:
                pass
            self.auto_save_after_id = None
        if self.auto_backup_after_id is not None:
            try:
                self.after_cancel(self.auto_backup_after_id)
            except Exception:
                pass
            self.auto_backup_after_id = None
        self.cancel_auto_lock_timer()
        self.db.close()
        self.destroy()


if __name__ == "__main__":
    app = DentalArchiveApp()
    app.mainloop()
