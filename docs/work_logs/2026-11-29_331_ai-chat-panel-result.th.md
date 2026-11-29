# ผลงาน Work 331: แผงแชต AI ใน workspace AI Tune (แผนแถว 317c)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_331_ai-chat-panel-result.md`

แผน: `2026-11-29_331_ai-chat-panel-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `ui/src/api/types.ts`: `ProviderInfo`, `ChatMessage`, `ChatToolCall`,
  `ChatRequest`, `ChatResponse`
- `ui/src/api/client.ts`: `listProviders()` (`GET /api/assistant/providers`)
  และ `chat(body, signal)` (`POST /api/assistant/chat` ยกเลิกได้)
- `ui/src/App.tsx`: ส่ง `listProviders` และ `chat` ผ่านชนิดของ client
- `ui/src/run/useRunManager.ts`: `addExternalRun(record)` เพิ่ม run ที่เริ่ม
  จากที่อื่น (AI) เข้าประวัติ run กันซ้ำด้วย `run_id` โดยไม่แตะสถานะ run
  ที่ผู้ใช้กำลังดู
- ไฟล์ใหม่ `ui/src/tune/useChat.ts`: hook วงจรชีวิตแชตที่ `Shell` เป็นเจ้าของ
  ประวัติแชตและคำขอที่ค้างอยู่จึงอยู่รอดเมื่อสลับ workspace โหลด provider
  (ค่าเริ่มต้น: provider ตัวแรกที่ตั้งค่าแล้วที่ไม่ใช่ `fake`) model, max runs
  (0..50 ค่าเริ่มต้น 5 ถามยืนยันเมื่อเกิน 20) ส่งพร้อมประวัติ user/assistant
  ทั้งหมด Stop (ยกเลิก fetch และเพิ่มหมายเหตุว่า run บนเซิร์ฟเวอร์ยังทำงานต่อ)
  ข้อผิดพลาด และดึง `runs_started` ด้วย `getRun` แล้วส่งเข้าประวัติ run
- ไฟล์ใหม่ `ui/src/tune/ChatPanel.tsx`: แผงแสดงผลที่มี
  `assistant-provider-select` (provider ที่ไม่ได้ตั้งค่าถูกปิด ป้ายบอกตัวแปร
  key) `assistant-model-input`, `assistant-max-runs`,
  `assistant-chat-input`, `assistant-chat-send`, `assistant-chat-stop`,
  `assistant-chat-reply`, `assistant-chat-provider` และ
  `assistant-chat-claim` หนึ่งชุดต่อคำตอบ และ `tool-call-card` ที่พับได้
  หนึ่งใบต่อ tool call พร้อม arguments และ result (ตัดที่ 4000 ตัวอักษร)
  หรือ `tool-call-error`
- `ui/src/shell/Shell.tsx`: ต่อ `useChat` และ `ChatPanel` เข้ากับ AI Tune
- `ui/src/shell/shell.css`: สไตล์แผงแชต (ประวัติเลื่อนได้ `pre` ตัดบรรทัด
  ไม่มี overflow แนวนอน)
- ไฟล์ใหม่ `ui/src/tune/ChatPanel.test.tsx`: เทสต์ Vitest 5 ตัว ครอบคลุม
  การโหลด provider และตัวเลือกที่ถูกปิด เนื้อหาคำขอและการแสดงคำตอบกับการ์ด
  tool (รวมการ์ด error) การเชื่อมประวัติ run แบบกันซ้ำ Stop และการปฏิเสธใน
  confirm ข้อผิดพลาดของแชตและของการโหลด provider และประวัติในคำขอที่สอง

## การตัดสินใจ

- สถานะแชตอยู่ใน hook ที่เรียกจาก `Shell` ไม่ได้อยู่ในแผง เพราะ spec e2e
  สลับไป Simulate หลังได้คำตอบ และ run ของ AI ต้องยังอยู่ใน `run-history`
  คำขอที่ค้างระหว่างสลับยังส่ง run ของมันเข้าประวัติได้
- run ของ AI ถูกเพิ่มด้วย `watched: false` และดึง record ครั้งเดียวหลังได้
  คำตอบ provider fake รอ run จนจบ record จึงเป็นสถานะสิ้นสุด โมเดลของ vendor
  ที่ไม่รอจะทิ้งรายการที่ยังไม่สิ้นสุดไว้ (ข้อจำกัด)
- การแก้หลังรีวิว (Claude): Codex แสดง `providerError ?? error` ทำให้ความ
  ล้มเหลวในการโหลด provider ซ่อนข้อผิดพลาดของแชตทุกครั้งหลังจากนั้น (เทสต์
  ของมันเองล้ม) ตอนนี้แสดงทั้งคู่ และป้องกัน `formatResult` จาก
  `JSON.stringify(undefined)` พบก่อน commit จึงไม่ใช่ bug report ของงานที่
  commit แล้ว

- หมายเหตุกระบวนการ: เขียนแผนด้วย heredoc ของ Bash ก่อนแก้โค้ด แต่การเขียนไฟล์
  นั้นไม่ถูกบันทึก (พบตอนจะเปลี่ยนสถานะ) จึงสร้างไฟล์แผนใหม่ภายหลังด้วยเครื่องมือ
  Write ด้วยเนื้อหาเดิม และระบุไว้ในแผน

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ built in 507ms` (มีแค่คำเตือนขนาด chunk) |
| `npm --prefix ui run test` | 0 | `Test Files 33 passed (33)`, `Tests 116 passed (116)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 `Ran 1298 tests`, `OK (skipped=11)`; Gate 3 `Ran 23 tests`, `FAILED (failures=2)` ทั้งสองเป็นเทสต์ hand-in (แถว 319) |

การรัน `npm --prefix ui run test` ครั้งแรกหลังงานของ Codex ล้ม 1 จาก 116
(`expected 'provider down' to contain 'bad chat'`) และผ่านหลังการแก้จากรีวิว

## ข้อจำกัด

- ยังไม่ได้รัน Gate 5 (`acceptance/e2e/ai-chat.spec.ts`): `verify.ps1` หยุดที่
  Gate 3 จนกว่าจะมี hand-in และคำสั่ง Playwright แยกต้องขออนุมัติในรอบนี้
  test id ตรงกับ spec จากการตรวจด้วยตาเท่านั้น
- ไม่มี streaming แผงแสดงคำตอบเมื่อ tool loop ทั้งหมดจบ
- Stop ไม่ยกเลิก run ที่เซิร์ฟเวอร์เริ่มไปแล้ว (ไม่มี endpoint ยกเลิก)
- run ที่ AI เริ่มและยังไม่สิ้นสุดจะไม่ถูก poll ต่อ
- ทุกผลลัพธ์ยังเป็น Level-0 แผงแสดง `claim_level` ของคำตอบ

## งานต่อไป

- Work 332 แผนแถว 318: รัน Playwright บน Edge แก้สิ่งที่พบ รวม spec แชต AI
- แถว 319: `scripts/run_workbench.ps1` และคู่มือผู้ใช้ (แก้ Gate 3)

## ผู้ทำ

Codex เขียน implementation และเทสต์ (`artifacts/codex331_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-165636.log`) Claude เขียน spec
รีวิว diff แก้ปัญหาข้อผิดพลาดถูกซ่อนและการป้องกัน result ที่เป็น undefined
และรันการตรวจสอบทั้งหมด (sandbox ของ Codex เริ่ม worker ของ Vitest ไม่ได้:
`spawn EPERM`)
