# Formula Ultimate Workbench: คู่มือผู้ใช้

ต้นฉบับภาษาอังกฤษ: `USER_GUIDE.md`

Workbench คือแอปบนเบราว์เซอร์สำหรับทดลองยานยนต์ด้วยแบบจำลอง Python ที่มีอยู่
แล้วของโครงการ อ่าน telemetry ปรับ setup และถามผู้ช่วย AI ทุกอย่างทำได้ด้วยการ
คลิก ไม่ต้องใช้ command line หลังคำสั่งเริ่มระบบ

**ผลลัพธ์ทุกชิ้นเป็น Level-0** Level-0 หมายถึงผลจากแบบจำลองลดรูป (reduced-order)
หรือแบบสังเคราะห์ (synthetic) ใช้เปรียบเทียบ setup กันเองภายใต้แบบจำลอง seed และ
สมมติฐานเดียวกันได้ แต่ **ไม่ใช่** การทำนายเวลาต่อรอบ ไม่ใช่ผลของสนามจริง และไม่ใช่
การยืนยันทางกายภาพ (physical validation) ป้าย `Level-0` บนทุกผลลัพธ์บอกเรื่องนี้ และ
ข้อความ claim ของแต่ละ study บอกว่าแบบจำลองคืออะไร

## 1. เริ่ม workbench

สิ่งที่ต้องมี: Python 3.11 ขึ้นไป, Node.js พร้อม `npm` และ Python extra ของ
workbench (`python -m pip install -e ".[workbench]"`)

ที่ root ของ repository ใน PowerShell 7:

```
pwsh -NoProfile -File scripts/run_workbench.ps1
```

`scripts/run_workbench.ps1` ติดตั้งแพ็กเกจของ UI เมื่อไม่มี `ui/node_modules`
(`npm --prefix ui ci`), build UI (`npm --prefix ui run build`) แล้วเริ่ม
`python -m formula_ultimate.workbench` บน `127.0.0.1` เปิด
`http://127.0.0.1:8765/` ใน Edge หรือเบราว์เซอร์รุ่นใหม่อื่น หยุดด้วย Ctrl+C

| ตัวเลือก | ค่าเริ่มต้น | ความหมาย |
|---|---|---|
| `-Port` | `8765` | พอร์ต TCP ของเซิร์ฟเวอร์ |
| `-DataDir` | `artifacts/workbench` | ที่เก็บ runs, setups, sweeps และ optimizations |
| `-SkipInstall` | ปิด | ไม่รัน `npm ci` |
| `-SkipBuild` | ปิด | ใช้ `ui/dist/` ที่ build ไว้แล้ว |

เซิร์ฟเวอร์ bind กับ `127.0.0.1` เท่านั้น คอมพิวเตอร์เครื่องอื่นจึงเข้าไม่ได้ runs และ
setups ถูกเก็บถาวรใน data directory เมื่อเริ่มใหม่จะเห็นงานเดิม

รหัสออก (exit code) ของสคริปต์: 2 พอร์ตไม่ถูกต้อง, 3 ไม่พบ `npm` หรือ `python`,
4 ใช้ `-SkipBuild` แต่ยังไม่มี UI ที่ build แล้ว, 5 ไม่มี FastAPI หรือ uvicorn;
นอกจากนั้นคือ exit code ของคำสั่ง npm หรือเซิร์ฟเวอร์ที่ล้มเหลว

### เปิดเป็นโปรแกรมบนเดสก์ท็อป (ไม่มีแท็บเบราว์เซอร์)

สร้างไอคอนบน Desktop ครั้งเดียว:

```
pwsh -NoProfile -File scripts/install_workbench_shortcut.ps1
```

ดับเบิลคลิก **Formula Ultimate Workbench** บน Desktop แล้ว workbench จะเปิดใน
หน้าต่างของตัวเอง ไม่มีแถบที่อยู่หรือแท็บ ปิดหน้าต่างแล้วเซิร์ฟเวอร์หยุดเอง สั่งจาก
terminal ก็ได้ด้วย `pwsh -NoProfile -File scripts/run_workbench.ps1 -App`

