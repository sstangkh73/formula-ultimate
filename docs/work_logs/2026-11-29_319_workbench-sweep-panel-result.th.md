# ผลลัพธ์ Work 319: แผง sweep และ heatmap ของ metric หลัก

ต้นฉบับภาษาอังกฤษ: `2026-11-29_319_workbench-sweep-panel-result.md`

Status: Completed

แผน: `2026-11-29_319_workbench-sweep-panel-plan.md`

## ไฟล์ที่เปลี่ยน

- `ui/src/sweep/grid.ts` (ใหม่): `linspace`, `defaultAxis` (±20 % ของค่าปัจจุบัน
  ตัดให้อยู่ในขอบเขต ใช้ขอบเขตเต็มเมื่อช่วงว่าง), `validateAxes` (ขอบเขต, min < max,
  2..20 จุด, ไม่ใช้พารามิเตอร์ซ้ำ, ไม่เกิน 400 จุดในกริด), `colourFor` (ขึ้นกับทิศทาง
  ใช้ `speedColour` ซ้ำ), `heatmapCells` (ลำดับ row-major ของ API
  `index = i0 * len(axis1) + i1`)
- `ui/src/sweep/SweepPanel.tsx` (ใหม่): `sweep-panel` ในแผงคุณสมบัติของ workspace
  Simulate: `sweep-dimensions`, ต่อแกน `sweep-axis-<i>-param/-min/-max/-steps`,
  `sweep-error-*` ในบรรทัด, `sweep-size`, `sweep-start` และหมายเหตุว่า run ของ sweep
  เป็น run ของ API ที่อยู่นอกประวัติ run
- `ui/src/sweep/SweepResult.tsx` (ใหม่): `sweep-result` ในวิวพอร์ต มี `sweep-status`
  (เสร็จ/ทั้งหมด, จำนวนที่ล้มเหลว), claim Level-0, `sweep-close`, 1D `sweep-line`
  (ช่องว่างและ `sweep-missing` สำหรับจุด null/ล้มเหลว), 2D `sweep-heatmap`
  (`sweep-cell` ต่อจุด, `fu-sweep-cell-missing` สีเทา, `sweep-legend` พร้อมหน่วยและ
  ด้านที่ดีกว่า), `sweep-best`, `sweep-table`
- `ui/src/shell/Shell.tsx`: state ของ sweep, POST และ poll ด้วยตัวนับ generation และ
  ref ของ timeout ที่ถูกล้าง (sweep ใหม่, เปลี่ยน study, unmount) error แสดงในผลและ
  ใน Console, action ของ ribbon
- `ui/src/shell/PropertyPanel.tsx` (ช่อง `extra`), `ui/src/shell/Ribbon.tsx` และ
  `ui/src/shell/workspaces.ts` (action `sweep-1d`/`sweep-2d`), `ui/src/App.tsx`
  (`createSweep`, `getSweep`), `ui/src/api/types.ts` (`SweepPoint`, ฟิลด์เต็มของ
  `SweepResult`), `ui/src/shell/shell.css`
- การทดสอบ (ใหม่): `ui/src/sweep/grid.test.ts`, `ui/src/sweep/SweepShell.test.tsx`
  (10 รายการ)
- เอกสาร: ผลนี้ แผน รายงานปัญหา
  `docs/problem_reports/2026-11-29_320_parameterform-test-flaky-first-run.md`
  (Open) และ progress

## การตัดสินใจ

- `sweep-start` อยู่ในแผงคุณสมบัติของ Simulate และผลอยู่ในวิวพอร์ตของ Simulate
  เพราะ e2e spec คลิก `sweep-start` ทันทีหลัง run โดยไม่เปลี่ยน workspace วิวพอร์ต SVG
  ปกติยังคงอยู่เมื่อไม่แสดง sweep (`Shell.test.tsx` อ่านมัน)
