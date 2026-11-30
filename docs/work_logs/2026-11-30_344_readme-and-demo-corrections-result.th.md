# ผล Work 344: README สำหรับ hackathon และแก้คลิปเดโม

ต้นฉบับภาษาอังกฤษ: `2026-11-30_344_readme-and-demo-corrections-result.md`

Status: Completed

ไฟล์: `README.md`, `README.th.md`, `scripts/demo_video/` (`demo.spec.ts`,
`make_voiceover.py`, README ทั้งสองภาษา)

การตัดสินใจ: README ระบุโปรเจกต์ วิธีติดตั้ง เครื่องมือ AI credits งานที่มีมาก่อน และ
ข้อจำกัด คลิปไม่อ้างว่า key ไม่ออกจากเครื่องแล้ว และบอกว่าใช้ test provider แบบใช้กฎ
เสียงพากย์ cache ตามข้อความ

## การตรวจสอบ

- clone ใหม่ของ `loop/workbench-ui` ที่ `6d5cf8e` ใน virtual environment ใหม่:
  `python -m pip install -e ".[workbench]"` สำเร็จ `run_workbench.ps1 -Port 8795`
  build และเปิด UI ได้ (health ok, UI 200, มีรถเดโม, chat `fake` รันสำเร็จ)
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`: exit 0, ALL GATES PASSED
  (repository 1369 tests, 11 skipped, API 45, UI 131, e2e 9)
- อัดจาก `scripts/demo_video` ที่ `aa68dff`: 1 passed (6.2m) เสียงพากย์เขียน MP4
  341.4 s ภาพแสดงข้อความ test provider และไม่มีแถว residual สีแดง
- `git diff --cached --check`: exit 0

## ข้อจำกัด

clone ใหม่ยังไม่มี Work 343-344 ตรวจเสียงจากระดับและเวลา ไม่ได้ฟังด้วยหู และไม่ได้
ทดสอบ AI provider จริง

งานต่อ: ไม่มีที่จำเป็นสำหรับการส่งงาน
