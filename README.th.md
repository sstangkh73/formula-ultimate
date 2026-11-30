# Formula Ultimate

[English version](README.md)

> ฉบับภาษาไทยของ `README.md`

Formula Ultimate คือแพลตฟอร์มวิจัยสำหรับการค้นพบทางวิศวกรรมแบบ open-ended
ด้วยระบบอัตโนมัติ ภารกิจระยะยาวคือให้เอเจนต์ออกแบบยานยนต์แข่งขัน 3D ได้ทั้งคัน
ตั้งแต่สถาปัตยกรรมระดับรถจนถึง geometry ภายในชิ้นส่วน โดยไม่กำหนดให้ใช้ layout,
dimension, powertrain, การจัดวางล้อ, รูปทรงตัวถัง หรือรูปทรงชิ้นส่วนที่กติกา
รถแข่งและแนวคิดของมนุษย์ในอดีตกำหนดไว้

> ไม่มีการกำหนดสถาปัตยกรรมรถแบบดั้งเดิมล่วงหน้า นอกเหนือจากข้อจำกัดด้านฟิสิกส์
> การแข่งขัน พลังงาน ทรัพยากร ความปลอดภัย และหลักฐานที่ประกาศไว้

เป้าหมายไม่ใช่เพียงสร้างรถหน้าตาแปลก งานวิจัยถามว่าเอเจนต์สามารถค้นพบ
สถาปัตยกรรมรถหรือเทคโนโลยีชิ้นส่วนที่แตกต่างด้านหน้าที่ ลดเวลาแข่งขันรวมใน
แต่ละ race environment ชนะ conventional baseline ที่ปรับแต่งอย่างยุติธรรม
และยังคงข้อได้เปรียบเมื่อประเมินด้วยฟิสิกส์ที่มี fidelity สูงขึ้นได้หรือไม่

## Formula Ultimate Workbench (STEM2Connect AI Hackathon)

Workbench คือโปรแกรมแบบ CAD ที่รันบนเครื่องของผู้ใช้ สำหรับเรียนรู้และทดลองฟิสิกส์
ของรถ โหลดรถ เปลี่ยนค่าหนึ่งอย่าง เช่น แรงกดหรือน้ำมัน รัน แล้วเปรียบเทียบผล มี
study ระดับ Level-0 สี่แบบ, setups, parameter sweep, optimizer, มุมมอง 3D และ
AI agent ที่เรียกเครื่องมือของ workbench ได้ Track: Education

### วิธีรัน

ต้องมี Python 3.11 ขึ้นไป, Node.js พร้อม `npm`, Git และ PowerShell 7 สร้างและทดสอบ
บน Windows 11

```powershell
git clone https://github.com/sstangkh73/formula-ultimate.git
cd formula-ultimate
python -m pip install -e ".[workbench]"
$env:FU_ASSISTANT_PROVIDER='fake'
pwsh -NoProfile -File scripts/run_workbench.ps1
```

เปิด `http://127.0.0.1:8765/` ใน **Setup** เลือก **Demo Level-0 car** แล้วใน
**Simulate** กด **Run** ตั้ง **Downforce area** เป็น `0` รันอีกครั้ง แล้วเปรียบเทียบ
สองรันใน **Results** provider `fake` ไม่ต้องใช้ API key เป็น test provider แบบใช้กฎ
ไม่ใช่โมเดลภาษาจริง ดู[คู่มือผู้ใช้](docs/workbench/USER_GUIDE.th.md)

### เครื่องมือ AI และการให้เครดิต

- **OpenAI Codex** เขียนโค้ดส่วนใหญ่ของ Workbench ใน loop อัตโนมัติ
- **Anthropic Claude (Claude Code)** เขียนข้อกำหนดและ acceptance test ตรวจและแก้โค้ด
  เขียนเอกสาร ทำ commit เขียนสคริปต์คลิปเดโม และช่วยร่างข้อความส่งงาน
