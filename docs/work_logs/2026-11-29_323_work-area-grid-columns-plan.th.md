# แผน Work 323: ให้ลูกทุกตัวของพื้นที่ทำงานมีคอลัมน์กริดของตัวเองเพื่อให้ viewport แสดงผล

ต้นฉบับภาษาอังกฤษ: `2026-11-29_323_work-area-grid-columns-plan.md`

Status: Completed

แก้บั๊ก (บั๊กก่อน) รายงานปัญหา:
`docs/problem_reports/2026-11-29_323_work-area-grid-hides-viewport.md`

## วัตถุประสงค์

ทำให้ viewport มองเห็นได้ที่ 1280×800 `.fu-work-area` ใน
`ui/src/shell/Shell.tsx` มีแม่แบบคอลัมน์สามแทร็ก (`browser 1fr property`)
แต่มีลูกห้าตัว (browser, splitter, คอลัมน์กลาง, splitter, property panel)
คอลัมน์กลางจึงถูกห่อไปอยู่ในคอลัมน์กว้าง 280 px และ viewport สูงศูนย์
(Gate 5 `CAD-style shell is complete` ล้มเหลว)

## ขอบเขตและไฟล์ที่วางแผน

- Codex เขียน: `ui/src/shell/Shell.tsx` (แม่แบบ
  `${browserWidth}px 5px minmax(0, 1fr) 5px ${propertyWidth}px`) และการทดสอบ
  ถดถอยใหม่ `ui/src/shell/WorkAreaGrid.test.tsx`
- Claude: รายงาน, spec, รีวิว, วัดเลย์เอาต์ใน Edge, เอกสาร, progress, commit
- ไม่เปลี่ยน dependency, API, ฟิสิกส์ หรือการทดสอบเดิม

## การตรวจสอบ

- การทดสอบใหม่ล้มเหลวกับ `Shell.tsx` เดิม และผ่านกับฉบับใหม่
- `npm --prefix ui run build` และ `npm --prefix ui run test` exit 0
- สคริปต์วัดเลย์เอาต์ใน Edge (`artifacts/diag/viewport.mjs`): viewport สูง > 0
  และพื้นที่ทำงานมีแถวเดียว
- `verify.ps1 -RegressionOnly` แล้ว `verify.ps1` เต็ม (Gate 5 test 1 ต้องผ่าน;
  test 5 ยังล้มเหลวจนกว่าจะถึงแถวแผน 317 คือ AI Tune workspace)

## เกณฑ์ความสำเร็จ

Gate 1–4 ผ่าน; Gate 5 `CAD-style shell is complete` ผ่าน

## ความเสี่ยง

- การคำนวณลาก splitter อาจอิงรายการแทร็กเดิม ความกว้างยังอยู่ใน
  `browserWidth`/`propertyWidth` การลากจึงไม่เปลี่ยน

## สิ่งที่ไม่ทำ

AI Tune workspace (รายการถัดไป) และการปรับสไตล์เลย์เอาต์อื่น