`-App` ทำงานดังนี้:

- build UI ใหม่เฉพาะเมื่อไม่มี `ui/dist/index.html` หรือไฟล์นั้นเก่ากว่าซอร์สของ
  UI การเปิดครั้งต่อไปจึงเร็ว
- เซิร์ฟเวอร์รันเบื้องหลังบน `127.0.0.1` output อยู่ใน
  `<DataDir>/logs/server.out.log` และ `server.err.log`
- หน้าต่างคือหน้าต่างแอปของ Microsoft Edge ที่มี profile ของตัวเองใน
  `<DataDir>/edge-app-profile` แยกจาก Edge ปกติของคุณ
- ถ้ามีเซิร์ฟเวอร์ workbench ตอบอยู่แล้วบนพอร์ตนั้น หน้าต่างจะใช้ตัวนั้นและไม่ปิดมัน
- error แสดงเป็น popup เพราะ shortcut ซ่อน console

exit code เพิ่มเติมในโหมด `-App`: 6 ไม่พบ Edge, 7 เซิร์ฟเวอร์หยุดระหว่างเริ่ม
หรือไม่ตอบภายใน 60 s (ดู `server.err.log`)

shortcut เริ่มนอก terminal จึงไม่เห็น key ที่ตั้งด้วย `$env:...` ใน terminal
วิธีที่ง่ายที่สุดในการใช้ผู้ช่วยของ vendor จาก shortcut คือพิมพ์ key ในโปรแกรมที่
**AI Tune → AI chat → Providers & API keys** (หัวข้อ 6) ซึ่งจะถูกบันทึกไว้สำหรับการ
เปิดครั้งถัดไป อีกทางหนึ่งคือเก็บ key เป็นตัวแปรสภาพแวดล้อมของผู้ใช้ (เก็บใน
profile ผู้ใช้ Windows ไม่ใช่ใน repository) แล้ว sign out แล้ว sign in ใหม่ หรือ
เริ่ม Explorer ใหม่:

```
[Environment]::SetEnvironmentVariable('ANTHROPIC_API_KEY', '<your key>', 'User')
```

ลบออกด้วยคำสั่งเดียวกันโดยใช้ `$null` เป็นค่า

## 2. หน้าจอ

ผังหน้าจอตามรูปแบบโปรแกรม CAD แบบ parametric ที่คุ้นเคย:

- **ด้านบน:** เมนูแอป แถบ quick-access และตัวสลับ workspace (Setup, Circuit,
  Simulate, Results, AI Tune) ribbon ด้านล่างแสดงกลุ่มคำสั่งของ workspace ที่
  เลือกอยู่
- **ซ้าย:** browser tree แสดงกลุ่มพารามิเตอร์ยานยนต์ สนาม studies และ runs
- **กลาง:** viewport พร้อม view cube และแถบนำทาง
- **ขวา:** property panel มีตัวเลือก study และฟอร์มพารามิเตอร์
- **ล่าง:** แท็บ Telemetry, Residuals, Console และ Replay ตามด้วย timeline และ
  status bar (สถานะ run, seed, รุ่นแบบจำลอง, hash ของผลลัพธ์)

ลากตัวแบ่ง (splitter) เพื่อปรับขนาด browser tree, property panel และ bottom
panel

| ปุ่ม | การทำงาน (เฉพาะเมื่อ focus ไม่อยู่ในช่องกรอกข้อความ) |
|---|---|
| `R` | เริ่ม run ด้วยพารามิเตอร์ปัจจุบัน |
| `Esc` | หยุด run ปัจจุบัน |
| `F` | ปรับมุมมองให้พอดี |

## 3. Studies

เลือก study ในตัวเลือก **Study** ของ property panel

