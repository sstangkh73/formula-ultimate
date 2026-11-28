# Formula Ultimate Workbench v1: แผนละเอียด

ต้นฉบับภาษาอังกฤษ: `PLAN.md`

สถานะ: Active (กำหนดโดย Work 300) ลูปใน `auto-loop-workbench/` ทำตามแผนนี้ รอบละหนึ่ง work item
ตามลำดับด้านล่าง

## 1. วัตถุประสงค์

งานส่ง STEM2Connect AI Hackathon เป็น **แพลตฟอร์มทดลองและปรับจูนรถ** ไม่ใช่เป้าหมายวิจัยของโปรเจกต์
(การค้นพบรถแบบ free-topology) ผู้ใช้ตั้งค่ารถ เลือกสนาม รันการจำลอง อ่าน telemetry ปรับจูน setup
และขอให้ AI ช่วย ทั้งหมดทำด้วยการคลิกใน UI ไม่ต้องใช้ CLI อีกต่อไป

ฟิสิกส์ยังอยู่ในโมเดล Python เดิมที่มีเทสต์รองรับ Workbench เพิ่ม HTTP API ครอบโมเดลเหล่านั้น และ UI
บนเบราว์เซอร์ไว้ด้านบน ผลทุกชิ้นยังคงมีระดับความน่าเชื่อถือ (Level-0, synthetic หรือ reduced-order),
residual ของกฎการอนุรักษ์ และ replay metadata แบบ deterministic

## 2. ผู้ใช้และหน้าตา

- ผู้ใช้: นักเรียนสาย STEM และนักศึกษาวิศวะ ส่วนใหญ่เคยใช้โปรแกรม CAD 3D แบบ parametric
- ต้นแบบหน้าตา: layout ของ CAD 3D แบบ parametric ที่ Autodesk Fusion ใช้ (SolidWorks และ Inventor
  ใช้รูปแบบเดียวกัน) คือเมนูแอปและแถบ quick access, ตัวสลับ workspace, ribbon ที่จัดกลุ่มคำสั่ง,
  browser tree ด้านซ้าย, viewport ตรงกลางพร้อม view cube และแถบนำทาง, แผงคำสั่งและพารามิเตอร์
  ด้านขวา, timeline ด้านล่าง และ status bar
- เราลอก **เฉพาะรูปแบบการจัดหน้าจอ** ไม่ใช้โลโก้ ไอคอน ชื่อ สี หรือทรัพย์สินแบรนด์อื่นของผู้ผลิต CAD
  รายใด ไอคอนใช้ชุด open-source (Lucide)
- ธีมมืด ตัวเลขใช้ monospace และมีหน่วย SI กำกับทุกค่า

```
┌ [≡ File] [save][undo][redo]        Formula Ultimate Workbench            [?] ┐
├ Workspace ▾ │ SETUP │ CIRCUIT │ SIMULATE │ RESULTS │ AI TUNE │                 │
├ Ribbon: [New Study ▾] [Vehicle: Mass Energy Thermal] [Run ▶ Stop ■ Sweep ▾]   │
├ BROWSER ─────────┬──────────────────────────────────┬ PARAMETERS ─────────────┤
│ ▾ Setup A        │  Viewport: แผนที่สนาม / 3D        │ Tractive force [4500] N │
│   ▸ Powertrain   │  ตำแหน่งรถ ระบายสีตามความเร็ว       │ Onboard energy [ … ] J  │
│   ▸ Energy store │                       [view cube] │ ⚠ Level-0 synthetic     │
│ ▸ Circuit        │ [pan][zoom][fit][display]        │        [OK] [Cancel]    │
│ ▸ Studies / Runs ├──────────────────────────────────┴─────────────────────────┤
│                  │ Telemetry | Residuals | Console | Replay                     │
├ TIMELINE ◀ ▶ ⏯ ──●──────── t = 42.3 s │ Run 1 · Run 2 · Run 3                  │
└ Status: completed · seed 0 · race-level0-v1 · sha256 9f3a…                     ┘
```

