# แผน Work 334: provider ที่ใช้ URL เองและการใส่ API key ในโปรแกรม

ต้นฉบับภาษาอังกฤษ: `2026-11-29_334_custom-url-providers-and-in-app-keys-plan.md`

Status: Completed

## วัตถุประสงค์

ให้ผู้ช่วยของ workbench ใช้ provider อื่นนอกจาก Anthropic, OpenAI และ Gemini
ที่ต้องใช้ base URL ได้ (เช่น DeepSeek, Groq, OpenRouter, Mistral, xAI,
Together, Kimi หรือเซิร์ฟเวอร์ในเครื่องอย่าง Ollama / LM Studio / vLLM) และให้
ผู้ใช้พิมพ์ key และค่าของ provider ในโปรแกรมได้เอง ไม่ต้องแก้ไฟล์หรือตัวแปร
environment ค่าที่พิมพ์ในโปรแกรมจะถูกบันทึกลงไฟล์ `.env` จึงยังอยู่เมื่อเปิด
โปรแกรมครั้งถัดไป

การตัดสินใจของผู้ใช้ (2026-11-29): มีหลาย provider ที่ตั้งชื่อเองพร้อมกันได้;
ผู้ใช้พิมพ์ key ในโปรแกรม และโปรแกรมสร้างไฟล์ `.env` เอง

## ขอบเขต

- ไฟล์ใหม่ `src/formula_ultimate/workbench/settings.py`: ตัวอ่านและตัวเขียน
  `.env` แบบ atomic ขนาดเล็ก (ไม่เพิ่ม dependency) และ `AssistantSettings`
  ที่เก็บค่าที่บันทึกไว้และให้ environment ที่ใช้งานจริง: environment ของ
  process โดยมีค่าที่บันทึกจากโปรแกรมทับด้านบน
- `providers.py`: provider ที่ตั้งชื่อเองอ่านจาก environment:
  `FU_CUSTOM_PROVIDERS=id1,id2` และต่อ id มี `FU_CUSTOM_<ID>_LABEL`,
  `_BASE_URL`, `_API_KEY`, `_MODEL`, `_FORMAT` (`openai` chat-completions หรือ
  `anthropic` Messages API) แสดงใน `list_providers` เลือกด้วยชื่อได้ ต่อท้าย
  ลำดับเลือกอัตโนมัติหลัง provider หลัก และสร้าง `OpenAIProvider` หรือ
  `AnthropicProvider` ด้วย base URL นั้น ช่อง `openai_compatible` เดิมยังทำงาน
  เหมือนเดิม
- `app.py`: ไฟล์ `.env` อยู่ที่ `<data_dir>/.env` เป็นค่าเริ่มต้น
  (`create_app(env_file=...)` เปลี่ยนได้); providers, chat และ explain ใช้
  environment ที่ใช้งานจริง; route ใหม่ `PUT /api/assistant/providers/{name}`
  (บันทึก key ของ provider หลัก หรือสร้าง/แก้ provider ที่ตั้งเอง) และ
  `DELETE /api/assistant/providers/{name}` (ลบ provider ที่ตั้งเอง หรือ key ของ
  provider หลักที่บันทึกจากโปรแกรม) response ไม่มี key เลย แสดงแค่
  `key_saved` และ `key_source`
- การตรวจสอบ: id `^[a-z][a-z0-9_]{0,31}$` และไม่ซ้ำชื่อ provider หลัก; base URL
  ต้องเป็น `https://` หรือ `http://` เฉพาะ `localhost`, `127.0.0.1`, `::1`;
  ไม่มีอักขระควบคุม; มีขีดจำกัดความยาว การเปลี่ยน base URL ของ provider ที่
  ตั้งเองโดยไม่ส่ง key ใหม่จะล้าง key ที่บันทึกไว้ เพื่อไม่ให้ key ถูกส่งไปยัง
  host ใหม่โดยไม่ตั้งใจ
- UI (`ui/src/tune`): ส่วน "Providers & API keys" ในแผง AI chat: วาง key ของ
  Anthropic / OpenAI / Gemini, เพิ่ม / แก้ / ลบ provider ที่ตั้งเอง (ชื่อ, base
  URL, key, model, format) ช่อง key เป็นช่องรหัสผ่านและไม่แสดง key กลับมา
  รายการ provider โหลดใหม่หลังบันทึก
- การทดสอบ: `tests/test_workbench_custom_providers.py` (อ่าน/เขียนไฟล์ env,
  การใส่เครื่องหมายคำพูด, การแสดง/เลือก/สร้าง provider ที่ตั้งเองด้วย client
  ปลอม, กฎของ base URL, key ไม่อยู่ใน response, การเปลี่ยน URL ล้าง key, ค่ายัง
  อยู่เมื่อสร้าง `create_app` ใหม่) และการทดสอบ UI
  `ui/src/tune/ProviderSettings.test.tsx`
- เอกสาร: ไฟล์ใหม่สองภาษา `docs/workbench/ASSISTANT_PROVIDERS.md` / `.th.md`
  ไม่แก้ `USER_GUIDE.md` ในงานนี้เพราะ Work 333 มีการแก้ที่ยังไม่ commit อยู่
  ในไฟล์นั้น การเพิ่มลิงก์เป็นงานต่อเนื่อง

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_custom_providers tests.test_workbench_providers tests.test_workbench_chat -v`
2. `python -m unittest discover -s tests -p "test_workbench*.py"`
3. `npm --prefix ui test`
4. `npm --prefix ui run build` (รวม `tsc --noEmit`)
5. `git diff --cached --check`

## เกณฑ์ความสำเร็จ

ทุกคำสั่งข้างต้นจบด้วย exit 0; provider ที่ตั้งเองซึ่งบันทึกผ่าน API ถูกแสดง
และใช้งานได้หลังสร้าง app ใหม่บน data dir เดิม; ไม่มี response หรือ log ใดมีค่า
key

## ความเสี่ยง

- ไฟล์ `.env` เก็บ key เป็นข้อความธรรมดาบนดิสก์ อยู่ใต้ data dir
  (`artifacts/workbench/` เป็นค่าเริ่มต้น ซึ่งถูก gitignore) บันทึกไว้ในเอกสาร
- เซิร์ฟเวอร์ไม่มีการยืนยันตัวตน และ bind ที่ 127.0.0.1 เท่านั้น หน้าเว็บข้าม
  site ส่ง `PUT`/`DELETE` แบบ JSON ไม่ได้หากไม่ผ่าน CORS preflight ซึ่ง app
  ไม่อนุญาต หน้าเว็บแบบ DNS-rebinding ยังเปลี่ยนค่าได้ แต่กฎการเปลี่ยน URL
  ทำให้ส่ง key ที่บันทึกไว้ไปที่อื่นไม่ได้ บันทึกเป็นข้อจำกัด
- ค่าที่บันทึกจากโปรแกรมทับ environment ของ process; บันทึกไว้ในเอกสาร

## สิ่งที่ไม่ทำ

ไม่เปลี่ยน physics, runs, tools หรือขีดจำกัดของ chat; ไม่ใช้ keychain ของ OS;
ไม่แก้ `scripts/run_workbench.ps1` หรือ `USER_GUIDE.*` (Work 333 เป็นเจ้าของ
การแก้ส่วนนั้น)
