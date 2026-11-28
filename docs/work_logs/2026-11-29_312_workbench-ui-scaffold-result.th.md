# ผลงาน Work 312: โครงเริ่มต้นของ UI

ต้นฉบับภาษาอังกฤษ: `2026-11-29_312_workbench-ui-scaffold-result.md`

แผน: `2026-11-29_312_workbench-ui-scaffold-plan.md` Status: Completed

## ไฟล์ที่เปลี่ยน

- `ui/package.json`, `ui/package-lock.json`: สคริปต์ `build`
  (`tsc --noEmit && vite build`), `test` (`vitest run`), `dev`; เวอร์ชันแน่นอน
  react 19.3.1, react-dom 19.3.1; dev vite 8.4.0, @vitejs/plugin-react 6.3.0,
  typescript 5.9.3, vitest 5.1.2, jsdom 31.0.1, @testing-library/react 16.3.3,
  @testing-library/dom 10.4.2 (ระบุชัดเพราะเป็น peer ของไลบรารี React),
  @types/react 19.3.3, @types/react-dom 19.3.0, @playwright/test 1.65.1
- `ui/index.html`, `ui/vite.config.ts` (dev proxy `/api` →
  `127.0.0.1:8000`, Vitest jsdom, ยกเว้น `e2e-acceptance/**`),
  `ui/tsconfig.json` (strict)
- `ui/src/theme/tokens.ts` (token สี ฟอนต์ ระยะ และมุมโค้งของธีมมืด;
  `relativeLuminance` (WCAG); `applyTokens` → ตัวแปร CSS `--fu-*`),
  `ui/src/theme/theme.css` (สีมืดสำรองก่อนตัวแปร, `overflow-x: hidden`,
  `.fu-num` ตัวเลข monospace แบบ tabular)
- `ui/src/api/types.ts` (ชนิดข้อมูลตามสัญญา, `isTerminal`),
  `ui/src/api/client.ts` (`createApiClient` ครบทุก endpoint ใน `GOAL.md`,
  `ApiError` ที่มี `status` และ `detail`, `pollUntilTerminal` มี timeout และ
  abort)
- `ui/src/App.tsx`, `ui/src/main.tsx`: แอปชั่วคราวที่โหลด study แสดง
  `claim-badge` ของ study ที่เลือก และแสดง error ของ API ใน element
  `role="alert"`
- การทดสอบ: `ui/src/theme/tokens.test.ts`, `ui/src/api/client.test.ts`,
  `ui/src/App.test.tsx` (Vitest 9 รายการ), `tests/test_workbench_static_ui.py`
  (2 รายการ ข้ามเมื่อไม่มี FastAPI)
- `docs/problem_reports/2026-11-29_312_bilingual-test-scans-ui-node-modules.md`
  และ `.th.md` (Open)

## การตัดสินใจ

- TypeScript 5.9.3 แทน 7.0.2: 7.x เป็นคอมไพเลอร์ native ใหม่ 5.9 ใช้
  `tsc --noEmit` ที่พิสูจน์มานาน
- แก้หลังรีวิว (Claude): `<select>` ของ Codex มี option ว่างที่ disabled เป็น
  placeholder ทำให้ค่า option ไม่ใช่ study id ทั้งหมดตามที่ `GOAL.md` กำหนด
  ตอนนี้ select เป็นแบบ controlled เริ่มที่ study แรก และ claim badge ตาม study
  ที่เลือก การทดสอบคาด 2 option และค่า `full_race` จัดรูป `App.tsx` ใหม่จาก
  บรรทัดเดียวที่แน่นเกินไป
- ไม่แก้ `app.py`: static mount จาก Work 302 เสิร์ฟ `index.html` ที่ `/` อยู่แล้ว
  และไม่บัง `/api/*` (การทดสอบใหม่พิสูจน์)

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ 19 modules transformed`, `dist/assets/index-AXhlvHSO.js 221.78 kB` |
| `npm --prefix ui run test` | 0 | `Test Files 3 passed (3)`, `Tests 9 passed (9)` |
| `python -m unittest tests.test_workbench_static_ui -v` | 0 | `Ran 2 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (มี `ui/node_modules`) | 2 | Gate 1 PASS; Gate 2 `FAILED (failures=177, skipped=11)` ทั้งหมดใน `test_every_english_markdown_has_a_thai_companion` บน `ui/node_modules/**.md` (`artifacts/verify312.txt`) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (ย้าย `ui/node_modules` ไป `artifacts/ui-node_modules-parked`) | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3) | 0 | `Ran 14 tests`, `OK` |
| `npm --prefix ui run build && npm --prefix ui run test` (Gate 4) | 0 | ตามข้างบน |

ไม่ได้รัน Gate 5: `data-testid` ของ shell มาใน Work 313 เป็นต้นไป จึงคาดว่า
ไม่ผ่าน

## ข้อจำกัด

- `verify.ps1` เต็มผ่านไม่ได้ขณะมี `ui/node_modules` เพราะการทดสอบสองภาษาที่
  ถูกป้องกันสแกนเข้าไป (รายงานปัญหา 312 ต้องให้เจ้าของแก้) Gate 1–2 ตรวจบน
  tree ที่ track โดยย้าย dependency ออกชั่วคราว
- sandbox ของ Codex รัน `vitest` (`spawn EPERM`) และการทดสอบ Python
  (`WinError 5`) ไม่ได้ Claude รันการตรวจทั้งหมด
- แอปยังเป็นตัวชั่วคราว ยังไม่มี CAD shell ไม่มีส่วนใดเป็นผลฟิสิกส์

## งานต่อ

- เจ้าของ: เพิ่ม `"node_modules"` ใน `excluded_parts` ของ
  `tests/test_repository_contract.py` (รายงานปัญหา 312)
- Work 313: CAD layout (แผนแถว "310")

ผู้ทำ: Codex เขียนไฟล์ UI ทั้งหมดและการทดสอบ Python จาก
`artifacts/codex312_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-035014.log`) Claude ติดตั้งแพ็กเกจ
รีวิว diff แก้ select รันการตรวจทั้งหมด และเขียนเอกสาร
