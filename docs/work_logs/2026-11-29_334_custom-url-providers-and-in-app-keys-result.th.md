# ผลลัพธ์ Work 334: provider ที่ใช้ URL เองและการใส่ API key ในโปรแกรม

ต้นฉบับภาษาอังกฤษ: `2026-11-29_334_custom-url-providers-and-in-app-keys-result.md`

แผน: `2026-11-29_334_custom-url-providers-and-in-app-keys-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- ไฟล์ใหม่ `src/formula_ultimate/workbench/settings.py`: ตัวอ่าน/ตัวเขียน `.env`
  แบบ atomic, `AssistantSettings`, `save_provider`, `delete_provider`, การตรวจ
  base URL และฟิลด์ต่าง ๆ
- `src/formula_ultimate/workbench/providers.py`: `CustomProvider`,
  `custom_providers`, ตัวแปร `FU_CUSTOM_*`, แถวของ provider ที่ตั้งเองใน
  `list_providers` (พร้อม `key_source`, `key_saved`, `editable`), การเลือกและ
  ลำดับอัตโนมัติที่รวม id ที่ตั้งเอง, `_build_custom` สำหรับ format `openai` และ
  `anthropic`; `AnthropicProvider` รับ `name` ได้
- `src/formula_ultimate/workbench/assistant.py`: client Anthropic เริ่มต้นรับ key
  จาก environment ที่ใช้งานจริง (key ที่บันทึกในโปรแกรมใช้กับ explain ได้)
- `src/formula_ultimate/workbench/app.py`: ตัวเลือก `env_file` (ค่าเริ่มต้น
  `<data_dir>/.env`), `PUT`/`DELETE /api/assistant/providers/{name}`, chat และ
  explain ใช้ environment ที่ใช้งานจริง; ลบ `import os` ที่ไม่ได้ใช้
- UI: `ui/src/api/types.ts`, `ui/src/api/client.ts`, `ui/src/App.tsx`,
  `ui/src/shell/Shell.tsx`, `ui/src/shell/shell.css`, `ui/src/tune/useChat.ts`,
  `ui/src/tune/ChatPanel.tsx`, ไฟล์ใหม่ `ui/src/tune/ProviderSettings.tsx`
- การทดสอบ: ไฟล์ใหม่ `tests/test_workbench_custom_providers.py` (15 tests),
  ไฟล์ใหม่ `ui/src/tune/ProviderSettings.test.tsx` (5 tests)
- เอกสาร: ไฟล์ใหม่ `docs/workbench/ASSISTANT_PROVIDERS.md` / `.th.md`

## การตัดสินใจ

- ผู้ใช้เลือกให้มีหลาย provider ที่ตั้งชื่อเอง และใส่ key ในโปรแกรมโดยโปรแกรม
  บันทึกลงไฟล์ `.env` เอง
- ค่าที่บันทึกในโปรแกรมมีลำดับเหนือกว่าตัวแปร environment ชื่อเดียวกัน
- การเปลี่ยน base URL ของ provider ที่ตั้งเองต้องส่ง `api_key` ใหม่ (UI ส่ง key
  ว่างและแจ้งผู้ใช้) key ที่บันทึกไว้จึงไม่ถูกส่งไป host ใหม่
- `http://` ใช้ได้เฉพาะ host ในเครื่อง; ปฏิเสธ URL ที่มี userinfo; `PUT` ต้องเป็น
  `application/json` (มิฉะนั้นได้ 415)
- preset มีแค่ base URL ไม่มีชื่อ model
- ไม่ได้แก้ `USER_GUIDE.*` เพราะ Work 333 มีการแก้ที่ยังไม่ commit อยู่ในไฟล์นั้น

## การตรวจสอบ (ทุกข้อ exit 0)

1. `PYTHONPATH=src python -m unittest tests.test_workbench_custom_providers` → `Ran 15 tests ... OK`
2. `PYTHONPATH=src python -m unittest discover -s tests -p "test_workbench*.py"` → `Ran 167 tests in 87.444s OK`
3. `npm --prefix ui test` → `Test Files 34 passed (34)`, `Tests 121 passed (121)`
4. `npm --prefix ui run build` → `tsc --noEmit` และ `vite build` สำเร็จ
   (ครั้งแรกล้มเหลวเพราะ mock `vi.fn` สองตัวในการทดสอบใหม่ไม่มี type แก้แล้ว
   รันใหม่) มีแค่คำเตือนขนาด chunk ที่มีอยู่เดิม
5. ตรวจจริง: เซิร์ฟเวอร์ที่ `127.0.0.1:8799` กับ data dir ชั่วคราว ในเบราว์เซอร์
   เพิ่ม preset Ollama พร้อม model `llama3.2` แล้วปรากฏเป็น
   `Ollama (this computer) (custom)` และถูกเลือกไว้ ไฟล์ `.env` มีบรรทัด
   `FU_CUSTOM_OLLAMA_*` ไม่ได้เรียก provider จริง
6. `git diff --cached --check` → ไม่มีผลลัพธ์

## ข้อจำกัด

- key เก็บเป็นข้อความธรรมดาใน `<DataDir>/.env` ไม่ใช้ keychain ของ OS
- เซิร์ฟเวอร์ในเครื่องไม่มีการยืนยันตัวตน DNS rebinding อาจเปลี่ยนค่าได้ (แต่ย้าย
  key ที่บันทึกไว้ไม่ได้)
- ไม่ได้เรียก provider ภายนอกจริง ตรวจแค่ว่า client ของ SDK ได้ base URL และ key
  ถูกต้อง

## งานต่อเนื่อง

- เพิ่มลิงก์ `ASSISTANT_PROVIDERS.md` ใน `USER_GUIDE.md` หัวข้อ 6 และแก้ประโยค
  "Keys are never written to files" หลังจาก Work 333 ถูก commit
