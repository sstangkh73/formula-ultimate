# แผน Work 326: เทสต์สองภาษาข้ามผลลัพธ์ของ Playwright

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_326_bilingual-test-skips-playwright-output-plan.md`

## วัตถุประสงค์

ลูปพบ (Work 323) ว่า Gate 5 ที่ล้มทิ้งไฟล์ `ui/test-results/<test>/error-context.md` ไว้ แล้วเทสต์ Markdown สองภาษาที่ถูกป้องกัน
ทำให้ Gate 2 ล้มด้วย "Missing Thai companion" เจ้าของขอให้แก้ตอนนี้

## ขอบเขต

- `tests/test_repository_contract.py`: เพิ่ม `test-results` และ `playwright-report` ใน `excluded_parts` (ผลลัพธ์ที่สร้างขึ้นและถูก gitignore)
- `auto-loop-workbench/progress.md` (+ `.th.md`): ปิดเรื่องที่รอตัดสินใจ, log ของ Work 326

## การตรวจสอบ

1. `python -m unittest tests.test_repository_contract` ผ่านโดยมีไฟล์ทดลอง `ui/test-results/probe-326/error-context.md` อยู่
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` คืนค่า 0

## สิ่งที่ไม่ทำ

ไม่แก้การตั้งค่า Playwright และไม่เปลี่ยนกฎสองภาษาของเอกสารโปรเจกต์