- **ElevenLabs** สร้างเสียงพากย์อังกฤษของคลิปเดโม
- **agent ในโปรแกรม:** รองรับ Anthropic, OpenAI, Gemini และ provider ที่เข้ากันได้กับ
  OpenAI บัญชี OpenAI ของเจ้าของไม่มีเครดิต API เดโมจึงใช้ provider `fake` โดย tool
  call และรันเป็นของจริง API key เก็บบนเครื่องและถูกส่งให้ provider ที่เลือก
- เจ้าของโครงการกำหนดเป้าหมายและทิศทาง ตัดสินใจเรื่องสำคัญ ลองใช้โปรแกรมและแจ้งปัญหา

### Credits

Python, FastAPI, Uvicorn, NumPy, HTTPX, Anthropic และ OpenAI Python SDK, React,
three.js, lucide-react, TypeScript, Vite, Vitest, Testing Library, jsdom และ
Playwright ใช้ FFmpeg ทำคลิป รถเดโมและโมเดล 3D เป็นงานต้นฉบับแบบสังเคราะห์

### งานที่มีมาก่อน

repository เริ่มเมื่อ 23 สิงหาคม 2026 ก่อน hackathon เริ่มวันที่ 11 ตุลาคม 2026 และมี
โค้ดวิจัยอยู่แล้ว รวมถึงฟิสิกส์ race, digital race และ corridor ที่ Workbench ใช้
งานวิจัยการสร้างรถดำเนินต่อในเดือนตุลาคม Workbench สร้างระหว่าง 28 ถึง 30 พฤศจิกายน
2026 รวมถึง API, หน้าจอ, agent, ไฟล์รถ และแบบจำลองรอบสนามใหม่ที่มีแรงกดและน้ำมัน

### ข้อจำกัด

ผลทั้งหมดเป็น Level-0: แบบลดรูปหรือสังเคราะห์ ใช้เปรียบเทียบแนวคิด และยังไม่ผ่าน
การยืนยันกับรถจริง

## คำถามวิจัยหลัก

ภายใต้ race และ energy protocol ที่อ้างอิง Formula One และมี version ซึ่งกำหนด
ให้ primary propulsion energy ทั้งหมดต้องอยู่บนรถก่อนเริ่มแข่งและห้ามเติม
primary energy ระหว่างการแข่งขัน เอเจนต์อัตโนมัติสามารถค้นพบสถาปัตยกรรม
ยานยนต์แข่งขัน 3D และเทคโนโลยีชิ้นส่วนแบบครบถ้วน โดยไม่กำหนด conventional
vehicle layout ล่วงหน้า ซึ่งทำเวลาแข่งขันรวมดีกว่า conventional baseline
ที่ปรับแต่งแล้วและยังผ่าน multi-fidelity physics validation ได้หรือไม่

สำหรับ race environment `r` objective หลักคือ:

```text
d*_r = arg min_d T_race(d, r)
```

โดยมีเงื่อนไขอย่างน้อย:

```text
RaceCompleted(d, r) = true
initial primary energy <= declared race energy budget
external primary-energy addition during the race = 0
conservation residuals <= declared tolerances
complete 3D CAD is valid and physically accounted
structural, thermal, aerodynamic, tyre, material, and numerical gates pass
```

ดังนั้น “เร็วที่สุด” หมายถึงเวลาโดยรวมต่ำที่สุดในกลุ่ม candidate ที่แข่งจบตาม
race definition และผ่าน evidence gate ที่ต้องใช้ ไม่ใช่ความเร็วสูงสุดชั่วขณะ
การวิ่งก่อนพัง หรือ numerical exploit

## Race และ Energy Contract ที่อ้างอิง Formula One

Formula Ultimate นำข้อกำหนดสถาปัตยกรรมเก่าออก แต่ไม่ได้นำ race discipline
หรือ energy accounting ออก เอกสารอ้างอิงปัจจุบันคือกติกา FIA Formula One
ปี 2026 ที่เผยแพร่แล้ว:

- Sporting Regulation B5.1.4 ห้ามเพิ่มหรือนำเชื้อเพลิงออกหลังรถออกจาก Pit Lane
  เพื่อวิ่ง reconnaissance lap จนแสดง end-of-session signal
- Technical Regulation C6.4.4 ระบุว่าห้ามเพิ่มหรือนำเชื้อเพลิงออกจากรถระหว่าง
  Race

