# แผน Work 335: คู่มือผู้ใช้ชี้ไปที่การใส่ key ของ provider ในโปรแกรม

ต้นฉบับภาษาอังกฤษ: `2026-11-29_335_user-guide-in-app-provider-keys-plan.md`

Status: Completed

## วัตถุประสงค์

งานต่อเนื่องจาก Work 334 หลังจาก Work 333 ถูก commit แล้ว (`d3e6897`): ทำให้
`docs/workbench/USER_GUIDE.md` / `.th.md` ตรงกับโค้ด หัวข้อ 6 ยังบอกว่าอ่าน key
จากตัวแปร environment เท่านั้นและไม่เขียนลงไฟล์ แต่ Work 334 เพิ่มการใส่ key ใน
โปรแกรมที่บันทึกลง `<DataDir>/.env` และ provider ที่ใช้ URL ซึ่งตั้งชื่อเองได้
ย่อหน้าเรื่อง shortcut บน Desktop (Work 333) ให้แค่ทางเลือกตัวแปร environment
ของผู้ใช้ Windows

## ขอบเขต

- `USER_GUIDE.md` และ `USER_GUIDE.th.md`:
  - ย่อหน้า shortcut: บอกว่าวิธีที่ง่ายที่สุดคือใส่ key ในโปรแกรม (ใช้ได้จาก
    shortcut) และยังคงทางเลือกตัวแปร environment ไว้
  - หัวข้อ 4 ข้อ AI chat: กล่าวถึง **Providers & API keys**
  - หัวข้อ 6: การใส่ในโปรแกรมก่อน ตำแหน่งไฟล์ `.env` คำเตือนว่าเป็นข้อความธรรมดา
    ค่าในโปรแกรมทับ environment, provider ที่ตั้งเองและตัวแปร `FU_CUSTOM_*`
    โดยย่อ ลิงก์ไป `ASSISTANT_PROVIDERS.md` และคงตารางตัวแปรเดิมไว้
  - หัวข้อ 7: แถว 503 กล่าวถึงการใส่ในโปรแกรม
- ไม่เปลี่ยนโค้ด

## การตรวจสอบ

1. `python -m unittest auto-loop-workbench.acceptance.test_workbench_handin -v`
   (สัญญาของคู่มือยังผ่าน)
2. `git diff --cached --check`

## เกณฑ์ความสำเร็จ

ทั้งสองคำสั่งจบด้วย exit 0 และไม่มีประโยคใดในคู่มือขัดกับพฤติกรรมของ Work 334

## ความเสี่ยง

คู่มือไม่ตรงกับโค้ด: ใช้ถ้อยคำจาก `settings.py`, `providers.py` และ
`ASSISTANT_PROVIDERS.md`

## สิ่งที่ไม่ทำ

ไม่เปลี่ยนโค้ด สคริปต์ หรือการทดสอบ
