# ผลงาน Work 320: แก้ race ของการรีเซ็ตฟอร์มพารามิเตอร์ที่ทำให้เทสต์ไม่เสถียร

ต้นฉบับภาษาอังกฤษ: `2026-11-29_320_parameterform-reset-race-result.md`

Status: Completed

แผน: `2026-11-29_320_parameterform-reset-race-plan.md`
รายงานบั๊ก: `docs/problem_reports/2026-11-29_320_parameterform-test-flaky-first-run.md`
(ตอนนี้ `Status: Resolved (Work 320)`)

## ไฟล์ที่เปลี่ยน

- `ui/src/shell/Shell.tsx`: แทน `useEffect([study])` แบบ passive ที่รีเซ็ต
  `draft`, `applied`, `touched`, `seed` และ `appliedSeed` ด้วยการรีเซ็ตระหว่าง
  render ที่มีเงื่อนไขกันด้วย `formStudyKey` ที่เก็บไว้ และผูกกับ `study?.study_id`
- `ui/src/params/ParameterFormReset.test.tsx` (ใหม่ 3 เทสต์): probe แบบ
  `useLayoutEffect` บันทึกค่า `param-mass` ทุกครั้งที่ commit ขณะโหลด studies
  อาร์เรย์ `studies` ที่รีเฟรชด้วย id เดิมยังคงค่า `1e30` ที่พิมพ์และ error ของมัน
  การเปลี่ยน study id ยังรีเซ็ตเป็นค่าเริ่มต้น
- รายงานปัญหา 320 และฉบับภาษาไทย: สาเหตุ การแก้ การทดสอบ regression สถานะ Resolved
- `auto-loop-workbench/progress.md` และ `progress.th.md`

## การตัดสินใจ

- สาเหตุ (ยืนยันแล้ว ไม่ใช่ปัญหาจังหวะของเทสต์): commit แรกที่มี study แสดง draft
  ว่าง effect ที่มาช้าจึงเขียนทับการแก้ครั้งแรกของผู้ใช้และล้าง `touched` แก้ในโค้ด
  UI เทสต์ที่ถูกป้องกันไม่เปลี่ยน
- การรีเซ็ตผูกกับ `study_id` ไม่ใช่ identity ของออบเจ็กต์ การโหลด study เดิมซ้ำจึง
  ไม่ลบค่าที่แก้ การเปลี่ยนไป study อื่นยังรีเซ็ต

## คำสั่งและผล

| คำสั่ง | Exit | ผล |
| --- | --- | --- |
| `Shell.tsx` เดิม (จาก `git show HEAD:`) + `npm --prefix ui run test -- src/params/ParameterFormReset.test.tsx` | 1 | `Tests 2 failed \| 1 passed (3)`: `expected false to be true`, `expected '800' to be '1e30'` |
| `rm -rf ui/node_modules/.vite ui/node_modules/.vitest` แล้ว `npm --prefix ui run build` | 0 | `built in 677ms` มีคำเตือน chunk-size เหมือนเดิม |
| `npm --prefix ui run test` × 4 (รอบแรกหลังล้าง cache) | 0 | `Tests 95 passed (95)` ทุกรอบ |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` โดยย้าย `ui/node_modules` ออก | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3) | 0 | `Ran 14 tests`, `OK` |
| `npm --prefix ui run test` ทันทีหลังย้าย `ui/node_modules` กลับ | 0 | `Tests 95 passed (95)` |

Gate 4 = การ build และรันเทสต์ข้างบน: PASS Gate 5 (e2e) ไม่ได้รัน ยังไม่ถึงช่วงนั้น
(แผนแถว "318")

## ผู้ทำ

Codex เขียนการแก้ `Shell.tsx` และเทสต์ regression จาก `artifacts/codex320_task.md`
(log `auto-loop-workbench/.loop/codex/20261129-085731.log`; Codex รันชุด Vitest
ทั้งหมดใน sandbox ไม่ได้ `spawn EPERM`) Claude หาสาเหตุ เขียน spec รีวิว diff
พิสูจน์ว่าเทสต์ล้มกับโค้ดเดิม รันการตรวจสอบทั้งหมด และเขียนเอกสาร

## ข้อจำกัด

- การรันซ้ำพิสูจน์ไม่ได้ว่าความไม่เสถียรหายไปแน่นอน หลักฐานคือเทสต์ regression ที่
  ให้ผลแน่นอน และการรันชุดเต็มผ่าน 5 จาก 5 รอบ
- Gate 2 ใน verify เต็มยังล้มเมื่อมี `ui/node_modules` (รายงาน 312 ที่ยังเปิด) และ
  ใน runner ที่เทสต์ Codex bridge (รายงาน 308 ที่ยังเปิด) ทั้งสองต้องให้เจ้าของแก้

## งานต่อไป

- Work 321: แผนแถว "317" workspace AI Tune