แหล่งข้อมูลทางการ: [2026 FIA Section B, Sporting Regulations, Issue
08](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_b_sporting_-_iss_08_-_2026-08-05_7.pdf)
และ [2026 FIA Section C, Technical Regulations, Issue
20](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_c_technical_-_iss_20_-_2026-08-05.pdf)
ซึ่งเผยแพร่วันที่ 5 สิงหาคม 2026 ทั้งคู่

ทุก experiment ต้อง pin regulatory profile กฎแกนกลางที่รับมาคือ:

```text
all declared primary propulsion energy is onboard before the race
no undeclared external primary-energy inflow is permitted during the race
```

เอเจนต์ออกแบบ internal energy recovery ได้อย่างอิสระเมื่อ experiment อนุญาต
แต่ทุก joule ที่ recover ต้องตรวจย้อนกลับไปยัง braking, exhaust, heat,
suspension หรือ physical flow อื่นที่ประกาศไว้ Conservation loss ต้องสังเกตได้
ห้ามนับพลังงานซ้ำหรือสร้างพลังงานด้วย control edge

โปรเจกต์ **ไม่** รับข้อจำกัด geometry หรือ architecture เฉพาะ ICE/ERS ของ FIA
ปัจจุบันทั้งหมดโดยอัตโนมัติ การเปรียบเทียบ battery, chemical fuel, flywheel,
compressed media, thermal store หรือระบบพลังงานที่เอเจนต์เสนอ ต้องมี profile
energy-equivalent ที่เป็น technology-neutral และมี version ทุก treatment
ต้องได้รับโอกาสด้าน initial primary energy ตามที่ประกาศเท่ากัน เว้นแต่ energy
budget เป็น independent variable ที่ประกาศล่วงหน้า

## ขอบเขตการออกแบบ 3D แบบเปิด

ในอนาคตเอเจนต์สามารถเปลี่ยนหรือสร้าง:

- topology และ packaging ทั้งคัน;
- dimension ตัวรถ external surface และ aerodynamic device;
- จำนวน ตำแหน่ง และการกำหนดหน้าที่ของ ground-contact endpoint ที่อนุญาต;
- energy store, converter, propulsion path, cooling path และ controller;
- structure, housing, duct, rotor, joint, coupling, fastener และ component
  อื่นที่ไม่มีใน conventional catalog;
- การกระจายวัสดุภายในและ component geometry ภายใต้ material และ manufacturing
  language ที่ประกาศ

น็อตหรือ fastener ที่ไม่เคยมีรูปแบบดังกล่าวมาก่อนสามารถเป็น candidate ได้
แต่มันไม่เป็น discovery เพียงเพราะรูปร่างใหม่ Interface, material, manufacturing
assumption, load, contact behavior, failure mode และผลต่อรถแข่งทั้งคันต้องผ่าน
evidence gate เช่นเดียวกับชิ้นส่วนที่รู้จักอยู่แล้ว

การออกแบบ 3D ทั้งคันเป็น causal input ของ simulation ไม่ใช่ render ตกแต่ง:

```text
functional requirements and typed interfaces
  -> agent-generated complete 3D CAD / B-rep / implicit geometry
  -> independent geometry validity and interface checks
  -> geometry-derived volume, mass, centre of mass, and inertia
  -> packaging, collision, clearance, and manufacturing gates
  -> structural, thermal, flow, electromagnetic, and aerodynamic evaluation
  -> uncertainty-aware component models
  -> vehicle and race simulation
  -> failures and evidence returned to the next design generation
```

Generated component ห้ามรายงานเองว่าเบา แข็งแรง เย็น มีประสิทธิภาพ ปลอดภัย
หรือผลิตได้ คุณสมบัติเหล่านี้ต้องมาจาก material, geometry, boundary condition
และ independent evaluator ที่ประกาศไว้

## สิ่งที่นับเป็น Discovery

ดีไซน์เป็นเพียง **technology-discovery candidate** เมื่อ:

1. functional architecture หรือ operating principle ต่างจาก baseline
   ที่ประกาศ ไม่ใช่เพียงหน้าตา;