| Study | แบบจำลอง | ตัวชี้วัดหลัก |
|---|---|---|
| `full_race` | การจบการแข่งทั้งรายการแบบลดรูปบนระยะทางแข่งที่เผยแพร่ | `race_time_s` (s) |
| `digital_race` | การแข่งหลายรอบเชิงกลยุทธ์แบบสังเคราะห์ พร้อมการสุ่มความน่าเชื่อถือแบบมี seed | `race_time_s` (s) |
| `corridor_lap` | รอบแบบ closed-loop บน corridor สังเคราะห์ | `lap_time_s` (s) |
| `aero_lap_race` | การแข่งหลายรอบ Level-0 ที่มีแรงกดและน้ำมัน บนสนามสังเคราะห์ (หัวข้อ 8) | `race_time_s` (s) |

พารามิเตอร์ทุกตัวแสดงหน่วย SI ข้างช่องกรอก ค่าที่อยู่นอกช่วงที่อนุญาตจะแสดงข้อความ
สีแดงใต้ช่องและปิดปุ่ม Run จนกว่าจะแก้ OK ใช้ค่าที่แก้ไข Cancel กลับไปใช้ค่าที่ใช้
ล่าสุด

## 4. Workspaces

### Setup

บันทึกค่าพารามิเตอร์ปัจจุบันเป็น setup ที่มีชื่อ และโหลด setup ที่บันทึกไว้กลับเข้า
ฟอร์ม setup ที่บันทึกถูกเก็บบนเซิร์ฟเวอร์และแสดงพร้อม diff เทียบกับค่าปัจจุบัน
กลุ่มใน ribbon คือ Study, Vehicle และ Setups

ปุ่มควบคุมรถ (ตัวเลือกรถ มุมมอง 3D, Import vehicle, Upload 3D model, Export)
อยู่ที่นี่ด้วย ดูหัวข้อ 8

### Circuit

แสดงแคตตาล็อกสนาม (10 สนาม พร้อมความยาวรอบและจำนวนรอบแข่ง) และ corridor
สังเคราะห์ สำหรับ run ของ `corridor_lap` แผนที่สนามจะวาด corridor และเส้นทางของ
รถที่ระบายสีตามความเร็ว สลับระหว่างแผนที่ 2D กับมุมมอง 3D ได้ และ timeline จะเลื่อน
รถไปตามเส้นทาง

แคตตาล็อกสนามจริงไม่มีข้อมูลเส้นกึ่งกลาง (centreline) รอบแบบ closed-loop จึงรันได้
เฉพาะบน corridor สังเคราะห์

### Simulate

Run (`Run ▶` หรือ `R`) และ Stop (`Stop ■` หรือ `Esc`) study ที่เลือก status bar
แสดง `queued`, `running` แล้วเป็น `completed`, `failed` หรือ `invalid` ความล้มเหลว
ทางฟิสิกส์หรือเชิงตัวเลขจะแสดงพร้อมข้อความ error ไม่ถูกซ่อน ทุก run ปรากฏใน
ประวัติ run

แผง sweep (1D หรือ 2D sweep) ปรับพารามิเตอร์หนึ่งหรือสองตัวบน grid (ไม่เกิน 400
จุด) และแสดงตัวชี้วัดหลักของแต่ละจุดเป็น heatmap

### Results

เลือก run ตั้งแต่สอง run ขึ้นไปเพื่อเปรียบเทียบ แผงจะแสดงตัวชี้วัดทุกตัวพร้อมหน่วย
และการเปลี่ยนแปลงเทียบกับ run แรก และซ้อนช่อง telemetry

### AI Tune

- **Optimizer:** เลือกตัวแปรและขอบเขตภายในขอบเขตของ study ตั้ง budget และ seed
  แล้วเริ่ม แสดงความคืบหน้าแบบสด baseline และ setup ที่ดีที่สุด คำขอเดิมให้ setup
  ที่ดีที่สุดเดิม กดใช้ setup ที่ดีที่สุดกับฟอร์มเพื่อรันเอง
- **Explain run:** ผู้ช่วยอธิบาย run ที่เลือกและเสนอการเปลี่ยนพารามิเตอร์
  ข้อเสนอยังไม่ได้ทดสอบจนกว่าคุณจะรัน การใช้ข้อเสนอแค่กรอกค่าลงฟอร์ม
