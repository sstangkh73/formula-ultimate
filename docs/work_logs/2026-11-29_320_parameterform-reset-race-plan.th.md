# แผนงาน Work 320: แก้ race ของการรีเซ็ตฟอร์มพารามิเตอร์ที่ทำให้เทสต์ไม่เสถียร

ต้นฉบับภาษาอังกฤษ: `2026-11-29_320_parameterform-reset-race-plan.md`

Status: Completed

งานแก้บั๊ก (บั๊กก่อน) รายงานปัญหา:
`docs/problem_reports/2026-11-29_320_parameterform-test-flaky-first-run.md`

## วัตถุประสงค์

ทำให้ `ui/src/params/ParameterForm.test.tsx` ผ่านทุกครั้ง รวมถึงรอบแรกที่ cache
ยังเย็น โดยแก้โค้ด UI (ไฟล์เทสต์ถูกป้องกัน)

สาเหตุที่พบจากการอ่าน `ui/src/shell/Shell.tsx`: สถานะฟอร์ม (`draft`, `applied`,
`touched`, `seed`, `appliedSeed`) ถูกรีเซ็ตเป็นค่าเริ่มต้นของ study ใน
`useEffect` แบบ passive ที่ผูกกับออบเจ็กต์ `study` commit แรกที่มี study จึง
แสดงช่องกรอกด้วย draft ว่าง และค่าเริ่มต้นจะมาเมื่อ effect ทำงานเท่านั้น RTL
`waitFor` อาจเห็น `param-mass` ในช่วงนั้น `fireEvent.change` ถัดไปทำให้ React
flush effect ที่ค้าง ซึ่ง `setDraft(defaults)` และ `setTouched(new Set())` ถูก
เข้าคิวหลังการแก้ของผู้ใช้ ค่า `1e30` ที่พิมพ์จึงถูกแทนด้วย `800` และไม่มีข้อความ
error การเข้าช่วงนี้ขึ้นกับจังหวะเวลา (รอบแรกช้าเพราะ transform cache เย็น)

วิธีแก้: รีเซ็ตสถานะฟอร์มระหว่าง render (รูปแบบ "ปรับ state เมื่อ prop เปลี่ยน"
ของ React) ผูกกับ `study?.study_id` เพื่อไม่ให้มี commit ใดแสดง study ที่ draft
ว่าง และอาร์เรย์ `studies` ใหม่ที่ id เดิมจะไม่ลบค่าที่ผู้ใช้แก้

## ขอบเขตและไฟล์ที่วางแผน

- Codex เขียน: `ui/src/shell/Shell.tsx` (แทน effect รีเซ็ตด้วยการรีเซ็ตใน
  render ผูกกับ study id) และไฟล์เทสต์ regression ใหม่
  `ui/src/params/ParameterFormReset.test.tsx`
- Claude: อัปเดตรายงานปัญหา spec รีวิว เอกสาร progress และ commit
- ไม่เปลี่ยน dependency API ฟิสิกส์ หรือเทสต์เดิม

## การตรวจสอบ

- เทสต์ regression ใหม่ต้องล้มกับ `Shell.tsx` เดิมและผ่านกับฉบับใหม่ (รันก่อน
  ใส่การแก้ Shell แล้วรันอีกครั้งหลังใส่)
- `npm --prefix ui run build` และ `npm --prefix ui run test` exit 0 และรัน
  `npm --prefix ui run test` เพิ่มอีกสามรอบ รอบแรกหลังลบ `ui/node_modules/.vite`
  และ `ui/node_modules/.vitest`
- `verify.ps1 -RegressionOnly` โดยย้าย `ui/node_modules` ออกชั่วคราว (รายงาน
  312 ที่ยังเปิด) แล้วรัน Gate 3 และ Gate 4 โดยตรง

## เกณฑ์ความสำเร็จ

Gate 1–4 ผ่าน เทสต์ regression พิสูจน์ว่า commit แรกที่แสดง `param-mass` มีค่า
เริ่มต้นแล้ว และอาร์เรย์ `studies` ที่รีเฟรชด้วย id เดิมยังคงค่าที่ไม่ถูกต้องที่
พิมพ์ไว้และ error ของมัน

## ความเสี่ยง

- การตั้ง state ระหว่าง render ต้องมีเงื่อนไขกันให้ทำครั้งเดียวต่อการเปลี่ยน id
  ไม่เช่นนั้น React จะวนซ้ำ เงื่อนไขเทียบกับ id ที่เก็บไว้
- effect อื่นที่ผูกกับ `selectedStudyId` (รีเซ็ต sweep) คงเดิม

## สิ่งที่ไม่ทำ

- ไม่แก้ไฟล์เทสต์ที่ถูกป้องกัน และไม่ทำแถว "317" ของแผน (AI Tune) ซึ่งจะทำเป็น
  Work 321