2. ปรับปรุงเวลาแข่งขันรวมหรือ metric ที่ประกาศล่วงหน้า ภายใต้ constraint,
   evaluation budget, component opportunity และ random seed ที่เทียบเท่ากัน;
3. ข้อได้เปรียบไม่ได้เกิดจาก solver bug, hidden energy, invalid material,
   objective loophole หรือ compute ที่ไม่เท่ากัน;
4. candidate ยังคง valid เมื่อ promote ไป fidelity ถัดไป และผ่าน independent
   model เมื่อทำได้;
5. เก็บ source, geometry, configuration, regulatory profile, solver setting,
   artifact, hash และ replay metadata ไว้

“Generated,” “simulation-valid,” “promoted,” “physically validated” และ
“discovered” เป็นข้ออ้างคนละระดับและห้ามใช้แทนกัน

## สถานะ Implementation ปัจจุบัน

ภารกิจสูงสุดตั้งใจกว้างกว่า implementation ปัจจุบัน ณ Work 136 (20 กันยายน 2569)
repository มีสิ่งต่อไปนี้

- governance, validation และบันทึก work-log สองภาษาของทุกงาน
- deterministic Level-0 vehicle และ race kernel ที่บัญชีพลังงานชัดเจน
  ครอบคลุมโมเดล longitudinal, lateral, tyre, suspension, powertrain และ aerodynamics
- วงจรหลักฐาน `CadQuery -> STEP -> FreeCAD -> Level 0` และ bounded 3D grammar
- bounded whole-vehicle campaign v3 (`docs/research/BOUNDED_MAIN_CAMPAIGN_V3_RESULT.md`):
  ประเมิน 2,880 ครั้งภายใน geometry grammar ห้าตัวแปรที่ถูก freeze ไว้
  EVOLUTION นำ RANDOM ในเชิงพรรณนา แต่ exact test ที่ลงทะเบียนล่วงหน้าไม่มีนัยสำคัญ (`p = 0.5`)
- ชุดงาน part-to-vehicle Works 108–133 ซึ่งเพิ่ม reduced domain model และ evidence gate
  สำหรับชิ้นส่วนละเอียด, contact, thermal coupling, actuation, energy, flow และ controls
  comparison gate ของชุดนี้ (Works 125, 127–129) รันบนผลลัพธ์สังเคราะห์ที่ประกาศไว้ใน config
  และทุกงานให้ผลลบหรือถูกลดระดับข้ออ้าง ส่วนโปรแกรมทางกายภาพ (Works 131–133) หยุดที่ entry gate
- Work 135: native OCCT B-rep candidate แบบสามจุดสัมผัส มี 48 part definition และ 83 occurrence
  มวลที่ได้จาก geometry คือ `1023.65 kg` และตรวจมวลกับ inertia ซ้ำใน FreeCAD แล้ว
  งานนี้ผ่านเพียง geometry และ assembly gate และยังไม่ได้รันฟิสิกส์บน solid ชุดนี้ใหม่

ยังไม่มีแบบใดถูก promote, ผ่าน physical validation หรือแสดงว่าชนะ baseline ที่ optimize แล้ว
[`EVIDENCE.md`](EVIDENCE.md) ระบุว่าผลใดมาจากการจำลองจริงและผลใดเป็น synthetic fixture
Fidelity ladder เป็นเส้นทาง promotion ไม่ใช่สิทธิ์ให้อ้าง capability ของขั้นหลังล่วงหน้า

## แผนผัง Repository

