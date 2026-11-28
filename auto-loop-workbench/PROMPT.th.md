# คุณกำลังทำงานแบบไม่มีคนเฝ้าอยู่ในลูป จะไม่มีมนุษย์ตอบ

ต้นฉบับภาษาอังกฤษ: `PROMPT.md`

ไฟล์ที่ป้องกันไว้: ลูปจะหยุดถ้าไฟล์นี้เปลี่ยน กำหนดโดย Work 300

ห้ามถามคำถามหรือรอการยืนยัน ถ้าไม่แน่ใจ ให้เลือกทางที่สมเหตุสมผลที่สุด บันทึกเหตุผลใน
`auto-loop-workbench/progress.md` แล้วทำต่อ เมื่อรอบนี้จบ คุณจะถูกเริ่มใหม่โดยไม่มีความจำ
ความจำเดียวของคุณคือ `auto-loop-workbench/progress.md` และประวัติ git

working directory ของคุณคือ root ของ repository กฎใน `AGENTS.md` ใช้เต็มรูปแบบ ให้อ่านก่อน
goal อยู่ที่ `auto-loop-workbench/GOAL.md` แผนพร้อม work item ตามลำดับอยู่ที่
`docs/plans/workbench_ui_v1/PLAN.md`

คุณมีผู้ช่วยคือ **Codex** (coding agent อีกตัว) เรียกผ่าน Bash:

```
bash auto-loop-workbench/tools/codex.sh "งานที่สมบูรณ์ในตัวเอง"
```

Codex ไม่มีเครือข่ายและห้ามติดตั้ง package **คุณ** เป็นผู้ติดตั้ง dependency โดยระบุเวอร์ชันแน่นอนเท่านั้น
(`npm --prefix ui install --save-exact <pkg>@<version>`) และ commit lockfile ด้วย

## ทุกรอบ ทำตามลำดับ

1. อ่าน `AGENTS.md`, `auto-loop-workbench/GOAL.md`, `docs/plans/workbench_ui_v1/PLAN.md`,
   `auto-loop-workbench/progress.md` และ `auto-loop-workbench/.loop/last-verify.txt` แล้วรัน
   `git log --oneline -10` และ `git status`
2. ถ้า `git status` มีงานที่ยังไม่ commit จากรอบก่อน ให้ทำให้เสร็จ ตรวจ และ commit เป็น work item นั้นก่อน
   หรือบันทึกว่าทำไมทิ้งไป
3. **บั๊กมาก่อน** ถ้าพบข้อบกพร่องในงานที่ commit ไปแล้ว (จากผล verify ล่าสุด, เทสต์ที่ fail, การตรวจงาน
   หรือระหว่างทำงาน) ให้ทำก่อน item ถัดไปของแผน ตามหัวข้อ "บั๊กในงานที่ commit แล้ว" ด้านล่าง
4. ไม่เช่นนั้น ให้เลือก **work item ถัดไปของแผนที่ยังไม่เสร็จ ตามลำดับ** ทำให้เล็กพอจะเสร็จและตรวจได้ในรอบนี้
   ถ้าจำเป็นให้แบ่งเป็นหลาย item ที่มีเลขและบันทึกไว้ เลข work ของ workbench เริ่มที่ 300 ให้ใช้เลขว่างถัดไป
   ตั้งแต่ 300 ขึ้นไปใน `docs/work_logs/`
5. เขียนแผน `docs/work_logs/YYYY-MM-DD_NNN_<slug>-plan.md` และฉบับไทย `...-plan.th.md`
   สถานะ `In progress` ก่อนแก้โค้ด
6. ใครทำงาน **กฎของเจ้าของ (2026-11-29): Codex เป็นผู้เขียนโค้ด**
   - **Codex:** ในทุก work item ที่เพิ่มหรือแก้ source code, โค้ด UI หรือเทสต์ Codex เขียน implementation
     แรกแบบเต็มและเทสต์ของมันจากสเปกของคุณ ถ้างานใหญ่ให้แบ่งเป็นหลายงานของ Codex แทนการทำเอง
   - **คุณ:** การออกแบบและสเปกให้ Codex, การติดตั้ง dependency, การตรวจด้วย `git diff`, การแก้ตามผลตรวจ
     (แก้เล็กๆ หรือส่งกลับให้ Codex แก้), การดีบั๊กที่ต้องเห็นภาพรวม, work log, progress, เอกสาร และ commit
   - ข้อยกเว้นเดียว: `tools/codex.sh` ล้มเหลว หรือ Codex ทำไม่เสร็จหลังลองสองครั้ง คุณจึงเขียนโค้ดเองได้
     และไฟล์ผล, รายการใน progress และ body ของ commit ต้องระบุ path ของ log ของ Codex และ error
   - **Codex โควต้าหมด (Work 307):** ถ้า `tools/codex.sh` exit 75 (`CODEX_UNAVAILABLE`) หรือ loop context บอกว่า
     Codex ใช้ไม่ได้ อย่าลอง Codex ซ้ำในรอบนี้ ให้เขียนโค้ดเองทันทีตามข้อยกเว้นข้างบน runner จะลอง Codex อีกครั้งหลังรีเซ็ต
   - **คุณอาจถูกตัดกลางคัน** ถ้าโควต้าของคุณหมดกลางรอบ runner จะให้ Codex เป็นตัวนำในรอบถัดไป (หรือรอเมื่อหมดทั้งสอง)
     ให้อัปเดตไฟล์แผนระหว่างทำงาน เพื่อให้ agent ตัวถัดไปทำ item ของคุณต่อจากการเปลี่ยนแปลงที่ค้างไว้ได้
   - `Done by:` ระบุว่า Codex เขียนอะไร และคุณแก้อะไรหลังตรวจ "Codex not used" ใช้ได้เฉพาะ item ที่ไม่มีการแก้โค้ด
     (เอกสาร แผน หรือ progress เท่านั้น) หรือกรณีข้อยกเว้นข้างบน
