from __future__ import annotations

import json
import shutil
import tempfile
import traceback
import zipfile
from datetime import datetime
from pathlib import Path


REPORT_DIR = Path(__file__).resolve().parent / "qa_reports"


class QaFailure(Exception):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise QaFailure(message)


def copy_attachment(app_module, kind: str, item_id: int, source_path: Path) -> Path:
    app_module.ATTACHMENTS_DIR.mkdir(parents=True, exist_ok=True)
    destination = app_module.ATTACHMENTS_DIR / f"{kind}_{item_id}_{source_path.name}"
    shutil.copy2(source_path, destination)
    return destination


def make_sample_files(source_dir: Path) -> tuple[Path, Path]:
    from PIL import Image, ImageDraw

    source_dir.mkdir(parents=True, exist_ok=True)
    image_path = source_dir / "qa_sample_image.png"
    document_path = source_dir / "qa_sample_note.txt"

    image = Image.new("RGB", (640, 420), color=(245, 248, 252))
    draw = ImageDraw.Draw(image)
    draw.rectangle((30, 30, 610, 390), outline=(37, 99, 235), width=8)
    draw.text((70, 180), "Dental Archive QA", fill=(15, 23, 42))
    image.save(image_path)

    document_path.write_text(
        "Dental Archive QA attachment file\nThis file is generated in a temp folder.\n",
        encoding="utf-8",
    )
    return image_path, document_path


def make_headless_harness(app_module, db, backup_dir: Path):
    harness = app_module.DentalArchiveApp.__new__(app_module.DentalArchiveApp)
    harness.db = db
    harness.get_backup_dir = lambda: backup_dir
    return harness