| ส่วนประกอบแบบ CAD | ความหมายใน Workbench |
|---|---|
| ตัวสลับ workspace | Setup / Circuit / Simulate / Results / AI Tune แต่ละอันเปลี่ยนชุดปุ่มบน ribbon |
| Browser tree | กลุ่มพารามิเตอร์ของรถ, สนาม, study, ผลรัน คลิกขวา: duplicate, rename, compare |
| แผงคำสั่ง / พารามิเตอร์ | ฟอร์มที่สร้างจาก schema: หน่วย, ขอบเขต, tooltip, ข้อความ error, OK/Cancel |
| View cube + แถบนำทาง | หมุน เลื่อน ซูม และ fit แผนที่สนามหรือมุมมอง 3D |
| Timeline | เล่น replay ตามเวลา และประวัติผลรัน |
| Shortcut | `R` รัน, `Esc` หยุด, `F` fit มุมมอง |

## 3. สถาปัตยกรรม

```
ui/ (React + TypeScript + Vite)  ⇄ HTTP/JSON ⇄  formula_ultimate.workbench (FastAPI)
  เปลือกแบบ CAD, กราฟ, แผนที่,                     study registry, run manager,
  มุมมอง 3D, แผงปรับจูนและ AI                       sweep, optimizer, assistant
                                                      │
                                                      ▼
                         formula_ultimate.physics / simulation (ไม่แก้)
```

- `src/formula_ultimate/workbench/`: API ภาษา Python, run manager, การเก็บข้อมูลใน data directory
  (ค่าเริ่มต้น `artifacts/workbench/` ซึ่งถูก gitignore)
- `ui/`: frontend คำสั่ง `npm run build` เขียน `ui/dist/` ให้ API เสิร์ฟ คำสั่งเดียวจึงเปิดแอปทั้งหมด
  บน `127.0.0.1`
- API ผูกกับ localhost เป็นค่าเริ่มต้น
- สัญญา HTTP ถูกกำหนดใน `auto-loop-workbench/GOAL.md` และตรวจด้วย `auto-loop-workbench/acceptance/`

## 4. Study (สิ่งที่ผู้ใช้รันได้)

| `study_id` | โมเดล | ผู้ใช้ปรับอะไร | ผู้ใช้อ่านอะไร |
|---|---|---|---|
| `full_race` | `physics/race.py` `run_full_race` บนสนามจาก catalogue | แรงขับ, พลังงานบนรถ, ความร้อนทิ้ง, กำลังไฟฟ้าเสริม, คำสั่งระบายความร้อน, time step | เวลาแข่ง, พลังงานที่ใช้, อุณหภูมิ, derating, residual ของพลังงาน |
| `digital_race` | `physics/digital_race.py` `run_digital_race` | คำสั่ง pace รายรอบ, เหตุการณ์อากาศ/การจราจร, ขีดจำกัดการสึกหรอและความเสียหาย, seed | เวลาแข่ง, การสึกหรอ, ความเสียหาย, เหตุการณ์ด้านความน่าเชื่อถือ |
| `corridor_lap` | `simulation/integrated_lap_gate.py` บน corridor สังเคราะห์ | throttle, heading gain, cross-track gain, ขีดจำกัดมุมเลี้ยว | เวลาต่อรอบ, เส้นทางบนแผนที่, cross-track error, ระยะยุบช่วงล่าง, residual ของพลังงาน |

ข้อจำกัดที่รู้แล้ว: catalogue สนามจริงยังไม่มีข้อมูลรูปทรงเส้นกลางสนาม lap แบบ closed-loop จึงรันได้เฉพาะ
corridor สังเคราะห์ ทุก study แสดงข้อนี้ในระดับความน่าเชื่อถือ

## 5. Work item (ทำตามลำดับนี้)

แต่ละ item คือลูปหนึ่งรอบ: แผนสองภาษา, ลงมือทำ (Codex สำหรับโค้ดที่ขอบเขตชัด, Claude สำหรับออกแบบ
และตรวจงาน), เทสต์, ผลสองภาษา และ commit ที่อธิบายละเอียดหนึ่งครั้ง