- หน่วยอยู่ใน label (`Min (J)`) ไม่อยู่ใน element ที่ข้อความทั้งหมดเป็นหน่วยเปล่าๆ
  เพราะ `Shell.test.tsx` ที่ถูกป้องกันใช้ `getByText('J')`
- draft ของ sweep รีเซ็ตเฉพาะเมื่อ study id หรือจำนวนแกนเปลี่ยน การแก้ฟอร์ม
  พารามิเตอร์จึงไม่ลบช่วงที่พิมพ์ไว้

## ข้อบกพร่องจากการรีวิวที่แก้แล้ว (รอบแก้ของ Codex)

- `heatmapCells` หารด้วยความยาวของแกน 0 ทำให้แถวและคอลัมน์สลับกันในกริดที่ไม่เป็น
  สี่เหลี่ยมจัตุรัส การทดสอบแรกใช้กริด 2×2 จึงมองไม่เห็น ตอนนี้การทดสอบ 3×2 ตรวจทุกช่อง
  และการทดสอบ Shell ตรวจตำแหน่งช่อง
- span หน่วยเปล่าทำให้ `Shell.test.tsx` ที่ถูกป้องกันล้มเหลว (`Found multiple
  elements with the text: J`)
- draft รีเซ็ตทุกครั้งที่ฟอร์มเปลี่ยน; 2D ถูกบังคับกลับเป็น 1D ก่อนโหลด study; การเปลี่ยน
  study จาก browser tree ไม่ล้าง sweep; timeout ของการ poll ที่ค้างไม่ถูกล้าง; JSX แน่น
  บรรทัดเดียว
- บั๊กในการทดสอบ: 21×20 = 420 (ไม่ใช่ 441), query ก่อนโหลด study, `getByTestId` ที่
  เจอหลายตัว

## การตรวจสอบ

| คำสั่ง | Exit | ผล |
|---|---|---|
| `npm --prefix ui run test` (หลัง Codex รอบ 1) | 1 | `6 failed | 85 passed (91)` (ข้อบกพร่องข้างบน) |
| `npm --prefix ui run test` (หลังรอบแก้) | 0 | `Test Files 26 passed (26)`, `Tests 92 passed (92)` |
| `npm --prefix ui run build` | 0 | build สำเร็จ มีเพียงคำเตือนขนาด chunk ของ Vite |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (ย้าย `ui/node_modules` ออก) | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | Gate 3 `Ran 14 tests`, `OK` |
| `npm --prefix ui run test` (รันแรกหลังย้าย `node_modules` กลับ) | 1 | `1 failed | 91 passed (92)`: `ParameterForm.test.tsx` หา `param-error-mass` ไม่เจอ (flaky, มีอยู่ก่อน, รายงาน 320) |
| `npm --prefix ui run test` ×3 ทันทีหลังจากนั้น | 0 | `Tests 92 passed (92)` ทุกครั้ง |

Gate 5 (e2e) ไม่ได้รัน เป็นแถว "318" ของแผน ซึ่งเป็นงานถัดๆ ไป `verify.ps1` แบบเต็มยังล้มเหลว
ที่ Gate 2 ขณะที่มี `ui/node_modules` (รายงาน 312 ที่ยังเปิด)

## ข้อจำกัด

- ผล sweep ถูกทดสอบกับ client ปลอมใน jsdom เท่านั้น ยังไม่ได้ทดสอบกับ API จริงหรือ
  ในเบราว์เซอร์
- ไม่มีการยกเลิก (ไม่มี API) sweep ที่กำลังรันยังคง run ในคิวของ pool สอง worker และ
  อาจทำให้ run ถัดไปและ optimizer ช้าลง
- metric เป็น metric หลักของ study เสมอ ผลเป็น Level-0

## งานต่อ

- Work 320: แก้การทดสอบ ParameterForm ที่ flaky (รายงาน 320, บั๊กมาก่อน)
- จากนั้น Work 321+: แผนแถว "317" (workspace AI Tune: แผง optimizer และแผง assistant)
