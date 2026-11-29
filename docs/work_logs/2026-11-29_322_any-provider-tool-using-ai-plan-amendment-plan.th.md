# แผน Work 322: แผนเพิ่มสำหรับ AI ทุกเจ้าและการเข้าถึง tool ทั้งหมด

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_322_any-provider-tool-using-ai-plan-amendment-plan.md`

## วัตถุประสงค์

คำขอของเจ้าของ (2026-11-29): assistant ต้องใช้ API ของทุกเจ้าได้ และ AI ต้องใช้ tool ภายในได้ทั้งหมด
เพิ่มสิ่งนี้เข้าแผนของ workbench เพื่อให้ลูปสร้าง ก่อน phase end-to-end

## ขอบเขต

- `docs/plans/workbench_ui_v1/PLAN.md` (+ `.th.md`): Phase 5b ใหม่ มีแถว 317a (ชั้น provider), 317b (ทะเบียน tool และ
  agent loop ที่มีขอบเขต) และ 317c (แผงแชท AI) พร้อมกฎเรื่อง key และเทสต์
- `auto-loop-workbench/progress.md` (+ `.th.md`): log ของ Work 322 และลำดับของแถวถัดไป

## การตรวจสอบ

- ตรวจสองภาษา: แผนทั้งสองไฟล์มี Phase 5b ที่มีแถว ตัวแปร environment ขีดจำกัด และกฎเดียวกัน
  (`python -m unittest tests.test_repository_contract`)
- ไม่มีการแก้โค้ด gate อื่นจึงไม่ได้รับผลกระทบ

## สิ่งที่ไม่ทำ

- ไม่มีโค้ด ลูปเป็นผู้ทำแถว 317a ถึง 317c
- ไม่แก้สัญญา acceptance ที่ถูกป้องกัน เทสต์ assistant เดิม (provider `fake`, 503 ที่ระบุ `ANTHROPIC_API_KEY`) ต้องยังผ่าน
