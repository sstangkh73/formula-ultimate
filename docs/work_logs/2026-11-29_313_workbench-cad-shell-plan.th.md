# แผนงาน Work 313: โครงหน้าจอแบบ CAD

ต้นฉบับภาษาอังกฤษ: `2026-11-29_313_workbench-cad-shell-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 2 แถว "310" (เลย์เอาต์
CAD) หมายเลขงานเลื่อนไปสาม แถวนี้จึงใช้ 313

## วัตถุประสงค์

แทน `App` ชั่วคราวด้วยรูปแบบเลย์เอาต์ CAD แบบพาราเมตริก: เมนูแอป, แถบ
quick-access, ตัวสลับ workspace (Setup, Circuit, Simulate, Results, AI Tune),
ribbon ที่กลุ่มคำสั่งเปลี่ยนตาม workspace, browser tree, viewport กลาง (svg)
พร้อม view cube และแถบนำทาง, property panel, แผงล่างที่มีแท็บ Telemetry,
Residuals, Console และ Replay, timeline และ status bar พร้อมตัวแบ่งที่ปรับขนาด
ได้และคีย์ลัด ตัวเลือก study และ claim badge เดิมยังทำงาน

## ขอบเขต

- Claude ติดตั้ง `lucide-react@1.83.0` (เวอร์ชันแน่นอน) และ commit lockfile
- Codex เขียน `ui/src/shell/*` (คอมโพเนนต์เลย์เอาต์, นิยาม workspace และ
  ribbon, splitter, hook คีย์ลัด), `ui/src/App.tsx` ใหม่, สไตล์เลย์เอาต์ใน
  `ui/src/theme/theme.css` และการทดสอบ Vitest ในไฟล์ใหม่
  `ui/src/shell/Shell.test.tsx` ไฟล์ `ui/src/App.test.tsx` เดิมยังต้องผ่าน
- `data-testid` ตาม `GOAL.md` หัวข้อ "UI contract" ข้อ Shell

## การตรวจสอบ

- `npm --prefix ui run build` และ `npm --prefix ui run test` exit 0
- `verify.ps1 -RegressionOnly` โดยย้าย `ui/node_modules` ออกชั่วคราว (รายงาน
  312 ที่ยังเปิด) จากนั้นรัน Gate 3 และ Gate 4 โดยตรง
- ทางเลือก: เปิดเซิร์ฟเวอร์พร้อม UI ที่ build แล้วและตรวจโครงหน้าจอใน Edge
  ด้วย Playwright smoke test ของ e2e ข้อแรก (`CAD-style shell is complete`)
  บันทึกไว้แต่ไม่บังคับ

## เกณฑ์ความสำเร็จ

Gate 1–4 ผ่าน `data-testid` ของ shell ทุกตัวแสดงผล การสลับ workspace ทำให้
ข้อความ ribbon เปลี่ยน ความสว่างพื้นหลัง body ต่ำกว่า 0.2 ไม่มีการเลื่อนแนวนอน
ที่ 1280×800 โดยโครงสร้าง (flex layout, `min-width: 0`, `overflow: hidden`)

## ความเสี่ยง

- เลย์เอาต์ล้นที่ 1280 px ลดความเสี่ยงด้วยความกว้างแผงคงที่ที่มีค่าต่ำสุดและไม่
  กำหนดความกว้างรวมตายตัว
- คีย์ลัดต้องไม่ทำงานในช่องกรอกข้อมูล

## สิ่งที่ไม่ทำ

ฟอร์มพารามิเตอร์ตาม schema, ตรรกะ run/stop, ประวัติการรัน, กราฟ, แผนที่สนาม,
3D (งานถัดไป) คีย์ลัด `R`/`Esc` ต่อกับ callback ชั่วคราวเท่านั้น run/stop จริงมา
ในงานถัดไป ไม่เปลี่ยนฟิสิกส์
