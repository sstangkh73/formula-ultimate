# แผน Work 302: โครงแพ็กเกจ Workbench

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-28_302_workbench-package-skeleton-plan.md`

## วัตถุประสงค์

สร้างแพ็กเกจ `formula_ultimate.workbench` เป็นฐานสำหรับงาน API ต่อไป: `create_app(data_dir, static_dir=None)`,
`GET /api/health`, จุดเริ่ม `python -m formula_ultimate.workbench` และกลุ่ม dependency เสริม `workbench`
นี่คือรายการ "301" ของ `docs/plans/workbench_ui_v1/PLAN.md` ที่เลื่อนเลขเป็น 302 (ดู Work 301)

## ขอบเขต

- `src/formula_ultimate/workbench/__init__.py`, `app.py`, `__main__.py`
- `pyproject.toml`: กลุ่ม dependency เสริม `workbench` (fastapi, uvicorn, httpx, anthropic)
- test ใหม่ `tests/test_workbench_health.py` ข้ามเมื่อไม่มี FastAPI

## พฤติกรรม

- `create_app` สร้าง `data_dir` ถ้ายังไม่มี และเก็บไว้ใน `app.state`
- `GET /api/health` คืน `{"status": "ok", "service": "formula-ultimate-workbench", "version", "claim_level"}`;
  claim level ระบุ Level-0
- เมื่อให้ `static_dir` และมีอยู่จริง จะ mount ที่ `/` แบบ `html=True` หลัง route ของ API
- CLI: `--host` (ค่าเริ่มต้น `127.0.0.1`), `--port` (ค่าเริ่มต้น 8765), `--data-dir` (ค่าเริ่มต้น
  `artifacts/workbench`), `--static-dir` (ไม่บังคับ) รันด้วย uvicorn

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_health -v` ผ่าน
2. ทดสอบ CLI: เปิดบนพอร์ตว่าง, `GET /api/health` ได้ 200, แล้วหยุด
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` คืนค่า 0
4. verify เต็ม: บันทึกผลแต่ละ gate; คาดว่า Gate 3 ยัง fail ที่ test ของ study (Work 303+) แต่ `test_health` ควรผ่าน

## เกณฑ์ความสำเร็จ

health test และการทดสอบ CLI ผ่าน; Gate 1 และ 2 ผ่าน

## ความเสี่ยง

- ถ้า import FastAPI ตอน import แพ็กเกจ CI จะพัง (มีแค่ numpy) วิธีลด: `__init__.py` ไม่ import อะไรจาก FastAPI

## สิ่งที่ไม่ทำ

- ยังไม่มี study, run หรือ UI (Work 303 เป็นต้นไป) ไม่แก้ physics