```text
config/                         ค่า simulation และ experiment ที่มี version
docs/
  3d/                           CAD environment และ constrained 3D grammar
  DESIGN_LANGUAGE_BOUNDARY.md  สิ่งที่ระบบค้นหาสามารถและไม่สามารถค้นพบได้
  MATERIAL_DATA_POLICY.md       ขอบเขตสิทธิ์ของแหล่งสำหรับ material record
  PHYSICS_SYSTEM_PLAN.md       domain, contract, solver และ roadmap ฟิสิกส์
  RESEARCH_CHARTER.md           คำถามวิจัย สมมติฐาน และขอบเขต
  VALIDATION_STRATEGY.md        หลักฐานที่ต้องมีก่อนนำไปใช้ทางวิทยาศาสตร์
  WORK_PROTOCOL.md              กฎแผนก่อนทำงานและรายงานผลหลังทำงาน
  work_logs/                    บันทึก plan/result ที่ตรวจย้อนหลังได้
src/formula_ultimate/
  components/                   component model และ typed port ทางฟิสิกส์
  topology/                     candidate graph, mutation และ graph validation
  physics/                      สมการ หน่วย และ numerical solver
  simulation/                   การรันการแข่งขันและ orchestration หลาย fidelity
  telemetry/                    output และหลักฐาน failure ที่ทำซ้ำได้
  experiments/                  baseline, sweep และ multi-seed study
tests/                          unit, invariant, integration และ regression test
```

## ขั้นตอนการพัฒนา

ทุกงานเริ่มด้วย Markdown plan ภาษาอังกฤษและภาษาไทยแยกไฟล์ และจบด้วย
result record ภาษาอังกฤษและภาษาไทยแยกไฟล์ ซึ่งต้องมีหลักฐานที่เทียบเท่าและ
ทำซ้ำได้ Markdown ภาษาอังกฤษทุกไฟล์ที่ดูแลต้องมีไฟล์ `.th.md` คู่กัน อ่าน
[`docs/WORK_PROTOCOL.th.md`](docs/WORK_PROTOCOL.th.md) ก่อนแก้ไขงาน

รันการตรวจ repository ปัจจุบันด้วย:

```powershell
python -m pip install -e .
python scripts/validation/check_material_publication_boundary.py
python -m unittest discover -s tests -v
```

## ขอบเขตการวิจัย

Formula Ultimate ไม่ได้อ้างว่าสามารถลบสมมติฐานของมนุษย์ทั้งหมด Race definition,
energy profile, physics model, material/manufacturing language, component และ
geometry grammar, numerical solver, fidelity gate และ objective คือขอบเขต
การทดลองที่ต้องประกาศ Open-ended search หมายถึงไม่มี conventional architecture
ที่กำหนดล่วงหน้า **ภายในขอบเขตที่ประกาศเหล่านั้น** ไม่ได้หมายถึงไม่มีข้อจำกัด

รูปลักษณ์ใหม่ไม่ใช่หลักฐานของเทคโนโลยีใหม่ และความสำเร็จระดับ Level 0 ไม่ใช่
physical validation ต้องพยายามหักล้างสมมติฐานที่ต้องการในทุก promotion stage

## สัญญาอนุญาต

- **โค้ด** ใช้สัญญาอนุญาต MIT ดู [`LICENSE`](LICENSE)
- **เอกสาร ข้อมูล และภาพประกอบต้นฉบับที่โครงการสร้าง** ใช้ Creative Commons
  Attribution 4.0 International (CC BY 4.0) เฉพาะในขอบเขตที่เจ้าของโครงการ
  มีอำนาจให้สิทธิ์ ดู [`LICENSE-DATA.th.md`](LICENSE-DATA.th.md) โดยไม่รวม
  material ของบุคคลที่สาม, private, restricted และ material ที่ใช้ licence แยก

การให้เครดิต: Chisanupong Injun (2026)
[ORCID 0009-0000-2979-1916](https://orcid.org/0009-0000-2979-1916)

เอกสารกฎของ FIA ที่ลิงก์ไว้ใน `README.md` เผยแพร่โดย FIA
และไม่อยู่ภายใต้สัญญาอนุญาตข้างต้น

## การตรวจสอบข้ออ้างใน repository นี้

[`EVIDENCE.md`](EVIDENCE.md) แมปทุกข้ออ้างเกี่ยวกับโครงการนี้
ไปยังหลักฐานหรือคำสั่งที่ใช้ทำซ้ำผลนั้น และบันทึกสถานะ CI ตามความเป็นจริง
รวมถึงข้อเท็จจริงที่ว่า commit หลัง commit ล่าสุดที่ push ไปแล้วยังไม่เคยรันบน CI
