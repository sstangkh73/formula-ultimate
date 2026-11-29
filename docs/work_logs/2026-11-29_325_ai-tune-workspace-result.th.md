# ผลงาน Work 325: เวิร์กสเปซ AI Tune (แผงออปติไมเซอร์และผู้ช่วย)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_325_ai-tune-workspace-result.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `ui/src/tune/optimizer.ts` (ใหม่): ขอบเขตตัวแปรเริ่มต้น (ค่าฐาน ±10 % จำกัดในขอบเขตของ study)
  และการตรวจสอบตัวแปรและ budget
- `ui/src/tune/OptimizerPanel.tsx` (ใหม่): แถวตัวแปร, budget (ค่าเริ่มต้น 6), `optimizer-start`,
  `optimizer-progress`, `optimizer-best` ("Best so far" ระหว่างรัน, "Best" เมื่อเสร็จ),
  `optimizer-baseline` พร้อมผลต่าง, `optimizer-apply-best`, `optimizer-error`, หมายเหตุ Level-0
- `ui/src/tune/AssistantPanel.tsx` (ใหม่): `assistant-explain`, `assistant-provider` (provider และ model),
  `assistant-explained-run`, `assistant-text`, `assistant-evidence`, `assistant-suggestion` พร้อม
  `assistant-apply-<i>` ("Run with this value" ระบุว่ายังไม่ได้ทดสอบจนกว่าจะรัน), `assistant-error`
- `ui/src/shell/Shell.tsx`: สร้างและ poll ออปติไมเซอร์พร้อม generation guard, บรรทัดคอนโซล,
  explain ของผู้ช่วยพร้อม generation guard, คำแนะนำเป็นรันใหม่ผ่าน `useRunManager.start`,
  รีเซ็ตเมื่อเปลี่ยน study, ทั้งสองแผงใน property panel ของ AI Tune, action ของ ribbon
- `ui/src/shell/workspaces.ts`, `ui/src/shell/Ribbon.tsx`: action ribbon `optimizer-start` และ `assistant-explain`
- `ui/src/App.tsx`: ส่ง `createOptimization`, `getOptimization`, `explainRun` เป็น `tuneClient`
- `ui/src/api/types.ts`: `baseline` และ `best` เป็น null ได้, ฟิลด์เสริม `metric_unit`, `budget`,
  `claim_level`, `error`; `AssistantResponse.model`
- `ui/src/shell/shell.css`: สไตล์แผงในธีมมืด
- เทสต์ (ใหม่): `ui/src/tune/optimizer.test.ts`, `ui/src/tune/TuneShell.test.tsx`,
  `ui/src/tune/TuneFailures.test.tsx`

## การตัดสินใจ

- ทั้งสองแผงอยู่ในช่อง `extra` ของ property panel แบบเดียวกับแผง sweep เลย์เอาต์ viewport จึงไม่เปลี่ยน
- `optimizer-best` แสดงการประเมินจริงที่ดีที่สุดจนถึงตอนนี้ระหว่างรัน (ป้าย "Best so far");
  เมตริกที่เป็น null แสดง "no completed evaluation" ไม่แสดงตัวเลข
- คำตอบของผู้ช่วยบันทึกว่าอธิบายรันใด เพราะรันล่าสุดอาจเปลี่ยนหลังได้คำตอบ
- คำสั่ง ribbon "Start optimizer" คลิกปุ่มของแผงเพื่อใช้การตรวจสอบเดียวกัน; ถ้าปุ่มถูกปิดจะบันทึก "not available"

## การรีวิวโดย Claude

เวอร์ชันแรกของ Codex มี `useState`/`useEffect` ที่ไม่ได้ใช้ใน `AssistantPanel`, ไม่ผูกคำตอบกับรันที่อธิบาย,
ไม่ป้องกันคำขอ explain เมื่อเปลี่ยน study และไม่มีเทสต์กรณีล้มเหลวตามสเปก Claude ลบ state ที่ไม่ใช้,
เพิ่ม `assistant-explained-run` และ generation guard ของผู้ช่วย และเพิ่ม `TuneFailures.test.tsx`
(best so far, การปรับค่าล้มเหลว, ข้อผิดพลาดคำขอ 422, รายละเอียด 503 ที่ระบุ `ANTHROPIC_API_KEY`
โดยไม่สร้างข้อความขึ้นเอง, รหัสรันที่อธิบาย)

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui run build` | 0 | build สำเร็จ มีเพียงคำเตือน chunk-size เดิม |
| `npm --prefix ui run test -- src/tune` | 0 | `Tests 10 passed (10)` |
| `npm --prefix ui run test` (5 ครั้ง) | 0, 0, 0, 1, 0 | `107 passed`; ครั้งที่ล้มเหลว: `src/run/useRunManager.test.tsx > starts from the r shortcut` (เทสต์ flaky ที่มีอยู่เดิม ดูงานต่อ) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (ครั้งแรก) | 2 | Gate 2 ล้มเหลว: ไม่มี Thai companion ของ `ui/test-results/.../error-context.md` ที่ค้างจาก Gate 5 ครั้งก่อน |
| `mv ui/test-results artifacts/ui-test-results-325a` | 0 | |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests`, `OK (skipped=11)`; Gate 3 `Ran 14 tests`, `OK`; Gate 4 `Tests 107 passed (107)`; Gate 5 `5 passed (1.0m)`; `ALL GATES PASSED` |

การรันของ Codex ใน sandbox เริ่ม Vitest worker ไม่ได้ (`spawn EPERM`); รันได้เพียงเทสต์เฉพาะส่วน (ผ่าน 5)
Log: `auto-loop-workbench/.loop/codex/20261129-121824.log`

## ข้อจำกัด

- ผลลัพธ์เป็นรันโมเดล Level-0; UI ไม่ได้ยืนยันความถูกต้อง
- ทดสอบผู้ช่วยด้วย provider `fake` และ mock เท่านั้น ไม่มีการเรียก Anthropic จริง
- แถว 317a ถึง 317c (ชั้น provider, tool registry, chat) ยังไม่ทำ

## งานต่อ

- บั๊ก (งานถัดไป Work 326): `starts from the r shortcut` flaky (1 ใน 5 ครั้งของการรันเต็ม,
  `createRun` ถูกเรียก 0 ครั้ง) สาเหตุที่สงสัย ยังไม่พิสูจน์: `useShortcuts` ผูก handler `keydown`
  ใน passive effect การกดปุ่มระหว่าง render ที่เปิดปุ่มรันกับ effect อาจเรียก `onRun` ที่ค้างเก่า
  โค้ดจาก Work 313/314 (`d385b34`, `2bcbdf6`)
