# แผนงาน Work 319: แผง sweep และ heatmap ของ metric หลัก

ต้นฉบับภาษาอังกฤษ: `2026-11-29_319_workbench-sweep-panel-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 4 แถว "316" (แผง
sweep และ heatmap ของ metric หลัก) หมายเลขงานเลื่อนไปสาม จึงใช้หมายเลข 319

## วัตถุประสงค์

- workspace Simulate: แผงคุณสมบัติแสดงส่วน sweep (`sweep-panel`) ใต้แถบ run
  ผู้ใช้เลือก 1 หรือ 2 แกน (`sweep-dimensions`) แต่ละแกนมีพารามิเตอร์
  (`sweep-axis-<i>-param`) ค่าต่ำสุด (`sweep-axis-<i>-min`) ค่าสูงสุด
  (`sweep-axis-<i>-max`) และจำนวนจุด (`sweep-axis-<i>-steps`) พร้อมหน่วย SI
  ค่าเริ่มต้น: พารามิเตอร์แรกของ study (ตัวที่สองสำหรับแกน 2) ช่วง ±20 %
  รอบค่าปัจจุบันในฟอร์ม ตัดให้อยู่ในขอบเขตของ study, 5 จุด (1D) หรือ 4×4 (2D)
  อินพุตถูกตรวจกับขอบเขตของ study, min < max, 2..20 จุดต่อแกน และไม่เกิน 400
  จุดในกริด error แสดงในบรรทัดและปิด `sweep-start` พารามิเตอร์ฐานคือค่าที่
  ถูกต้องในฟอร์มปัจจุบันและ seed
- `sweep-start` ส่ง `POST /api/sweeps` แล้ว poll `GET /api/sweeps/{id}` จนเป็น
  `completed` วิวพอร์ตของ workspace Simulate แสดงผล sweep (`sweep-result`)
  ทันทีที่สร้าง sweep: สถานะและความคืบหน้า (จุดที่จบแล้ว / ทั้งหมด) ชื่อและ
  หน่วยของ metric ระดับข้อกล่าวอ้าง Level-0 และ
  - 1D: กราฟเส้น SVG (`sweep-line`) ของ `metric_value` เทียบกับค่าบนแกน จุดที่
    ไม่มีค่าหรือล้มเหลวแสดงเป็นช่องว่างและมีเครื่องหมาย
  - 2D: heatmap SVG (`sweep-heatmap`) หนึ่ง `rect` ต่อช่องกริด (`sweep-cell`)
    ระบายสีตาม `metric_value` พร้อม legend ในหน่วยของ metric ช่องที่ล้มเหลว
    หรือเป็น null วาดเป็นช่อง "ไม่มีค่า" สีเทา/ลายขวาง
  จุดที่ดีที่สุดจาก API (`best`) ถูกเน้นและแสดงพารามิเตอร์ ปุ่ม `sweep-close`
  กลับไปที่วิวพอร์ตปกติ error ของ API และการ poll แสดงในผลและใน Console
  ไม่ถูกซ่อน
- คำสั่ง ribbon "1D sweep" และ "2D sweep" ของ Simulate สลับจำนวนแกน

## ขอบเขตและไฟล์ที่วางแผน

- Codex เขียน: `ui/src/sweep/` (`grid.ts` ฟังก์ชันบริสุทธิ์: linspace,
  แกนเริ่มต้น, การตรวจสอบ, การจัดกริดและสเกลสี; `SweepPanel.tsx`;
  `SweepResult.tsx`), การเชื่อมใน `ui/src/shell/Shell.tsx`,
  `ui/src/shell/PropertyPanel.tsx` (ช่องเนื้อหาเพิ่มเติมแบบไม่บังคับ),
  `ui/src/shell/workspaces.ts` / `Ribbon.tsx` (action ของ sweep),
  `ui/src/App.tsx` (เมธอดของ client), `ui/src/shell/shell.css`, ไฟล์ทดสอบใหม่
- Claude: spec, review, เอกสาร, commit ไม่มีการเปลี่ยน dependency, API หรือฟิสิกส์

## การตรวจสอบ

- `npm --prefix ui run build` และ `npm --prefix ui run test` exit 0
  ไฟล์ทดสอบเดิมไม่ถูกแก้
- `verify.ps1 -RegressionOnly` โดยย้าย `ui/node_modules` ออกชั่วคราว (รายงาน
  312 ที่ยังเปิด) แล้วรัน Gate 3 และ Gate 4 โดยตรง

## เกณฑ์ความสำเร็จ

Gates 1–4 ผ่าน Vitest ครอบคลุม: linspace และแกนเริ่มต้นอยู่ในขอบเขต; error
การตรวจสอบ (ขอบเขต, min ≥ max, จำนวนจุด, กริด > 400) ปิดปุ่มเริ่ม; การเริ่ม
ส่ง body ที่คาดไว้ (พารามิเตอร์ฐาน, แกน, seed); `sweep-result` ปรากฏและ poll
จนเสร็จ; กราฟเส้น 1D และ heatmap 2D วาดหนึ่งเครื่องหมายต่อจุด โดยจุด
null/ล้มเหลวแสดงเป็นช่องว่างหรือช่อง "ไม่มีค่า"; จุดที่ดีที่สุดถูกเน้น; error
ของ API มองเห็นได้

## ความเสี่ยง

- sweep ส่ง run จำนวนมากเข้าคิวของ run pool สอง worker ทำให้ run ถัดไปและ
  optimizer ใน e2e ช้าลง ค่าเริ่มต้น 1D จึงคงไว้ที่ 5 จุด
- run ของ sweep ไม่ถูกเพิ่มในประวัติ run ของ UI (เป็น run ของ API) แผงระบุไว้

## สิ่งที่ไม่ทำ

การเลือก metric (API sweep เฉพาะ metric หลัก) การยกเลิก sweep (ไม่มี API)
รายการประวัติ sweep การ export และการเปลี่ยน API หรือฟิสิกส์ใดๆ