- **AI chat:** เลือก provider และ model (ไม่บังคับ) แล้วถามด้วยภาษาธรรมดา ผู้ช่วย
  เรียกเครื่องมือทุกตัวของ workbench ได้ (แสดงรายการ studies, เริ่ม run, อ่าน
  telemetry, เปรียบเทียบ, บันทึก setup, sweep, optimize) การเรียกเครื่องมือแต่ละครั้ง
  แสดงเป็นการ์ดพร้อม arguments และผลลัพธ์ และทุก run ที่ AI เริ่มจะปรากฏในประวัติ
  run พร้อมป้าย Level-0 เดียวกัน Stop ยกเลิกคำขอ คำขอที่อาจเริ่มมากกว่า 20 run
  จะถามก่อน ป้ายบนทุกคำตอบบอกว่า provider ใดเป็นผู้ตอบ ส่วน **Providers & API
  keys** ใต้ตัวเลือก provider ใช้วาง key และเพิ่ม provider อื่น (หัวข้อ 6)

## 5. Bottom panel

- **Telemetry:** กราฟช่องข้อมูลของ run (เช่น `speed_mps`, `remaining_energy_j`)
  พร้อม cursor ร่วมกันหนึ่งตัว
- **Residuals:** ค่าคงเหลือของการอนุรักษ์ (conservation residuals) ค่าที่เกิน
  tolerance จะถูกเน้น
- **Console:** ข้อความจากแอปและเซิร์ฟเวอร์
- **Replay:** metadata สำหรับ replay (seed, รุ่นแบบจำลอง) และ `result_sha256`
  พารามิเตอร์และ seed เดิมให้ hash เดิมเสมอ

## 6. การตั้งค่าผู้ช่วย

### ในโปรแกรม (แนะนำ)

เปิด **AI Tune → AI chat → Providers & API keys**:

- **Anthropic, OpenAI, Gemini:** วาง key แล้วกด **Save key**
- **provider อื่นที่ใช้ base URL** (DeepSeek, Groq, OpenRouter, Mistral, xAI,
  Together AI, Ollama หรือ LM Studio ในเครื่อง ฯลฯ): เลือกจาก **Start from** หรือ
  พิมพ์เอง กรอก **Base URL**, **API key** (เว้นว่างได้ถ้าเป็นเซิร์ฟเวอร์ในเครื่องที่
  ไม่ต้องใช้ key), **Model** และ **API format** (`OpenAI chat completions` หรือ
  `Anthropic Messages`) แล้วกด **Add provider** เพิ่มได้หลายตัว

โปรแกรมเขียนค่าเหล่านี้ลง `<DataDir>/.env` (ค่าเริ่มต้น `artifacts/workbench/.env`
ซึ่งถูก gitignore) และโหลดกลับเมื่อเปิดครั้งถัดไป ไฟล์เก็บ key เป็น **ข้อความ
ธรรมดา** ห้ามคัดลอกหรือแชร์ ค่าที่บันทึกในโปรแกรมมีลำดับเหนือกว่าตัวแปร
environment ชื่อเดียวกัน key จะไม่แสดงในโปรแกรมอีก และไม่ถูกเขียนลง log บันทึก
run หรือ HTTP response base URL ระยะไกลต้องใช้ `https://` ส่วน `http://` ใช้ได้
เฉพาะ `localhost` การเปลี่ยน base URL ของ provider จะล้าง key ที่บันทึกไว้ เว้นแต่
ใส่ key ใหม่ รายละเอียด: [ASSISTANT_PROVIDERS.th.md](ASSISTANT_PROVIDERS.th.md)

### ตัวแปร environment

ตั้งค่าเดียวกันเป็นตัวแปร environment ได้ โดยตั้งก่อนรันสคริปต์เริ่มระบบ:

| ตัวแปร | ความหมาย |
|---|---|
| `FU_ASSISTANT_PROVIDER` | `fake`, `anthropic`, `openai`, `gemini` หรือ `openai_compatible` |
| `ANTHROPIC_API_KEY` | key สำหรับ `anthropic` (model เริ่มต้น `claude-sonnet-5-5`) |
| `OPENAI_API_KEY` | key สำหรับ `openai` |
| `GEMINI_API_KEY` หรือ `GOOGLE_API_KEY` | key สำหรับ `gemini` |
| `FU_ASSISTANT_BASE_URL` | base URL ของ endpoint รูปแบบ OpenAI สำหรับ `openai_compatible` |
| `FU_ASSISTANT_API_KEY` | key (ไม่บังคับ) สำหรับ `openai_compatible` |
| `FU_ASSISTANT_MODEL` | ชื่อ model ที่ใช้แทนค่าเริ่มต้นของ provider |

`openai_compatible` ใช้ได้กับ endpoint รูปแบบ OpenAI ใดก็ได้ เช่น OpenRouter,
Groq, Mistral, DeepSeek, xAI, Together หรือเซิร์ฟเวอร์ในเครื่องอย่าง Ollama,
LM Studio หรือ vLLM (เซิร์ฟเวอร์ในเครื่องอาจไม่ต้องใช้ key) ถ้าต้องการหลาย
provider แบบนี้พร้อมกัน ใช้ฟอร์มในโปรแกรม หรือ `FU_CUSTOM_PROVIDERS=id1,id2`
กับ `FU_CUSTOM_<ID>_BASE_URL`, `_MODEL`, `_API_KEY`, `_FORMAT` และ `_LABEL` (ดู
[ASSISTANT_PROVIDERS.th.md](ASSISTANT_PROVIDERS.th.md))

เมื่อไม่ได้ตั้ง `FU_ASSISTANT_PROVIDER` workbench จะใช้ vendor แรกที่มี key ตาม
ลำดับ `anthropic`, `openai`, `gemini`, `openai_compatible` แล้วตามด้วย provider
ที่ตั้งเองตามลำดับในรายการ provider `fake` ทำงาน
ออฟไลน์และใช้กฎตายตัว มีไว้สำหรับการทดสอบและการสาธิตแบบออฟไลน์ และใช้ได้เสมอ
ตัวอย่าง:

```
$env:FU_ASSISTANT_PROVIDER = 'fake'
pwsh -NoProfile -File scripts/run_workbench.ps1
```

เมื่อไม่มี provider ใดตั้งค่าไว้ ผู้ช่วยตอบ HTTP 503 และบอกชื่อตัวแปร key ที่ต้อง
ตั้ง provider ที่ยังไม่ได้ตั้งค่าจะถูกปิดในตัวเลือก และป้ายของมันบอกตัวแปรที่ต้องตั้ง

## 7. การแก้ปัญหา

| อาการ | วิธีแก้ |
|---|---|
| สคริปต์ออกด้วยรหัส 5 | `python -m pip install -e ".[workbench]"` |
| สคริปต์ออกด้วยรหัส 3 | ติดตั้ง Node.js หรือ Python และเพิ่มใน PATH |
| พอร์ตถูกใช้อยู่ | `-Port 8800` |
| ผู้ช่วยตอบ 503 | เพิ่ม key ที่ Providers & API keys ตั้งตัวแปร key จากหัวข้อ 6 หรือ `FU_ASSISTANT_PROVIDER=fake` |
| run เป็น `invalid` หรือ `failed` | อ่าน error ใน status bar และ Console แบบจำลองปฏิเสธ input หรือชนขีดจำกัดเชิงตัวเลข |

## 8. Bring your own car (ใช้รถของคุณเอง)

workbench เป็นแพลตฟอร์ม: โหลดรถ เปลี่ยนค่าหนึ่งอย่าง แล้วดูว่าเกิดอะไรขึ้น
แอปมีรถในตัวชื่อ **Demo Level-0 car** มาให้

### ไฟล์รถ

รถคือไฟล์ JSON และโมเดล 3D ที่ไม่บังคับ:

```json
{
  "format": "formula-ultimate-vehicle",
  "format_version": 1,
  "name": "My car",
  "description": "optional, at most 2000 characters",
  "study_id": "aero_lap_race",
  "parameters": { "dry_mass_kg": 750, "downforce_area_m2": 3.0, "fuel_load_l": 50 }
}
```

- `study_id` ต้องเป็น `aero_lap_race`
- `parameters` ใช้ชื่อพารามิเตอร์ของ study และหน่วย SI (น้ำมันเป็นลิตร `L`)
  พารามิเตอร์ที่ไม่ใส่จะใช้ค่าเริ่มต้นของ study ชื่อที่ไม่รู้จักหรือค่านอกช่วงที่
  อนุญาตจะถูกปฏิเสธพร้อมข้อความ
- field ระดับบนสุดอื่นจะถูกปฏิเสธ

พารามิเตอร์คือ `dry_mass_kg` (kg), `drag_area_m2` (m^2),
`downforce_area_m2` (m^2), `tyre_friction_coefficient` (1),
`maximum_power_w` (W), `rolling_resistance_coefficient` (1),
`engine_efficiency` (1), `fuel_load_l` (L), `fuel_energy_density_j_per_l`
(J/L), `fuel_density_kg_per_l` (kg/L), `race_laps` (1),
`air_density_kg_per_m3` (kg/m^3) และ `distance_step_m` (m)

### โมเดล 3D

อัปโหลดไฟล์ binary glTF (`.glb`, glTF เวอร์ชัน 2, ไม่เกิน 25 MiB) ด้วยปุ่ม
**Upload 3D model** โมเดลใช้แสดงผลเท่านั้น ไม่เปลี่ยนผลลัพธ์ใด รถเดโมในตัว
แก้ไขหรือลบไม่ได้ ให้ export แล้ว import สำเนาเพื่อแก้ไข

### ลองใช้กับรถเดโม

1. เปิด workspace **Setup** แล้วเลือก **Demo Level-0 car** ในตัวเลือกรถ
   มุมมอง 3D แสดงรถ และ study เปลี่ยนเป็น `aero_lap_race` พร้อมค่าของรถ
2. รันหนึ่งครั้งใน **Simulate** นี่คือ baseline
3. ตั้ง `downforce_area_m2` เป็น `0` แล้วรัน โค้งช้าลง ทางตรงเร็วขึ้นเล็กน้อย
   race time บอกว่าผลไหนชนะ
4. คืนค่า `downforce_area_m2` ตั้ง `fuel_load_l` เป็น `180` แล้วรัน รถหนักขึ้น
   รอบแรกๆ จึงช้าลง
5. ตั้ง `fuel_load_l` เป็น `5` แล้วรัน น้ำมันหมด: ผลคือ `fuel_exhausted`
   `race_time_s` ว่าง และ `laps_completed` บอกว่าไปได้กี่รอบ
6. เปรียบเทียบรันใน **Results**

**Export** บันทึกไฟล์รถพร้อมค่าปัจจุบัน เพื่อแชร์หรือโหลดภายหลังด้วย
**Import vehicle**

### แบบจำลองนี้คืออะไร (และไม่ใช่อะไร)

`aero_lap_race` เป็นแบบจำลอง Level-0: ความเร็วในโค้งมาจากแรงเสียดทานยางคูณ
น้ำหนักบวกแรงกด ทางตรงมาจากกำลังเครื่องยนต์สู้กับแรงต้านอากาศและแรงต้านการ
หมุนของล้อ การคำนวณย้อนกลับจัดการการเบรก และน้ำมันแปลงเป็นพลังงานและมวล รถจึง
เบาลงทุกรอบ รายงาน energy residual ของทุกรอบ รถเดโมและสนามเป็นข้อมูลสังเคราะห์
ไม่ใช่รถ ทีม หรือสนามจริง ผลลัพธ์ใช้เปรียบเทียบแนวคิด ไม่ใช่อ้างสมรรถนะของรถจริง