### Phase 1: backend API

| Work | งาน | เสร็จเมื่อ |
|---|---|---|
| 301 | โครง package: `create_app`, `/api/health`, `python -m formula_ultimate.workbench`, กลุ่ม dependency เสริม `workbench` ใน `pyproject.toml`, เทสต์ข้ามเมื่อไม่มี FastAPI (CI ติดตั้งแค่ numpy) | เทสต์ health ผ่าน, CLI เปิดได้ |
| 302 | Study registry และ schema ของพารามิเตอร์ (name, label, unit, default, ขอบเขต, group, description), metric พร้อมทิศทาง, การจับคู่ `full_race` | acceptance ของ `/api/studies` ผ่าน |
| 303 | Run manager: thread pool, สถานะรัน, การเก็บข้อมูล, `result_sha256`, telemetry พร้อม downsampling, ความล้มเหลวที่มองเห็นได้ | acceptance ของรันและ telemetry ผ่านสำหรับ `full_race` |
| 304 | Study `digital_race` และ `corridor_lap`, `/api/circuits`, `/api/corridors` พร้อม polyline | ทั้งสาม study รันได้ |
| 305 | Setup (บันทึก/แสดงรายการ, เก็บถาวร) และการเทียบผลรัน | เทสต์ setup และ compare ผ่าน |
| 306 | Parameter sweep แบบ 1D และ 2D พร้อมขีดจำกัดขนาด grid | เทสต์ sweep ผ่าน |
| 307 | Optimizer แบบมี seed (ใช้แค่ numpy, ตัวแปรมีขอบเขต, มีงบจำนวนรัน, รวม baseline) | เทสต์ optimizer ผ่าน |
| 308 | AI assistant: provider `fake` สำหรับเทสต์, provider Anthropic ผ่าน SDK ทางการเมื่อตั้ง `ANTHROPIC_API_KEY`, ไม่เช่นนั้นตอบ `503` คำแนะนำถูกตรวจกับ schema และถือว่ายังไม่ได้ทดสอบจนกว่าจะรัน | เทสต์ assistant ผ่าน, ชุด API ทั้งหมดเขียว |

### Phase 2: เปลือก UI

| Work | งาน |
|---|---|
| 309 | สร้างโครง `ui/` (Vite, React, TypeScript, Vitest), design token, ธีมมืด, API client; FastAPI เสิร์ฟ `ui/dist` |
| 310 | Layout แบบ CAD: เมนูแอป, quick access, ตัวสลับ workspace, ribbon ตาม workspace, browser tree, แผงพารามิเตอร์, แท็บแผงล่าง, timeline, status bar, splitter ปรับขนาดได้, shortcut |
| 311 | แผงพารามิเตอร์ที่สร้างจาก schema (หน่วย, ขอบเขต, error ในบรรทัด, OK/Cancel), การเลือก study, รัน/หยุด, ประวัติผลรัน |

### Phase 3: การแสดงผลทางวิทยาศาสตร์

| Work | งาน |
|---|---|
| 312 | กราฟ telemetry ที่ใช้ cursor ร่วมกัน, เครื่องหมาย event, แท็บ Residuals (เน้นค่าที่เกิน tolerance), แท็บ Console, แท็บ Replay พร้อม metadata และ hash |
| 313 | Workspace สนาม: การ์ดข้อมูล catalogue และแผนที่สนาม 2D จาก polyline ของ corridor พร้อมเส้นทางรถระบายสีตามความเร็ว |
| 314 | Viewport 3D (three.js) พร้อม view cube และแถบนำทาง; timeline replay ทำให้รถเคลื่อนที่ |

### Phase 4: การปรับจูน

| Work | งาน |
|---|---|
| 315 | บันทึก/โหลด setup และดูความต่าง, ซ้อนผลรันเพื่อเทียบพร้อมค่า delta |
| 316 | แผง sweep และ heatmap ของ metric หลัก |

