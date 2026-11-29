# แผน Work 342: คู่มือ "Bring your own car" และสคริปต์คลิปเดโม

ต้นฉบับภาษาอังกฤษ: `2026-11-30_342_bring-your-own-car-guide-and-demo-video-plan.md`

Status: Completed

## วัตถุประสงค์

ทำแถว 8e ของแผนให้เสร็จ (loop จบด้วย "goal met" หลังแถว 8d จึงยังไม่ได้เขียน
หัวข้อในคู่มือ) และเก็บสคริปต์ที่ใช้อัดคลิปเดโมสำหรับ hackathon ไว้ใน repository
เพื่อให้อัดคลิปซ้ำได้

## ขอบเขต

- `docs/workbench/USER_GUIDE.md` และ `.th.md`: แถว `aero_lap_race` ในตาราง
  studies, ปุ่มควบคุมรถใน Setup workspace และหัวข้อใหม่ 8 "Bring your own car":
  รูปแบบไฟล์รถ, กฎของโมเดล 3D (ใช้แสดงผลเท่านั้น), ตัวอย่างการใช้รถเดโม (ลดแรงกด
  เพิ่มน้ำมัน น้ำมันน้อยเกินไป เปรียบเทียบรัน) และความหมายของ Level-0 และ
  synthetic ในที่นี้
- `scripts/demo_video/`: `demo.config.ts`, `demo.spec.ts`, `make_voiceover.py`
  คัดลอกจาก `artifacts/demo-video/` (gitignored) โดยปรับ path และ `README.md` /
  `README.th.md`

## การตรวจสอบ

- `python -m unittest auto-loop-workbench/acceptance/test_workbench_handin.py`
  (ชุด hand-in คู่มือทั้งสองภาษา)
- การทดสอบสัญญา bilingual ของ repository เพื่อให้ `.md` ใหม่ทุกไฟล์มี `.th.md`
- `git diff --cached --check`

## เกณฑ์ความสำเร็จ

คู่มือทั้งสองภาษาอธิบายแพลตฟอร์มรถด้วยข้อเท็จจริงเดียวกัน การทดสอบ hand-in และ
bilingual ผ่าน สคริปต์เดโมไม่มี key หรือข้อมูลส่วนตัว

## ความเสี่ยง

- สคริปต์เดโมเป็นเครื่องมือ ไม่ใช่โค้ดผลิตภัณฑ์ ตรวจโดยการรันจริง (คลิปที่อัด)
  ไม่ใช่ unit test

## สิ่งที่ไม่ทำ

ไม่แก้โค้ดผลิตภัณฑ์ ไม่แก้ฟิสิกส์ ไม่เก็บคลิปหรือไฟล์เสียงใน Git (อยู่ใน
`artifacts/` ที่ gitignored) ไม่มี API key ในไฟล์ใด
