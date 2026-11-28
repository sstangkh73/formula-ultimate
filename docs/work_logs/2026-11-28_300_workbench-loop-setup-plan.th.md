# แผน Work 300: แผน Workbench UI และ Auto-Loop ของงานนี้

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-28_300_workbench-loop-setup-plan.md`

## วัตถุประสงค์

เตรียมงานส่ง STEM2Connect AI Hackathon คือแพลตฟอร์มทดลองและปรับจูนรถที่ครอบโมเดล Level-0 เดิม
ด้วย UI แบบ workbench สไตล์โปรแกรม CAD โดยไม่ต้องใช้ CLI เขียนแผนแบบละเอียด และตั้ง auto-loop
Claude + Codex แยกต่างหากเพื่อทำตามแผนทีละ work item

## ขอบเขต

- Branch `loop/workbench-ui` แยกจาก `loop/functional-composition-v2` ที่ `9517089`
  ไม่แตะลูปวิจัย (goal v2) และไฟล์ของมัน
- แผนละเอียด: `docs/plans/workbench_ui_v1/PLAN.md` (+ `.th.md`)
- โฟลเดอร์ลูปใหม่ `auto-loop-workbench/`: goal, prompt, README, runner, ตัวตัดสิน (`verify.ps1`),
  สะพานไป Codex, ไฟล์ความจำ progress และสัญญา acceptance (ชุดทดสอบ API ภาษา Python
  และสเปก end-to-end ของ Playwright)
- กฎลูปที่เพิ่มสำหรับ goal นี้: ข้อความ commit ต้องอธิบายละเอียดพร้อม body และถ้าเจอบั๊กในงานที่
  commit ไปแล้ว ต้องเขียน problem report และแก้ใน work item ใหม่แยกต่างหาก
- `.gitignore`: `node_modules/` และโฟลเดอร์ e2e ที่ถูกคัดลอก

## เลข work item

work item ของ workbench ใช้เลขตั้งแต่ 300 ขึ้นไป เพื่อไม่ให้ชนกับเลขของลูปวิจัย (164 ขึ้นไป) บนอีก branch

## การตรวจสอบ

1. `python -m py_compile` กับชุด acceptance
2. `python -m unittest discover -s auto-loop-workbench/acceptance` ต้อง fail ด้วยเหตุผลที่คาดไว้เท่านั้น
   (ยังไม่มี package `formula_ultimate.workbench`) ไม่ใช่เพราะ syntax หรือ import ของชุดทดสอบผิด
3. `pwsh -File auto-loop-workbench/run-loop.ps1 -PreflightOnly` คืนค่า 0
4. Gate 1 และ Gate 2 ผ่าน (`check_material_publication_boundary.py`,
   `python -m unittest discover -s tests`)
5. ไฟล์ Markdown ภาษาอังกฤษใหม่ทุกไฟล์มีฉบับภาษาไทยคู่กัน
6. `git diff --cached --check` สะอาด

## เกณฑ์ความสำเร็จ

แผนและลูปถูก commit แล้ว preflight ผ่าน และเริ่มลูปได้ด้วยคำสั่งเดียว

## ความเสี่ยง

- สัญญา acceptance เขียนก่อนมีโค้ด ถ้าสัญญาผิดจะพาลูปไปผิดเป้า วิธีลดความเสี่ยง: สัญญาทดสอบพฤติกรรม
  ภายนอก (HTTP API, บริเวณ `data-testid`) ไม่ใช่โครงสร้างภายใน
- ลูปทุกรอบใช้งบทั้ง Claude และ OpenAI
- Codex ทำงานโดยไม่มีเครือข่าย การติดตั้ง dependency จึงให้ Claude ในลูปทำ โดยระบุเวอร์ชันแน่นอน
- ชุด e2e ใช้ Microsoft Edge ที่ติดตั้งอยู่แล้ว (`channel: msedge`) จึงไม่ต้องดาวน์โหลดเบราว์เซอร์

## สิ่งที่ไม่ทำ

- ไม่แก้โมเดลฟิสิกส์ goal v2 ของงานวิจัย หรือเทสต์เดิม
- ไม่ deploy ขึ้น cloud ไม่ merge เข้า `main` ไม่ push
- Workbench ไม่อ้างว่าผ่านการ validate ทางฟิสิกส์ ผลทุกชิ้นยังติดป้าย Level-0
