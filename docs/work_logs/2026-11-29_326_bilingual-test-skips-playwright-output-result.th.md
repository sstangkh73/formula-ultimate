# ผล Work 326: เทสต์สองภาษาข้ามผลลัพธ์ของ Playwright

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_326_bilingual-test-skips-playwright-output-result.md`

แผน: `2026-11-29_326_bilingual-test-skips-playwright-output-plan.md`

## ไฟล์ที่เปลี่ยน

- `tests/test_repository_contract.py`: `playwright-report` และ `test-results` ใน `excluded_parts`
- `auto-loop-workbench/progress.md`, `progress.th.md`
- แผนและผลคู่นี้ ทั้งภาษาอังกฤษและไทย

## คำสั่งและผล

| คำสั่ง | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_repository_contract` โดยมี `ui/test-results/probe-326/error-context.md` อยู่ | 0 | `OK` |
| `git check-ignore -q ui/test-results` | 0 | ignored |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests in 719.872s`, `OK (skipped=11)` |

## ข้อจำกัด

ไม่พบ ลูปไม่ต้องย้าย `ui/test-results` ออกอีก
