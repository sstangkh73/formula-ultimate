# ผลงาน Work 315: กราฟเทเลเมทรี แท็บ Residuals, Console และ Replay

ต้นฉบับภาษาอังกฤษ: `2026-11-29_315_workbench-telemetry-residuals-replay-result.md`

แผน: `2026-11-29_315_workbench-telemetry-residuals-replay-plan.md`
(Status: Completed)

## ไฟล์ที่เปลี่ยน

- ใหม่ `ui/src/results/telemetry.ts`: `nearestIndex` (binary search),
  `lapMarkers` (เวลาที่ `lap_index` เพิ่ม), `valueRange` (เฉพาะค่าจำกัด),
  `buildPath` (SVG path ช่องว่างเริ่ม `M` ใหม่ แกน y กลับด้าน),
  `defaultChannels`, `formatValue`
- ใหม่ `ui/src/results/residuals.ts`: `residualUnit` ตามท้ายชื่อ,
  `DISPLAY_TOLERANCE` (`J` 1.0, `m` 1e-3, `rad` 1e-6, `1` 1e-6),
  `collectResiduals` (`residuals` ของการรันรวมกับ metric ที่ชื่อมี `residual`
  สถานะ `within`, `out_of_tolerance`, `non_finite`, `not_applicable`)
- ใหม่ `ui/src/results/TelemetryChart.tsx`: `telemetry-chart` มี checkbox
  เลือกช่องสัญญาณ แถบ SVG หนึ่งแถบต่อช่องพร้อมหน่วยและ min/max เครื่องหมาย
  เหตุการณ์เส้นประ (ขอบรอบและจุดจบการรัน) เคอร์เซอร์ร่วมหนึ่งตัวบนทุกแถบ และ
  `telemetry-readout` แสดงทุกค่าพร้อมหน่วย ณ เคอร์เซอร์
- ใหม่ `ui/src/results/ResidualsPanel.tsx`, `ReplayPanel.tsx`: ตาราง residual
  ที่เน้นแถวเกินค่าเผื่อและไม่เป็นจำนวนจำกัด (`fu-residual-bad`) พร้อมหมายเหตุว่า
  ค่าเผื่อเป็นเกณฑ์แสดงผล ไม่ใช่เกณฑ์การตรวจสอบความถูกต้อง และเมทาดาทา replay
  พร้อม `result_sha256` แบบเต็ม
- `ui/src/shell/BottomPanel.tsx`: แท็บแสดงแผงใหม่ `TelemetryTab` แสดงสถานะ
  กำลังโหลด ข้อผิดพลาดในการดึง (`telemetry-error`, role alert) และเหตุผลเมื่อการรัน
  เป็น `failed`/`invalid` Console ไม่เปลี่ยน
- `ui/src/shell/Shell.tsx`: การรันที่แสดงผล = การรันล่าสุดที่จบแล้วและมี record
  เรียก `getTelemetry` หนึ่งครั้งต่อการรันที่จบ (effect ผูกกับ run id และ status)
  ไม่สนผลตอบกลับที่ล้าสมัย ข้อผิดพลาดบันทึกลง Console
- `ui/src/api/types.ts`: `RunRecord.residuals`, `Telemetry.downsampled`,
  `source_point_count`, ค่าช่องสัญญาณเป็น null ได้ (เปลี่ยนเฉพาะชนิด สเปกของ
  Codex บอกไม่ให้แตะ `ui/src/api/` แต่ยอมรับหลังรีวิวเพราะเพียงอธิบายฟิลด์ที่
  เซิร์ฟเวอร์ส่งอยู่แล้ว)
- `ui/src/run/useRunManager.ts` (ชนิด `RunClient.getTelemetry`),
  `ui/src/App.tsx` (ชนิดของ client), `ui/src/shell/shell.css`
- เทสต์ใหม่: `ui/src/results/telemetry.test.ts`, `residuals.test.ts`,
  `TelemetryChart.test.tsx`, `panels.test.tsx`,
  `ui/src/shell/BottomPanelResults.test.tsx` (เทสต์ใหม่ 11 รายการ)

## การตัดสินใจ

- การเกินค่าเผื่อใช้เกณฑ์แสดงผลของ UI ตามหน่วย เพราะ API ไม่ได้เปิดเผยค่าเผื่อ
  ของโมเดล เกณฑ์นี้ไม่เปลี่ยนสถานะของการรัน และมีป้ายว่าไม่ใช่เกณฑ์การตรวจสอบ
  ความถูกต้อง งานต่อไปอาจให้ API เปิดเผย `energy_relative_tolerance` ของโมเดล
  corridor
- เครื่องหมายเหตุการณ์มาจากข้อมูลเท่านั้น (การเปลี่ยน lap index และจุดจบการรัน)
  ไม่สร้างเหตุการณ์ขึ้นเอง
- `TelemetryChart` ใช้ key เป็น run id และกรองช่องที่เลือกให้เหลือเฉพาะช่องที่มีอยู่
  การรันถัดไปของ study อื่นจึงทำให้ล่มไม่ได้

## ผู้ทำ

Codex เขียนโค้ดและเทสต์ (`artifacts/codex315_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-055128.log`) และการแก้ตามรีวิว
(`artifacts/codex315_fix.md`, log `.loop/codex/20261129-055733.log`: query ของ
เทสต์ที่ล้ม การล่มเมื่อการรันถัดไปมีช่องสัญญาณต่างกัน การดึงเทเลเมทรีซ้ำ เทสต์
integration ที่ขาด การจัดรูปแบบ) Claude เขียนสเปก รีวิว เพิ่ม `afterEach(cleanup)`
ที่ขาดใน `TelemetryChart.test.tsx` และเขียนเอกสาร

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ built in 475ms` |
| `npm --prefix ui run test` | 0 | `Test Files 12 passed (12)`, `Tests 45 passed (45)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (ย้าย `ui/node_modules` ออกชั่วคราว ตามรายงาน 312 ที่ยังเปิด) | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | `Ran 14 tests`, `OK` |

Gate 5 (Playwright บน Edge) ยังไม่ได้รัน เป็นงาน Work 321 (แผนแถว 318)

## ข้อจำกัด

- การรัน `npm --prefix ui run test` หนึ่งครั้ง ทันทีหลังย้าย `ui/node_modules`
  กลับ รายงาน `1 failed | 44 passed` โดยไม่ได้เก็บชื่อเทสต์ที่ล้ม การรันอีก 11 ครั้ง
  ต่อมา (สามครั้งภายใต้โหลดขนาน) ผ่านทั้งหมด 45/45 อาจเป็น `waitFor` หมดเวลาเมื่อ
  แคชยังเย็น เป็นรายการที่ต้องเฝ้าดู ยังไม่ใช่บั๊กที่ยืนยัน
- ตรวจกราฟใน jsdom เท่านั้น ยังไม่ได้ตรวจในเบราว์เซอร์จริง
- ค่าเผื่อสำหรับแสดงผลเป็นเกณฑ์ของ workbench ไม่ใช่ค่าเผื่อของโมเดล
- ผลทั้งหมดยังเป็น Level-0

## งานต่อไป

- Work 316 (แผนแถว 313): Circuit workspace มีการ์ดแคตตาล็อกและ `track-map`
  2 มิติจาก polyline ของ corridor เส้นทางรถระบายสีตามความเร็ว
