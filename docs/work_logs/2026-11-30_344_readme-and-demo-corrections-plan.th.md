# แผน Work 344: README สำหรับ hackathon และแก้คลิปเดโม

ต้นฉบับภาษาอังกฤษ: `2026-11-30_344_readme-and-demo-corrections-plan.md`

Status: Completed

## วัตถุประสงค์

ให้ README มีข้อมูลที่ hackathon กำหนด (โปรเจกต์ทำอะไร รันอย่างไร เครื่องมือ AI
credits งานที่มีมาก่อน) และแก้คำกล่าวอ้างในคลิปเดโม

## ขอบเขตและไฟล์

- `README.md`, `README.th.md`: หัวข้อ Workbench
- `scripts/demo_video/`: คำพูดเรื่อง API key (key ถูกส่งให้ provider ที่เลือก)
  ข้อความและเสียงบอกว่าเป็น test provider, cache เสียงตามข้อความ และตัดท้ายคลิป

## การตรวจสอบและเกณฑ์ความสำเร็จ

คำสั่งในเอกสารใช้ได้จาก clone ใหม่ใน virtual environment ใหม่ repository contract
และ `verify.ps1` เต็มชุดผ่าน คลิปใหม่สั้นกว่า 6 นาทีและฉาก AI แสดงข้อความแจ้ง
`git diff --cached --check` exit 0

## ความเสี่ยงและสิ่งที่ไม่ทำ

เหลือเวลาน้อยก่อน 11:59 (GMT+7) ไม่แก้ผลิตภัณฑ์หรือฟิสิกส์ ไม่เก็บ key หรือคลิปใน
Git ไม่เขียนประวัติใหม่ และ fast-forward `main` เท่านั้น