def run_core_flow() -> dict:
    import app as app_module

    checks: list[dict] = []

    def step(name: str, func):
        started_at = datetime.now()
        try:
            detail = func()
            checks.append(
                {
                    "name": name,
                    "status": "passed",
                    "detail": detail or "",
                    "elapsed_ms": int((datetime.now() - started_at).total_seconds() * 1000),
                }
            )
        except Exception as exc:
            checks.append(
                {
                    "name": name,
                    "status": "failed",
                    "detail": str(exc),
                    "traceback": traceback.format_exc(),
                    "elapsed_ms": int((datetime.now() - started_at).total_seconds() * 1000),
                }
            )

    with tempfile.TemporaryDirectory(prefix="dental_archive_core_flow_") as temp_name:
        root = Path(temp_name)
        db_path = root / "Archive" / "qa_dental_archive.db"
        images_dir = root / "Archive" / "Images"
        attachments_dir = root / "Archive" / "Attachments"
        exports_dir = root / "Archive" / "Exports"
        backup_dir = root / "Backups"
        source_dir = root / "SourceFiles"

        app_module.configure_storage_paths(
            {
                "db_path": str(db_path),
                "images_dir": str(images_dir),
                "attachments_dir": str(attachments_dir),
                "exports_dir": str(exports_dir),
                "auto_backup_days": 0,
                "auto_save_seconds": 60,
            }
        )

        db = app_module.ArchiveDatabase(app_module.DB_PATH)
        harness = make_headless_harness(app_module, db, backup_dir)
        state: dict[str, object] = {"db": db, "harness": harness}

        def create_case():
            subcategory = db.get_subcategories()[0]
            case_id = db.add_clinical_case(
                subcategory,
                "QA Case Initial",
                "CC: automated core flow",
                "Initial diagnosis",
                "Initial treatment plan",
                "Initial other notes",
                app_module.LEARNING_STAGES[0],
                "qa, core-flow",
            )
            item = db.get_item("clinical", case_id)
            require(item is not None, "Saved clinical case was not found")
            require(item["title"] == "QA Case Initial", "Saved clinical title mismatch")
            state["case_id"] = case_id
            state["subcategory"] = subcategory
            return f"case_id={case_id}"

        def update_case():
            case_id = int(state["case_id"])
            db.update_clinical_case(
                case_id,
                str(state["subcategory"]),
                "QA Case Updated",
                "CC: updated automated flow",
                "Updated diagnosis",
                "Updated treatment plan",
                "Updated other notes",
                app_module.LEARNING_STAGES[1],
                "qa, updated",
            )
            item = db.get_item("clinical", case_id)
            require(item is not None, "Updated clinical case was not found")
            require(item["title"] == "QA Case Updated", "Updated title mismatch")
            require(item["learning_stage"] == app_module.LEARNING_STAGES[1], "Stage update mismatch")
            return "clinical case updated"

        def attach_files():
            image_source, doc_source = make_sample_files(source_dir)
            case_id = int(state["case_id"])
            image_dest = copy_attachment(app_module, "clinical", case_id, image_source)
            doc_dest = copy_attachment(app_module, "clinical", case_id, doc_source)
            db.add_item_attachment("clinical", case_id, image_dest, image_source.name, "image")
            db.add_item_attachment("clinical", case_id, doc_dest, doc_source.name, "file")
            item = db.get_item("clinical", case_id)
            require(item is not None, "Clinical case disappeared after attaching files")
            attachments = item["attachments"]
            require(len(attachments) >= 2, "Expected at least two attachments")
            require(any(Path(a["file_path"]).exists() for a in attachments), "Attachment files were not copied")
            state["full_item"] = item
            state["image_attachment"] = next(a for a in attachments if a["file_category"] == "image")
            return f"attachments={len(attachments)}"

        def image_preview_readiness():
            attachment = dict(state["image_attachment"])
            path = harness.get_attachment_display_path(attachment)
            require(path.exists(), "Preview image path does not exist")
            require(harness.is_image_file(path), "Preview attachment is not detected as an image")
            prepared_dir = root / "PreparedImages"
            prepared_dir.mkdir(parents=True, exist_ok=True)
            prepared = harness.prepare_export_image_path(attachment, prepared_dir)
            require(prepared is not None and prepared.exists(), "Preview/export image preparation failed")
            return prepared.name

        def search_filter_sort():
            results = db.search("Updated", sort_option=app_module.SORT_OPTIONS[0])
            require(any(r["kind"] == "clinical" and r["id"] == state["case_id"] for r in results), "Search did not find updated case")

            stage_results = db.search("", learning_stage_filter=app_module.LEARNING_STAGES[1])
            require(any(r["id"] == state["case_id"] for r in stage_results), "Learning-stage filter did not find case")

            tag_results = db.search("", tag_filter="updated")
            require(any(r["id"] == state["case_id"] for r in tag_results), "Tag filter did not find case")

            title_sorted = db.search("", sort_option=app_module.SORT_OPTIONS[2])
            require(title_sorted, "Title sort returned no rows")
            return f"search={len(results)}, stage={len(stage_results)}, tag={len(tag_results)}"

        def export_reports():
            item = db.get_item("clinical", int(state["case_id"]))
            require(item is not None, "Item missing before export")
            pdf_path = exports_dir / "qa_case.pdf"
            md_path = exports_dir / "qa_case.md"
            docx_path = exports_dir / "qa_case.docx"
            harness.create_pdf_report([item], pdf_path, "QA PDF Export")
            harness.create_markdown_report([item], md_path, "QA Markdown Export")
            harness.create_word_report([item], docx_path, "QA Word Export")
            for path in (pdf_path, md_path, docx_path):
                require(path.exists() and path.stat().st_size > 0, f"Export did not create {path.name}")
            return ", ".join(path.name for path in (pdf_path, md_path, docx_path))

        def backup_and_restore():
            backup_path = harness.create_backup_zip("qa_backup")
            require(backup_path.exists(), "Backup zip was not created")
            with zipfile.ZipFile(backup_path, "r") as archive:
                names = set(archive.namelist())
            require("dental_archive.db" in names, "Backup zip is missing dental_archive.db")
            require(any(name.startswith("Attachments/") for name in names), "Backup zip is missing attachments")

            db.add_clinical_case(
                str(state["subcategory"]),
                "QA Case To Be Removed By Restore",
                "",
                "",
                "",
                "",
                app_module.LEARNING_STAGES[0],
                "qa-temp",
            )
            harness.restore_from_backup_zip(backup_path)
            state["db"] = harness.db
            restored_item = harness.db.get_item("clinical", int(state["case_id"]))
            require(restored_item is not None, "Restored backup lost the QA case")
            removed_items = harness.db.search("QA Case To Be Removed By Restore")
            require(not removed_items, "Restore did not revert post-backup item")
            return backup_path.name

        def migration_package_export_import():
            package_path = backup_dir / "qa_migration_package.zip"
            exported_path = harness.create_migration_package(package_path)
            require(exported_path.exists(), "Migration package was not created")
            with zipfile.ZipFile(exported_path, "r") as archive:
                names = set(archive.namelist())
            require("migration_manifest.json" in names, "Migration package is missing manifest")
            require("dental_archive.db" in names, "Migration package is missing dental_archive.db")
            require(any(name.startswith("Attachments/") for name in names), "Migration package is missing attachments")

            harness.db.add_clinical_case(
                str(state["subcategory"]),
                "QA Case To Be Removed By Migration Import",
                "",
                "",
                "",
                "",
                app_module.LEARNING_STAGES[0],
                "qa-migration-temp",
            )
            harness.restore_from_migration_package(exported_path)
            state["db"] = harness.db
            restored_item = harness.db.get_item("clinical", int(state["case_id"]))
            require(restored_item is not None, "Migration import lost the QA case")
            removed_items = harness.db.search("QA Case To Be Removed By Migration Import")
            require(not removed_items, "Migration import did not revert post-package item")
            inspection = harness.inspect_backup_zip(exported_path)
            require(inspection["package_label"] == "PC 이전 패키지", "Migration package label mismatch")
            return exported_path.name

        def mobile_readonly_package_export():
            package_path = backup_dir / "qa_mobile_package.zip"
            exported_path = harness.create_mobile_package(package_path)
            require(exported_path.exists(), "Mobile package was not created")
            with zipfile.ZipFile(exported_path, "r") as archive:
                names = set(archive.namelist())
                manifest = json.loads(archive.read("mobile_manifest.json").decode("utf-8"))
                file_index = json.loads(archive.read("mobile_file_index.json").decode("utf-8"))
            require("mobile_manifest.json" in names, "Mobile package is missing manifest")
            require("mobile_file_index.json" in names, "Mobile package is missing file index")
            require("dental_archive.db" in names, "Mobile package is missing dental_archive.db")
            require(any(name.startswith("Attachments/") for name in names), "Mobile package is missing attachments")
            require(manifest["package_type"] == "dental_archive_mobile_readonly", "Mobile package type mismatch")
            require(manifest["readonly"] is True, "Mobile package is not marked read-only")
            require(file_index, "Mobile file index is empty")
            require(
                any(item["archive_path"].startswith("Attachments/") for item in file_index),
                "Mobile file index is missing attachments",
            )
            inspection = harness.inspect_backup_zip(exported_path)
            require(inspection["package_label"] == "모바일 보기 패키지", "Mobile package label mismatch")
            return exported_path.name

        def password_lock_settings():
            password_hash = app_module.DentalArchiveApp.hash_password("qa-lock-1234")
            require(
                app_module.DentalArchiveApp.verify_password("qa-lock-1234", password_hash),
                "Password hash verification failed",
            )
            require(
                not app_module.DentalArchiveApp.verify_password("wrong-password", password_hash),
                "Wrong password unexpectedly verified",
            )

            harness.db.set_app_setting(app_module.PASSWORD_LOCK_ENABLED_SETTING_KEY, "1")
            harness.db.set_app_setting(app_module.PASSWORD_HASH_SETTING_KEY, password_hash)
            harness.db.set_app_setting(app_module.AUTO_LOCK_SECONDS_SETTING_KEY, "120")
            harness.load_security_settings()
            require(harness.security_lock_enabled, "Password lock enabled flag did not load")
            require(harness.password_is_configured(), "Password hash setting did not load")
            require(harness.password_lock_is_active(), "Password lock should be active")
            require(harness.security_auto_lock_seconds == 120, "Auto-lock seconds did not load")

            harness.db.set_app_setting(app_module.PASSWORD_LOCK_ENABLED_SETTING_KEY, "0")
            harness.load_security_settings()
            require(not harness.security_lock_enabled, "Password lock disabled flag did not load")
            return "password hash and auto-lock settings verified"

        def branding_metadata():
            require(app_module.APP_NAME == "Dental Archive", "App name is not finalized")
            require(app_module.APP_VERSION, "App version is empty")
            require(app_module.APP_RELEASE_DATE, "Release date is empty")
            require(app_module.APP_TAGLINE, "App tagline is empty")
            require(app_module.APP_CHANGELOG, "Update history is empty")
            latest_entry = app_module.APP_CHANGELOG[0]
            require(
                latest_entry["version"] == app_module.APP_VERSION,
                "Latest update history version does not match app version",
            )
            require(latest_entry["items"], "Latest update history entry has no items")
            return f"{app_module.APP_NAME} v{app_module.APP_VERSION}"

        def clinical_body_helpers():
            body = app_module.DentalArchiveApp.make_clinical_body_from_sections(
                "spontaneous pain",
                "pulpitis",
                "root canal treatment",
                "follow-up after 1 week",
                include_empty_sections=True,
            )
            sections = app_module.DentalArchiveApp.split_clinical_body_sections(body)
            require(sections["cc"] == "spontaneous pain", "CC section split failed")
            require(sections["diagnosis"] == "pulpitis", "Diagnosis section split failed")
            require(
                sections["treatment_plan"] == "root canal treatment",
                "Treatment plan section split failed",
            )
            require(
                sections["other_notes"] == "follow-up after 1 week",
                "Other notes section split failed",
            )

            freeform = app_module.DentalArchiveApp.split_clinical_body_sections(
                "single freeform clinical note"
            )
            require(
                freeform["cc"] == "single freeform clinical note",
                "Freeform clinical body should be stored in cc field",
            )
            require(not freeform["diagnosis"], "Freeform clinical body diagnosis should be empty")
            return "clinical body split/merge verified"

        step("새 증례 저장", create_case)
        step("저장한 증례 수정", update_case)
        step("사진/파일 첨부", attach_files)
        step("첨부 이미지 확대 준비", image_preview_readiness)
        step("검색/필터/정렬", search_filter_sort)
        step("PDF/Markdown/Word 내보내기", export_reports)
        step("백업/복원", backup_and_restore)
        step("PC 이전 패키지", migration_package_export_import)
        step("모바일 보기 패키지", mobile_readonly_package_export)
        step("비밀번호 잠금 설정", password_lock_settings)
        step("브랜드/버전 메타데이터", branding_metadata)
        step("임상 본문 통합 헬퍼", clinical_body_helpers)

        try:
            harness.db.close()
        except Exception:
            pass

    return {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "checks": checks,
        "passed": all(check["status"] == "passed" for check in checks),
    }


def main() -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORT_DIR / f"core_flow_qa_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    try:
        report = run_core_flow()
    except ModuleNotFoundError as exc:
        report = {
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "passed": False,
            "checks": [
                {
                    "name": "QA environment",
                    "status": "failed",
                    "detail": (
                        f"Missing Python package: {exc.name}. "
                        "Run: powershell -ExecutionPolicy Bypass -File .\\qa_core_flow.ps1"
                    ),
                    "traceback": traceback.format_exc(),
                }
            ],
        }
    except Exception as exc:
        report = {
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "passed": False,
            "checks": [
                {
                    "name": "QA runner",
                    "status": "failed",
                    "detail": str(exc),
                    "traceback": traceback.format_exc(),
                }
            ],
        }

    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    for check in report["checks"]:
        label = "OK" if check["status"] == "passed" else "FAIL"
        print(f"[{label}] {check['name']} - {check['detail']}")

    print(f"Report: {report_path}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
