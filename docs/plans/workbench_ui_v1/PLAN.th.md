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

### Phase 5b: ใช้ AI ได้ทุกเจ้า และเข้าถึง tool ภายในได้ทั้งหมด (แผนเพิ่มของเจ้าของ, Work 322, 2026-11-29)

คำขอของเจ้าของ: assistant ต้องใช้ API ของทุกเจ้าได้ และ AI ต้องใช้ tool ภายในได้ทั้งหมด ทำแถวเหล่านี้หลังแถว 317
และก่อนแถว 318 เลขแถวเป็นแค่ป้าย ให้ใช้เลข work ว่างถัดไปสำหรับแต่ละแถว

| Work | Item | เสร็จเมื่อ |
|---|---|---|
| 317a | **ชั้น provider** interface `AssistantProvider` เดียว มี provider: `fake` (offline, deterministic, ใช้ในทุกเทสต์), `anthropic` (SDK ทางการ), `openai` (SDK ทางการ ติดตั้งแล้ว: openai 2.32.0), `gemini` (REST ของ Google Generative Language ผ่าน `httpx` ไม่ต้องเพิ่ม package) และ `openai_compatible` (endpoint แบบ OpenAI ใดก็ได้ผ่าน `FU_ASSISTANT_BASE_URL`: OpenRouter, Groq, Mistral, DeepSeek, xAI, Together, Ollama, LM Studio, vLLM) ตั้งค่าจาก environment เท่านั้น: `FU_ASSISTANT_PROVIDER`, `FU_ASSISTANT_MODEL`, `FU_ASSISTANT_BASE_URL` และตัวแปร key ปกติของแต่ละเจ้า (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` หรือ `GOOGLE_API_KEY`, `FU_ASSISTANT_API_KEY` สำหรับ endpoint แบบ compatible; endpoint ในเครื่องอาจไม่ต้องใช้ key) ถ้าไม่ได้ตั้ง provider ให้เลือกตัวแรกที่มี key `GET /api/assistant/providers` แสดงทุก provider ว่าตั้งค่าแล้วหรือยัง และ model ค่าเริ่มต้น และไม่คืนค่า key เด็ดขาด คงสัญญาเดิม: `fake` ทำงานเหมือนเดิม และข้อความ 503 เมื่อไม่มี provider ยังระบุ `ANTHROPIC_API_KEY` (และชื่อ key อื่น) เพิ่ม `openai` ใน extra `workbench` ของ `pyproject.toml` โดยใช้เวอร์ชันที่ติดตั้งเป็นขั้นต่ำ | เทสต์ provider ผ่านด้วย HTTP reply ที่บันทึกไว้หรือจำลอง (ไม่ใช้เครือข่าย ไม่ใช้ key จริง); ชุด acceptance ของ API ยังผ่าน |
| 317b | **ทะเบียน tool และ agent loop** ความสามารถภายในทุกอย่างเป็น tool ที่มี JSON schema สร้างจากฟังก์ชันเดียวกับที่ HTTP API ใช้: แสดงรายการ study, ดู schema ของ study, แสดงรายการสนามและ corridor, เริ่มรัน, ดูรัน, รอรัน, แสดงรายการรัน, ดู telemetry (ลดจุด), เทียบรัน, บันทึก แสดงรายการ และดู setup, เริ่มและอ่าน sweep, เริ่มและอ่าน optimization, อธิบายรัน มีเทสต์ที่ fail ถ้ามี route `/api/` (ยกเว้น health, ไฟล์ static และ assistant เอง) ที่ไม่มี tool `POST /api/assistant/chat` รับข้อความและรัน tool-use loop ที่มีขอบเขต (ไม่เกิน 12 tool call และเริ่มรันไม่เกิน 50 รันต่อคำขอ ตั้งให้ต่ำกว่านี้ได้) ด้วย tool calling แบบ native ของแต่ละเจ้า (Anthropic tool use, OpenAI function calling, Gemini function declarations; endpoint แบบ compatible ใช้รูปแบบ OpenAI) คืนคำตอบพร้อม tool call ทุกตัว อาร์กิวเมนต์ ผล และ error error ของ tool และรันที่ invalid ส่งกลับให้โมเดลเป็นผล ไม่กลายเป็น HTTP 500 ผลทุกชิ้นที่โมเดลเห็นมีป้าย Level-0 | บทสนทนา tool-use ของ `fake` ที่เขียนสคริปต์ไว้ และ reply tool-call จำลองของทุก provider ผ่าน; เทสต์ครอบคลุม route ผ่าน |
| 317c | **แชท AI ใน UI** แผงแชทใน workspace AI Tune: ตัวเลือก provider และ model (เลือกได้เฉพาะ provider ที่ตั้งค่าแล้ว ตัวที่ยังไม่ตั้งค่าแสดงว่าต้องตั้งตัวแปร environment ใด), ข้อความ, tool call ทุกตัวแสดงเป็นการ์ดพับได้พร้อมอาร์กิวเมนต์และผล, รันที่ AI เริ่มลิงก์เข้า run history และปุ่ม Stop คำขอที่จะเริ่มรันเกิน 20 รันต้องถามผู้ใช้ก่อน | เทสต์ Vitest ของแผงผ่าน; สัญญา e2e เดิมยังผ่าน |

Acceptance (Work 327): แถว 317a และ 317b ตรวจโดย `auto-loop-workbench/acceptance/test_workbench_ai_tools.py`
แถว 317c ตรวจโดย `acceptance/e2e/ai-chat.spec.ts` และแถว 319 ตรวจโดย `acceptance/test_workbench_handin.py`
(`scripts/run_workbench.ps1`, `docs/workbench/USER_GUIDE.md` และ `USER_GUIDE.th.md`) สัญญาอยู่ใน
`auto-loop-workbench/GOAL.md`

กฎของ Phase 5b: API key อ่านจาก environment เท่านั้น ห้ามเขียนลงไฟล์ที่ track, log, บันทึกรัน หรือ HTTP response
เทสต์ห้ามเรียก API จริงของผู้ให้บริการ AI เริ่มรัน Level-0 จริงผ่าน run manager เดียวกับผู้ใช้ ผลของมันจึงมีป้าย claim เดียวกัน

### Phase 6: acceptance แบบ end-to-end

| Work | งาน |
|---|---|
| 318 | ติดตั้ง Playwright (ระบุเวอร์ชันแน่นอน), ทำให้สเปก e2e ที่มนุษย์เป็นเจ้าของผ่านบน Edge, แก้สิ่งที่มันเจอ |

### Phase 7: เตรียมส่งงาน

| Work | งาน |
|---|---|
| 319 | `scripts/run_workbench.ps1` (build และเปิดด้วยคำสั่งเดียว), setup ตัวอย่างสำหรับเดโม, คู่มือผู้ใช้ workbench (อังกฤษและไทย), ภาพหน้าจอใน `artifacts/` |

### Phase 8: โมเดลรถที่โหลดได้ พร้อมแรงกดและน้ำมัน (แผนเพิ่มของเจ้าของ, Work 337, 2026-11-29)

Workbench เป็นแพลตฟอร์ม ผู้ใช้โหลดรถสำเร็จรูปแล้วทดลองกับมัน (ลดแรงกด เพิ่มน้ำมัน
ฯลฯ) และมีรถเดโมแถมมากับแอป ไม่ใช่ช่องทางนำเสนอหรือต่อยอดงานวิจัยของโครงการ สัญญา
อยู่ใน `auto-loop-workbench/GOAL.md` หัวข้อ "Vehicle models" acceptance คือ
`acceptance/test_workbench_vehicles.py` (Gate 3) และ
`acceptance/e2e/vehicle.spec.ts` (Gate 5)

| แถว | Item | เสร็จเมื่อ |
|---|---|---|
| 8a | **แบบจำลอง Level-0 ใหม่** `src/formula_ultimate/physics/aero_lap.py`: สนามปิดสังเคราะห์ที่ประกอบด้วยทางตรงและโค้งรัศมีคงที่ (เส้นทาง x/y ปิดภายใน 1 m), `corner_speed_limit_mps`, `power_limited_top_speed_mps`, การคำนวณความเร็วไปข้างหน้าและย้อนกลับที่มีแรงกด แรงต้านอากาศ แรงต้านการหมุน และสัมประสิทธิ์แรงเสียดทานเดียว, น้ำมันเป็นลิตรโดยมวลลดลงเมื่อน้ำมันถูกเผา, outcome `fuel_exhausted`, energy residual ต่อรอบ ใช้ numpy หรือ standard library เท่านั้น แบบจำลองเดิมไม่เปลี่ยน | unit test ใน `tests/` สำหรับทุกกฎ (สูตรปิด, residual, น้ำมันหมด, determinism, การปิดของสนาม) และส่วนฟิสิกส์ของชุด acceptance รถผ่าน |
| 8b | **Study `aero_lap_race`**: รายการใน registry ที่มีพารามิเตอร์ หน่วย และ metric ตาม goal, การเชื่อม executor, ช่อง telemetry รวม `x_m`/`y_m` | ส่วน study และการรันของชุด acceptance รถผ่าน ชุดเดิมยังผ่าน |
| 8c | **Vehicles API และรถเดโม**: ที่เก็บรถใต้ `<data_dir>/vehicles/`, endpoint ตาม goal, `vehicle_id` ในการรัน, `demo_vehicle` ในตัวที่มีค่าสังเคราะห์ทั่วไป และ `.glb` ของมันที่สร้างด้วยสคริปต์ของโครงการจากรูปทรงต้นฉบับ (ตัวรถ low-poly ง่ายๆ กับล้อสี่ล้อ ไม่ใช้โมเดลที่ดาวน์โหลดมา) route ใหม่มี tool ของ assistant เพื่อให้การทดสอบ route coverage ผ่าน | ชุด acceptance รถทั้งหมดและชุด AI tools ผ่าน |
| 8d | **UI ของรถ** ใน workspace Setup: ตัวเลือกรถ ชื่อ มุมมอง 3D ของ `.glb` ด้วย `GLTFLoader` ของ three.js จากแพ็กเกจ `three` ที่ติดตั้งอยู่แล้ว (ไม่เพิ่มแพ็กเกจ) การนำเข้า `.json` การอัปโหลด `.glb` การส่งออก และเมื่อเลือกรถจะโหลดค่าเข้าฟอร์มพารามิเตอร์ของ `aero_lap_race` แผนที่สนามแสดงรันของ `aero_lap_race` ด้วย | Vitest ผ่าน; `vehicle.spec.ts` และ e2e spec เดิมทั้งหมดผ่าน |
| 8e | **คู่มือ**: หัวข้อ "นำรถของคุณมาเอง" ใน `docs/workbench/USER_GUIDE.md` และ `.th.md`: รูปแบบไฟล์รถ กฎของโมเดล 3D (ใช้แสดงผลเท่านั้น) ตัวอย่างการใช้กับรถเดโม (ลดแรงกด เพิ่มน้ำมัน เปรียบเทียบสองรัน) และความหมายของ Level-0 กับ synthetic ในที่นี้ | ชุด hand-in ยังผ่าน; คู่มือทั้งสองภาษาอัปเดต |

กฎของ Phase 8: โมเดล 3D ไม่เปลี่ยนผลลัพธ์ใดเลย ค่าของรถเป็นค่าสังเคราะห์ทั่วไป ไม่มี
ชื่อรถ ทีม หรือแบรนด์จริง และไม่มีข้อมูลที่วัดจริง ลิตรเป็นอินพุตเดียวที่ไม่ใช่ SI และ
แปลงด้วยค่าคงที่ที่ระบุ ผลของรถทุกชิ้นมีป้าย claim Level-0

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

- ไม่แก้โมเดลฟิสิกส์หรือ goal v2 ของงานวิจัย สิ่งเดียวที่เพิ่มคือแบบจำลอง `aero_lap`
  ใหม่ของ Phase 8 (แผนเพิ่มของเจ้าของ, Work 337) แบบจำลองเดิมไม่เปลี่ยน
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
