# สคริปต์คลิปเดโม

ต้นฉบับภาษาอังกฤษ: `README.md`

สคริปต์เหล่านี้อัดคลิปเดโมของ Formula Ultimate Workbench ด้วย Playwright และเพิ่ม
เสียงพากย์ภาษาอังกฤษจาก ElevenLabs เป็นเครื่องมือสำหรับคลิป hackathon ไม่ใช่โค้ด
ผลิตภัณฑ์หรือการทดสอบ ทุกอย่างที่สร้างจะอยู่ในโฟลเดอร์ `artifacts/demo-video/`
ที่ gitignored

| ไฟล์ | หน้าที่ |
|---|---|
| `demo.config.ts` | config ของ Playwright: Edge headless, 1440x900, อัดวิดีโอ, เซิร์ฟเวอร์ของตัวเองที่ `127.0.0.1:8791` ใช้ผู้ช่วย provider แบบ fake |
| `demo.spec.ts` | ฉาก คำบรรยาย วงไฮไลต์ และการ์ดหัวเรื่อง เขียน `scenes.json` ที่มีคำพากย์และเวลาของแต่ละฉาก และช่วงรอที่ต้องตัด |
| `make_voiceover.py` | สร้างเสียง ElevenLabs หนึ่งคลิปต่อฉาก ตัดช่วงรอ ผสมเสียงที่จุดเริ่มแต่ละฉาก และเขียน MP4 |

## วิธีอัด

1. build UI แล้วคัดลอกไปยังโฟลเดอร์ snapshot ที่ config ใช้:

   ```powershell
   npm --prefix ui run build
   Copy-Item -Recurse ui/dist artifacts/demo-video/dist
   ```

2. ให้ Node หา `@playwright/test` จากโฟลเดอร์นี้ได้ (ทำครั้งเดียว):

   ```powershell
   New-Item -ItemType Junction scripts/demo_video/node_modules -Target ui/node_modules
   ```

3. อัด `DEMO_MODE=full` ได้เวอร์ชันยาว (แนวคิด สถาปัตยกรรม บทรถ) ค่าอื่นได้
   เวอร์ชันสำรองแบบสั้น `DEMO_SRC` ชี้เซิร์ฟเวอร์ไปยัง source tree อื่นได้
   (ค่าเริ่มต้น `src`)

   ```powershell
   cd ui; $env:DEMO_MODE='full'; npx playwright test --config ../scripts/demo_video/demo.config.ts
   ```

   ลบ `artifacts/demo-video/data` ก่อนเพื่อให้ประวัติรันว่าง วิดีโอของ Playwright
   ต้องใช้ ffmpeg ของมันเอง (`npx playwright install ffmpeg`)

4. เพิ่มเสียงพากย์ key อ่านจาก environment เท่านั้น ไม่ถูกเขียนลงไฟล์หรือพิมพ์ออก

   ```powershell
   $env:ELEVENLABS_API_KEY='<your key>'; python scripts/demo_video/make_voiceover.py <video.webm> artifacts/demo-video/out/scenes.json artifacts/demo-video/out/demo.mp4
   ```

   ต้องมี `ffmpeg` และ `ffprobe` ใน PATH คลิปเสียงถูกเก็บไว้ที่
   `artifacts/demo-video/out/voice/` ให้ลบเมื่อแก้คำพากย์

## ข้อจำกัด

คลิปแสดงเฉพาะผลลัพธ์ Level-0 แบบสังเคราะห์ เดโมใช้ผู้ช่วย provider แบบ fake
คำตอบ AI ในคลิปจึงเป็นข้อความที่เตรียมไว้ แต่ tool call และรันที่มันเริ่มเป็นของจริง
