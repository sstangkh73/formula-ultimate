# ผลลัพธ์ Work 335: คู่มือผู้ใช้ชี้ไปที่การใส่ key ของ provider ในโปรแกรม

ต้นฉบับภาษาอังกฤษ: `2026-11-29_335_user-guide-in-app-provider-keys-result.md`

แผน: `2026-11-29_335_user-guide-in-app-provider-keys-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `docs/workbench/USER_GUIDE.md` และ `docs/workbench/USER_GUIDE.th.md`:
  - ย่อหน้า shortcut: การใส่ key ในโปรแกรมเป็นวิธีที่ง่ายที่สุด ตัวแปร environment
    ของผู้ใช้ Windows ยังเป็นอีกทางเลือก
  - หัวข้อ 4 AI chat: กล่าวถึง **Providers & API keys**
  - หัวข้อ 6: ส่วนใหม่ "ในโปรแกรม (แนะนำ)" (key ของ provider หลัก, provider ที่ใช้
    base URL ซึ่งตั้งเอง, `<DataDir>/.env`, คำเตือนข้อความธรรมดา, ค่าในโปรแกรมทับ
    environment, กฎ `https://`, การเปลี่ยน URL ล้าง key, ลิงก์
    `ASSISTANT_PROVIDERS.md`) แทนประโยคเดิม "อ่านจากตัวแปร environment เท่านั้น /
    ไม่เขียนลงไฟล์" คงตารางตัวแปรไว้ เพิ่มหมายเหตุสั้นเรื่อง `FU_CUSTOM_*` และลำดับ
    อัตโนมัติจบด้วย provider ที่ตั้งเอง
  - หัวข้อ 7: แถว 503 กล่าวถึงการใส่ในโปรแกรม
- บันทึกงานแผน/ผลลัพธ์ของ Work 335 (EN + TH)

## การตัดสินใจ

- คงตารางตัวแปรและคำที่การทดสอบ hand-in acceptance ตรวจหาไว้ทั้งหมด
- คู่มือภาษาไทยลิงก์ไปคู่มือ provider ภาษาไทย

## การตรวจสอบ (ทุกข้อ exit 0)

1. `python -m unittest auto-loop-workbench.acceptance.test_workbench_handin -v` → `Ran 2 tests in 0.292s OK`
2. `git diff --cached --check` → ไม่มีผลลัพธ์

## ข้อจำกัด

เป็นงานเอกสารเท่านั้น พฤติกรรมถูกตรวจสอบแล้วใน Work 334

## งานต่อเนื่อง

ไม่มี
