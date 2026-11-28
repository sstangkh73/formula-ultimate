# แผนงาน Work 312: โครงเริ่มต้นของ UI

ต้นฉบับภาษาอังกฤษ: `2026-11-29_312_workbench-ui-scaffold-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 2 แถว "309" (สร้าง
`ui/`) หมายเลขงานเลื่อนไปสอง (301 และ 307 เป็นงานแก้ loop) แถวนี้จึงใช้ 312

## วัตถุประสงค์

สร้าง frontend ใน `ui/` เพื่อให้ Gate 4 (`npm --prefix ui run build` และ
`npm --prefix ui run test`) ผ่านได้: Vite + React + TypeScript + Vitest,
design tokens, ธีมมืด, API client แบบมีชนิดข้อมูลตามสัญญา HTTP ของ workbench
และแอปขั้นต่ำที่โหลดรายการ study จาก `/api/studies` และแสดงระดับข้ออ้าง
Level-0 FastAPI เสิร์ฟไดเรกทอรี static ได้แล้ว (`create_app(static_dir=...)`,
Work 302) งานนี้เพิ่มการทดสอบว่าเสิร์ฟ `index.html` ที่ build แล้วที่ `/`
ขณะที่ `/api/*` ยังมีลำดับก่อน

## ขอบเขต

- Claude ติดตั้งเวอร์ชันแน่นอน (ใช้เครือข่าย): `react@19.3.1`,
  `react-dom@19.3.1`; dev `vite@8.4.0`, `@vitejs/plugin-react@6.3.0`,
  `typescript@5.9.3` (เลือก 5.x แทน 7.0 เพื่อใช้ `tsc` ที่พิสูจน์แล้ว),
  `vitest@5.1.2`, `jsdom@31.0.1`, `@testing-library/react@16.3.3`,
  `@types/react@19.3.3`, `@types/react-dom@19.3.0`,
  `@playwright/test@1.65.1` และ commit `ui/package-lock.json`
- Codex เขียน: `ui/index.html`, `ui/vite.config.ts` (dev proxy `/api` →
  `127.0.0.1:8000`, Vitest jsdom), `ui/tsconfig.json`, `ui/src/main.tsx`,
  `ui/src/App.tsx`, `ui/src/theme/tokens.ts`, `ui/src/theme/theme.css`,
  `ui/src/api/types.ts`, `ui/src/api/client.ts`, unit test ใต้
  `ui/src/**/*.test.ts(x)` และ `tests/test_workbench_static_ui.py`
- สคริปต์ใน `package.json`: `build` = `tsc --noEmit && vite build`,
  `test` = `vitest run`

## การตรวจสอบ

- `npm --prefix ui run build` exit 0, `npm --prefix ui run test` exit 0
- `python -m unittest tests.test_workbench_static_ui -v`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gate 1 และ 2 ต้องผ่าน) แล้วรัน verify เต็ม คาดว่า Gate 4 ผ่าน Gate 5 ไม่ผ่าน
  (`data-testid` ของ shell มาในงานถัดไป)

## เกณฑ์ความสำเร็จ

Gate 1–4 ผ่าน; API client ครอบคลุมทุก endpoint ใน `GOAL.md` และแปลง response
ที่ไม่ใช่ 2xx เป็น error ที่มี HTTP status และ `detail`; luminance ของพื้นหลัง
body จาก theme tokens ต่ำกว่า 0.2

## ความเสี่ยง

- เวอร์ชันหลักใหม่ (Vite 8, Vitest 5) อาจเปลี่ยน config; Claude ตรวจ build เอง
- sandbox ของ Codex อาจรัน npm ไม่ได้; Claude รันการตรวจทั้งหมด

## สิ่งที่ไม่ทำ

CAD layout, shell ที่มี `data-testid`, ฟอร์มพารามิเตอร์, กราฟ (งานถัดไป)
ไม่แก้ฟิสิกส์ ไม่ทำงาน Gate 5
