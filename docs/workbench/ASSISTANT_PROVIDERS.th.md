# Provider ของผู้ช่วยและ API key

ต้นฉบับภาษาอังกฤษ: `ASSISTANT_PROVIDERS.md`

ผู้ช่วยของ workbench ใช้ Anthropic, OpenAI, Google Gemini, provider ออฟไลน์
`fake` และ provider อื่นกี่เจ้าก็ได้ที่เชื่อมต่อผ่าน base URL (Work 334)
ตั้งค่าทั้งหมดได้ในโปรแกรม ไม่ต้องแก้ไฟล์

## ใส่ key ในโปรแกรม

1. เปิด workspace **AI Tune** แล้วหา **AI chat**
2. เปิด **Providers & API keys**
3. สำหรับ Anthropic, OpenAI หรือ Gemini: วาง key แล้วกด **Save key**
4. สำหรับ provider อื่น: เลือกจาก **Start from** (DeepSeek, Groq, OpenRouter,
   Mistral, xAI, Together AI, Ollama, LM Studio) หรือพิมพ์เอง แล้วกรอก
   **Base URL**, **API key** (เว้นว่างได้ถ้าเป็นเซิร์ฟเวอร์ในเครื่องที่ไม่ต้องใช้
   key), **Model** และ **API format** แล้วกด **Add provider**
5. provider จะปรากฏในตัวเลือก **Provider** และถูกเลือกไว้

ชื่อ model ดูจากเอกสารของ provider นั้น โปรแกรมไม่ได้แนบรายการ model มาให้

**API format:**

- `OpenAI chat completions`: provider มี endpoint `/chat/completions` ที่เข้ากับ
  OpenAI ได้ (provider ส่วนใหญ่, Ollama, LM Studio, vLLM)
- `Anthropic Messages`: provider มี endpoint `/v1/messages` ที่เข้ากับ
  Anthropic ได้

## ค่าถูกบันทึกไว้ที่ไหน

ค่าที่พิมพ์ในโปรแกรมถูกเขียนลง `<DataDir>/.env` (`artifacts/workbench/.env`
เมื่อใช้ค่าเริ่มต้นของสคริปต์เริ่มระบบ) เซิร์ฟเวอร์อ่านไฟล์นี้อีกครั้งเมื่อเปิด
ครั้งถัดไป จึงใส่ key แค่ครั้งเดียว

- ไฟล์เก็บ key เป็น **ข้อความธรรมดา** โฟลเดอร์ `artifacts/` ถูก gitignore
  ห้ามคัดลอกหรือแชร์ไฟล์นี้
- key ที่บันทึกแล้วจะไม่ถูกส่งกลับจาก API หรือแสดงในโปรแกรม โปรแกรมแสดงแค่
  `key saved in the app`, `key from the environment` หรือ `no key`
- ค่าที่บันทึกในโปรแกรมมีลำดับเหนือกว่าตัวแปร environment ชื่อเดียวกัน
  **Remove key** ลบ key ที่บันทึกในโปรแกรม หลังจากนั้นจะกลับไปใช้ตัวแปร
  environment (ถ้ามี)
- `create_app(data_dir, env_file=...)` ย้ายไฟล์ไปที่อื่นได้

## กฎที่เซิร์ฟเวอร์บังคับใช้

- ชื่อ provider: 1-32 ตัวอักษร ขึ้นต้นด้วยอักษรตัวเล็ก ตามด้วยอักษรตัวเล็ก
  ตัวเลข หรือ `_` และต้องไม่ซ้ำชื่อ provider หลัก
- Base URL: `https://` หรือ `http://` เฉพาะ `localhost`, `127.0.0.1`, `::1`
  หรือ `*.localhost` และห้ามมีชื่อผู้ใช้หรือรหัสผ่านใน URL
- การเปลี่ยน base URL ของ provider จะล้าง key ที่บันทึกไว้ เว้นแต่ใส่ key ใหม่
  เพื่อไม่ให้ key ถูกส่งไปยัง host ใหม่โดยไม่ตั้งใจ
- คำขอตั้งค่าต้องเป็น `application/json` (มิฉะนั้นได้ HTTP 415) ค่าที่ไม่ถูกต้อง
  ได้ HTTP 422 พร้อมเหตุผล

## ตัวแปร environment (ไม่บังคับ)

กำหนด provider เดียวกันได้โดยไม่ใช้โปรแกรม:

| ตัวแปร | ความหมาย |
|---|---|
| `FU_CUSTOM_PROVIDERS` | id ของ provider คั่นด้วยจุลภาค เช่น `deepseek,ollama` |
| `FU_CUSTOM_<ID>_BASE_URL` | base URL (จำเป็น) |
| `FU_CUSTOM_<ID>_MODEL` | ชื่อ model (จำเป็น) |
| `FU_CUSTOM_<ID>_API_KEY` | key (ไม่บังคับ) |
| `FU_CUSTOM_<ID>_FORMAT` | `openai` (ค่าเริ่มต้น) หรือ `anthropic` |
| `FU_CUSTOM_<ID>_LABEL` | ชื่อที่แสดง (ค่าเริ่มต้น: id) |

`<ID>` คือ id ในรูปตัวพิมพ์ใหญ่ ช่อง `openai_compatible` เดิมช่องเดียว
(`FU_ASSISTANT_BASE_URL`, `FU_ASSISTANT_API_KEY`) ยังใช้ได้

เมื่อไม่ระบุ provider, chat ใช้ตัวแรกที่ตั้งค่าครบตามลำดับ `anthropic`,
`openai`, `gemini`, `openai_compatible` แล้วตามด้วย provider ที่ตั้งเองตาม
ลำดับในรายการ **Explain run** ยังเลือกอัตโนมัติแค่ `anthropic` provider อื่น
ต้องเลือกเอง สำหรับ provider ที่ตั้งเอง model คือ model ในคำขอ ถ้าไม่มีใช้
`MODEL` ของตัวเอง ถ้าไม่มีใช้ `FU_ASSISTANT_MODEL`

## HTTP API

| Method และ path | Body | ผลลัพธ์ |
|---|---|---|
| `GET /api/assistant/providers` | - | แถวของ provider (ไม่มีค่า key) |
| `PUT /api/assistant/providers/{anthropic,openai,gemini}` | `{"api_key": "..."}` | บันทึก key แล้วส่งแถวกลับ |
| `PUT /api/assistant/providers/{id}` | `{"base_url", "model", "api_key"?, "format"?, "label"?}` | สร้างหรือแก้ provider ที่ตั้งเอง |
| `DELETE /api/assistant/providers/{id}` | - | ลบ provider ที่ตั้งเอง หรือ key ของ provider หลักที่บันทึกในโปรแกรม; 404 ถ้าไม่มี |

## ข้อจำกัด

- เซิร์ฟเวอร์ไม่มีการ login และ bind ที่ `127.0.0.1` หน้าเว็บจาก site อื่นส่งคำขอ
  `PUT`/`DELETE` แบบ JSON เหล่านี้ไม่ได้หากไม่ผ่าน CORS preflight ซึ่งโปรแกรม
  ไม่อนุญาต หน้าเว็บแบบ DNS-rebinding ยังเปลี่ยนค่าได้ แต่ย้าย key ที่บันทึกไว้
  ไปยัง host ใหม่ไม่ได้
- ไม่ได้ใช้ keychain ของระบบปฏิบัติการ
- คำตอบของผู้ช่วยยังเป็นคำแนะนำ Level-0 แบบ reduced-order ไม่ว่า provider ใด
  ตอบ และไม่ใช่การยืนยันทางฟิสิกส์