### Phase 5: AI

| Work | งาน |
|---|---|
| 317 | Workspace AI Tune: แผง optimizer ที่แสดงความคืบหน้าสดและ setup ที่ดีที่สุด, แผง assistant ที่อธิบายผลรันและแปลงคำแนะนำเป็นรันใหม่ |

### Phase 6: acceptance แบบ end-to-end

| Work | งาน |
|---|---|
| 318 | ติดตั้ง Playwright (ระบุเวอร์ชันแน่นอน), ทำให้สเปก e2e ที่มนุษย์เป็นเจ้าของผ่านบน Edge, แก้สิ่งที่มันเจอ |

### Phase 7: เตรียมส่งงาน

| Work | งาน |
|---|---|
| 319 | `scripts/run_workbench.ps1` (build และเปิดด้วยคำสั่งเดียว), setup ตัวอย่างสำหรับเดโม, คู่มือผู้ใช้ workbench (อังกฤษและไทย), ภาพหน้าจอใน `artifacts/` |

ลูปแบ่ง item หนึ่งเป็นหลาย item ที่มีเลขได้ แต่ห้ามสลับลำดับ phase เว้นแต่ item ที่อยู่ทีหลังขวาง item ก่อนหน้า
และต้องบันทึกเหตุผล

## 6. กฎคุณภาพ

- Gate 1 (ขอบเขตข้อมูลวัสดุ) และ Gate 2 (เทสต์ทั้ง repository) ต้องผ่านก่อน commit ทุกครั้ง Gate 3 (API
  acceptance), Gate 4 (build และ unit test ของ UI) และ Gate 5 (e2e) เป็นตัวกำหนดว่า "เสร็จ"
- error ทางฟิสิกส์แสดงให้ผู้ใช้เห็นเสมอ ห้ามซ่อนหรือ clamp
- พารามิเตอร์และ seed เดียวกันต้องให้ `result_sha256` เดียวกัน
- ข้อความ commit ต้องอธิบายการเปลี่ยนแปลงทั้งในบรรทัดหัวข้อเต็มและใน body ห้ามใช้ชื่ออย่าง "Auto 1" หรือ
  "iteration 3"
- บั๊กที่พบในงานที่ commit ไปแล้วต้องมี problem report สองภาษาใน `docs/problem_reports/` และมี work item
  สำหรับแก้แยกต่างหากพร้อม regression test

## 7. สิ่งที่ไม่ทำ

- ไม่แก้โมเดลฟิสิกส์หรือ goal v2 ของงานวิจัย
- ไม่อ้างว่าผ่านการ validate ทางฟิสิกส์ UI เขียน "Level-0" ไว้บนผลทุกชิ้น
- ไม่มี cloud hosting, บัญชีผู้ใช้ หรือฟีเจอร์หลายผู้ใช้
- ไม่จำลอง lap บนสนามจริงจนกว่าจะมีข้อมูลเส้นกลางสนามที่มี license และบันทึกแหล่งที่มา

## 8. ความเสี่ยง

| ความเสี่ยง | วิธีรับมือ |
|---|---|
| รันด้วยค่าเริ่มต้นนานเกินไปจน UI ช้า | เลือกค่าเริ่มต้นให้รันหนึ่งครั้งเสร็จในไม่กี่วินาที; sweep และ optimizer รันเบื้องหลัง |
| ผู้ใช้เข้าใจว่าตัวเลข Level-0 คือเวลาต่อรอบจริง | ป้ายระดับความน่าเชื่อถือบนผลทุกชิ้น และคำอธิบายในคู่มือผู้ใช้ |
| Codex ไม่มีเครือข่าย | Claude ในลูปเป็นผู้ติดตั้ง package โดยระบุเวอร์ชันแน่นอน |
| สัญญาเขียนก่อนมีโค้ด | สัญญาทดสอบเฉพาะพฤติกรรมภายนอก |
| งบประมาณ | `-MaxIterations` และ `-MaxHours` จำกัดทุกครั้งที่รัน |
