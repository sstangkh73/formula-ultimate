# ผลงาน Work 313: โครงหน้าจอแบบ CAD

ต้นฉบับภาษาอังกฤษ: `2026-11-29_313_workbench-cad-shell-result.md`

Status: Completed

แผน: `2026-11-29_313_workbench-cad-shell-plan.md` (แผนแถว "310")

## ไฟล์ที่เปลี่ยน

- `ui/package.json`, `ui/package-lock.json`: `lucide-react` 1.83.0 (เวอร์ชันแน่นอน)
- `ui/src/App.tsx`: ยังโหลด study และแสดง error แบบ `role="alert"` แล้ว render
  `Shell`
- `ui/src/shell/`: `Shell.tsx`, `AppMenu.tsx`, `QuickAccess.tsx`,
  `WorkspaceSwitcher.tsx`, `Ribbon.tsx`, `workspaces.ts` (กลุ่ม ribbon ต่อ
  workspace), `BrowserTree.tsx`, `Viewport.tsx` (svg, `view-cube`,
  `nav-bar`), `PropertyPanel.tsx` (เลือก study, claim badge, รายการพารามิเตอร์
  แบบอ่านอย่างเดียวพร้อมหน่วย), `BottomPanel.tsx` (สี่แท็บ, console log),
  `Timeline.tsx`, `StatusBar.tsx` (`run-status` = `idle`), `Splitter.tsx`
  (ปรับขนาดด้วย pointer และคีย์บอร์ดพร้อมขอบเขต), `useShortcuts.ts` (`r`,
  `Escape`, `f` ไม่ทำงานในช่องกรอกและเมื่อกดปุ่ม modifier), `shell.css`,
  `Shell.test.tsx` (10 เทสต์)

## การตัดสินใจ

- workspace เริ่มต้นคือ Simulate เพราะ flow ของ e2e เริ่มที่นั่น
- ribbon ไม่มี `run-button`/`stop-button`/`sweep-start`/`optimizer-start`/
  `assistant-explain` id เหล่านี้จะมาพร้อมพฤติกรรมจริงในงานถัดไป ปุ่ม Run/Stop
  ใน ribbon และคีย์ลัด `r`/`Escape` ตอนนี้แค่บันทึก "Run requested"/"Stop
  requested"
- สถานะมุมมอง (scale, offset) อยู่ใน `Shell` เป็นตัวเลข ซูม ×/÷1.25 จำกัด
  0.2–8 Fit และ `f` รีเซ็ต
- การแก้หลังรีวิวที่ส่งกลับให้ Codex: จัดรูปแบบคอมโพเนนต์ที่เขียนบรรทัดเดียว;
  สถานะ transform ของ viewport ซ้ำซ้อน (คีย์ลัด `f` ไม่รีเซ็ต transform ที่วาด
  จริง); Escape เรียก stop ได้ถึงสามครั้ง; ตัวแปรที่ไม่ได้ใช้; เทสต์คีย์ลัดที่
  เข้มขึ้น บั๊กทั้งสองอยู่ในโค้ดที่ยังไม่ commit จึงไม่มีรายงานปัญหา
- Codex สร้าง `docs/work_logs/2026-11-29_314_workbench-cad-shell-fixes-*`
  ขัดกับคำสั่ง Claude ลบไฟล์ที่ยังไม่ถูก track เหล่านี้เพราะการแก้เป็นส่วนของงานนี้

## ผู้ทำ

Codex เขียน shell สไตล์ และเทสต์ (`artifacts/codex313_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-043101.log`) และการแก้หลังรีวิว
(`artifacts/codex313_fix.md`, log `.loop/codex/20261129-043726.log`) Claude
ติดตั้ง `lucide-react` เขียน spec รีวิวด้วย `git diff` และเขียนเอกสาร

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui run build` | 0 | `built in 732ms` |
| `npm --prefix ui run test` | 0 | `Test Files 4 passed`, `Tests 19 passed` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (ย้าย `ui/node_modules` ออก) | 0 | `Ran 1272 tests`, `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | `Ran 14 tests`, `OK` |

Gate: 1 PASS, 2 PASS (เมื่อย้ายออก), 3 PASS, 4 PASS Gate 5 ไม่ได้รัน การตรวจ
smoke ทางเลือกของ e2e ข้อแรกบน Edge ถูกบล็อกโดยการตั้งค่าสิทธิ์คำสั่งของ session
จึงไม่ได้รัน

## ข้อจำกัด

- ยังไม่ได้ตรวจในเบราว์เซอร์: กฎไม่ล้นแนวนอนที่ 1280×800 และ luminance ครอบคลุม
  โดยโครงสร้าง (flex/grid กับ `min-width: 0`, `overflow: hidden`, token มืด)
  ไม่ได้วัดใน Edge
- run/stop, ฟอร์มพารามิเตอร์, ประวัติการรัน และกราฟยังไม่ทำ
- Gate 2 ยังล้มเมื่อมี `ui/node_modules` (รายงาน 312 ที่ยังเปิด)

## งานต่อไป

งานถัดไป (แผนแถว "311"): property panel ตาม schema (`param-<name>`,
`unit-<name>`, `param-error-<name>`, OK/Cancel), run/stop จริงผ่าน API client
(`run-button`, `stop-button`, `run-status`, `run-history` ที่มี `run-item`)
ต่อเข้ากับ callback `onRun`/`onStop` ของคีย์ลัดที่มีอยู่
