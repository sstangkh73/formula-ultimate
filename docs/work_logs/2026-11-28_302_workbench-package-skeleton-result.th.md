# ผลลัพธ์ Work 302: โครงแพ็กเกจ Workbench

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-28_302_workbench-package-skeleton-result.md`

แผน: `2026-11-28_302_workbench-package-skeleton-plan.md`

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/__init__.py` (ใหม่): `WORKBENCH_VERSION`, `CLAIM_LEVEL`; ไม่ import อะไรจาก FastAPI
- `src/formula_ultimate/workbench/app.py` (ใหม่): `create_app(data_dir, static_dir=None)`, `GET /api/health`,
  mount UI แบบ static ที่ `/` หลัง route ของ API
- `src/formula_ultimate/workbench/__main__.py` (ใหม่): CLI มี `--host` (ค่าเริ่มต้น `127.0.0.1`), `--port`
  (ค่าเริ่มต้น 8765), `--data-dir` (ค่าเริ่มต้น `artifacts/workbench`), `--static-dir`; รันด้วย uvicorn
- `pyproject.toml`: กลุ่ม dependency เสริม `workbench` (fastapi, uvicorn, httpx, anthropic)
- `tests/test_workbench_health.py` (ใหม่, 5 test; test HTTP ข้ามเมื่อไม่มี FastAPI/httpx)
- `auto-loop-workbench/progress.md`, `progress.th.md`: log ของ Work 302
- แผนและผลลัพธ์นี้ ทั้งภาษาอังกฤษและไทย

## การตัดสินใจ

- ถ้า `static_dir` ไม่มีอยู่จริง จะ raise `FileNotFoundError` แทนการเงียบไม่เสิร์ฟอะไร ทำให้เห็น path ผิดตั้งแต่เริ่ม
- Claude ทำคนเดียว: งานเล็ก ค่าใช้จ่ายในการรีวิวงาน Codex จะมากกว่าตัวงาน

## คำสั่งและผลลัพธ์

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python -m unittest tests.test_workbench_health -v` | 0 | `Ran 5 tests`, `OK` |
| `python artifacts/workbench_cli_smoke.py` (เปิด CLI ที่พอร์ต 8799, GET `/api/health`) | 0 | `(200, {'status': 'ok', ...})` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 `Ran 1174 tests in 622.521s`, `OK (skipped=11)`; Gate 3 `test_health ... ok`, `FAILED (failures=16)` ที่ endpoint ของ studies/runs (ยังไม่ได้ทำ) |

## ข้อจำกัด

- มีเพียง endpoint health เท่านั้น Gate 3 ถึง 5 ยังไม่ผ่าน
- สคริปต์ทดสอบ CLI อยู่ใน `artifacts/` ที่ gitignore

## งานต่อไป

Work 303: study registry และ parameter schema (`/api/studies`, การแมป `full_race`)