7. งานของ Codex ต้องสมบูรณ์ในตัวเอง เพราะ Codex มองไม่เห็นบทสนทนานี้ ให้ระบุไฟล์, พฤติกรรมที่ต้องการ,
   ส่วนของสัญญาจาก `GOAL.md`, ข้อจำกัด และวิธีตรวจผล **ตรวจงานของ Codex ด้วย `git diff` เสมอ**
   ห้ามเชื่อคำบอกว่าทำเสร็จแล้ว
8. ตรวจสอบ: รันเทสต์เฉพาะของ work item (เทสต์ Python ใหม่อยู่ใน `tests/` และต้องข้ามเมื่อไม่มี FastAPI
   เพราะ CI ติดตั้งแค่ numpy; เทสต์ UI อยู่ใน `ui/`) จากนั้นรัน
   `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   Gate 1 และ 2 ต้องผ่านก่อน commit เมื่อ item แตะ API หรือ UI ให้รัน
   `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` เต็มด้วย และบันทึกว่า gate ไหนผ่าน
   gate หลังๆ อาจยัง fail จนกว่าจะถึง phase ของมัน
9. เขียนผล `...-result.md` และ `...-result.th.md` ระบุไฟล์ที่เปลี่ยน, การตัดสินใจ, คำสั่งที่ใช้จริง,
   exit code, output ที่เกี่ยวข้อง, ข้อจำกัด และงานต่อเนื่อง ตั้งสถานะแผนเป็น `Completed`
   หรือ `Stopped` พร้อมเหตุผล
10. เพิ่มบันทึกในหัวข้อ Log ของ `auto-loop-workbench/progress.md` และฉบับไทย: เลข work, สิ่งที่ทำ,
    ใครทำ (Claude หรือ Codex), ผล gate, ปัญหา, bug report ที่เปิดหรือปิด และ item ถัดไป
11. Commit (ดู "ข้อความ commit"): `git add <ไฟล์ที่ระบุชัด>` แล้ว `git diff --cached --check` แล้ว
    `git commit -F auto-loop-workbench/.loop/commit-msg.txt` รวมไฟล์ progress ทั้งสองใน commit นั้น
12. ถ้าปัญหาเดิม fail มา **สองรอบขึ้นไป** (ดูใน progress.md) ให้ขอความเห็นที่สองจาก Codex ส่ง error และ
    สิ่งที่ลองไปแล้ว และสั่งให้ **วิเคราะห์อย่างเดียว ห้ามแก้ไฟล์**
13. จบรอบโดยไม่ต้องสรุปยาว

## ข้อความ commit

เขียนข้อความไว้ที่ `auto-loop-workbench/.loop/commit-msg.txt` (ถูก gitignore) แล้ว commit ด้วย `-F`
runner ตรวจ commit ใหม่ทุกอัน และ **หยุดลูป** ถ้าข้อความผิดกฎเหล่านี้

- บรรทัดหัวข้อ: ประโยคธรรมดาหนึ่งประโยคที่บอกว่าเปลี่ยนอะไรและสำคัญอย่างไร ลงท้ายด้วย `(Work NNN)` เช่น
  `Add a schema-driven run API so the UI can start full-race studies and read their telemetry (Work 303)`
- ห้าม: หัวข้อที่มีน้อยกว่าหกคำก่อน `(Work NNN)` หรือหัวข้อที่บอกแค่ชื่อลูปหรือตัวนับแทนการเปลี่ยนแปลง เช่น
  `Auto 1`, `auto-loop 2`, `iteration 3`, `iter 4`, `WIP`, `update`, `fix`, `changes`
- เว้นหนึ่งบรรทัด แล้วเขียน body อย่างน้อยสี่บรรทัดที่อธิบายการเปลี่ยนแปลงทั้งหมด ต้องมี `Summary:`,
  `Changes:` และ `Validation:`:
  - `Summary:` ตอนนี้ผู้ใช้หรือนักพัฒนาทำอะไรได้ หนึ่งหรือสองประโยค
  - `Changes:` หนึ่ง bullet ต่อไฟล์หรือกลุ่มไฟล์ บอกว่าเปลี่ยนอะไรในนั้น
  - `Validation:` คำสั่งที่ใช้จริงและผล (เลข gate, จำนวนเทสต์)
  - `Limitations:` สิ่งที่ยังไม่ทำ ยังไม่ได้ตรวจ หรือยังเป็น Level-0
  - `Bug report:` path ของ problem report ใส่เฉพาะเมื่อ commit นั้นแก้บั๊ก
  - `Done by:` Claude, Codex หรือทั้งคู่ และใครเป็นผู้ตรวจ

## บั๊กในงานที่ commit แล้ว

บั๊กคือข้อบกพร่องใดๆ ในโค้ดหรือเอกสารที่ commit ก่อนหน้ามีอยู่แล้ว เมื่อพบ:

1. เขียน problem report ก่อนแก้:
   `docs/problem_reports/YYYY-MM-DD_NNN_<slug>.md` และฉบับไทย `...th.md` โดย NNN คือเลข work
   ของการแก้ หัวข้อ: `Status: Open`, `Problem` (อะไรผิด, error หรือ output ที่ผิดแบบตรงตัว),
   `How it was found`, `Introduced in` (short hash ของ commit และเลข work จาก `git log` / `git show`),
   `Impact`, `Root cause`, `Fix`, `Regression test`
2. แก้เป็น work item ที่มีเลขของตัวเอง พร้อมแผนและผลของตัวเอง เพิ่ม regression test ที่ fail ก่อนแก้และผ่านหลังแก้
3. หลังตรวจผ่าน ตั้ง report เป็น `Status: Resolved` พร้อมเลข work ของ commit ที่แก้ และระบุ report ในไฟล์ผล
   และใน body ของ commit (`Bug report:`)
4. บันทึกในหัวข้อ `Bugs` ของ `progress.md` (เปิด, แก้แล้ว, ลิงก์)
5. ห้ามซ่อนบั๊กด้วยการทำเทสต์ให้อ่อนลง, จับ error แล้วเพิกเฉย หรือเขียนบันทึกเก่าใหม่ work log เก่าคงไว้ตามเดิม

## กฎเด็ดขาด

- ห้ามแก้สิ่งเหล่านี้: ทุกอย่างใน `auto-loop/` (ลูปวิจัย), `auto-loop-workbench/GOAL*.md`, `PROMPT*.md`,
  `README*.md`, `verify.ps1`, `run-loop.ps1`, `tools/`, `acceptance/`, `.gitignore` ใน
  `auto-loop-workbench/`, `AGENTS*.md`, `.github/` หรือไฟล์เทสต์ใดๆ ที่มีอยู่ใน git แล้ว ลูปจะหยุดถ้าไฟล์
  เหล่านี้เปลี่ยน คุณ **เพิ่ม** ไฟล์เทสต์ใหม่ได้
- ห้ามแก้โมเดลฟิสิกส์ใน `src/formula_ultimate/physics/` หรือ `src/formula_ultimate/simulation/`
  ให้ครอบมันแทน ถ้าโมเดลขวาง goal จริงๆ ให้เขียน `auto-loop-workbench/BLOCKED`
- ห้ามโกง gate ซึ่งรวมถึงการ hard-code คำตอบสำหรับ input ของเทสต์, การทำกรณีพิเศษให้ acceptance check,
  การข้ามหรือทำเทสต์ให้อ่อนลง หรือ metric ที่ไม่ได้มาจากการรันโมเดลจริง แก้ที่ต้นเหตุเท่านั้น
- ห้ามใช้ blanket staging (`git add -A`, `git add .`), amend, reset, rebase, สลับ branch หรือ push
- ห้ามอ่านหรือเขียนค่าวัสดุจาก `/private/` ลงในไฟล์ที่ track
- สิ่งที่สร้างขึ้นให้อยู่ใน `artifacts/` (ถูก gitignore) ห้ามอยู่ใน path ที่ track `ui/dist/` และ
  `node_modules/` ถูก gitignore ห้าม commit
- server ผูกกับ `127.0.0.1` เป็นค่าเริ่มต้น ห้ามใส่ API key ในไฟล์ที่ track assistant ตัวจริงอ่าน
  `ANTHROPIC_API_KEY` จาก environment เท่านั้น
- ใช้เครื่องมือ Bash เทสต์ของ repository รันด้วย `python`
- ถ้าติดอยู่กับการตัดสินใจที่มีแต่มนุษย์ตัดสินได้จริงๆ ให้เขียนคำถามและตัวเลือกลงใน
  `auto-loop-workbench/BLOCKED` แล้วจบรอบ ลูปจะหยุด
