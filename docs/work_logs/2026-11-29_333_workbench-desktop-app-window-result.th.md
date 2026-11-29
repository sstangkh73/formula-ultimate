# ผล Work 333: เปิด workbench เป็นหน้าต่างโปรแกรมบนเดสก์ท็อป

ต้นฉบับภาษาอังกฤษ: `2026-11-29_333_workbench-desktop-app-window-result.md`

แผน: `2026-11-29_333_workbench-desktop-app-window-plan.md`

Status: Completed

งานนี้ทำใน owner session (loop จบไปแล้วเพราะบรรลุเป้าหมาย) Claude เขียนโค้ด

## ไฟล์ที่เปลี่ยน

- `scripts/run_workbench.ps1`: เพิ่ม `-App` (หน้าต่างแอปของ Edge, เซิร์ฟเวอร์
  เบื้องหลัง, รอ health, build ใหม่เฉพาะเมื่อซอร์สเปลี่ยน, ใช้เซิร์ฟเวอร์ที่รันอยู่ซ้ำ,
  หยุด process tree ของเซิร์ฟเวอร์เมื่อปิดหน้าต่าง, error เป็น popup, exit code 6
  และ 7) ทางที่ไม่ใช้ App ไม่เปลี่ยน นอกจากส่ง static directory ผ่าน `$StaticDir`
- `scripts/install_workbench_shortcut.ps1` (ใหม่): สร้าง
  `Formula Ultimate Workbench.lnk` (ค่าเริ่มต้นคือ Desktop) ที่รัน
  `pwsh -NoProfile -WindowStyle Hidden -File scripts/run_workbench.ps1 -App -Port <Port>`
- `tests/test_workbench_start_script.py`: การทดสอบ static ใหม่ 3 ข้อสำหรับ `-App`
- `tests/test_workbench_shortcut_script.py` (ใหม่): 5 ข้อ รวมข้อที่สร้าง shortcut
  จริงในโฟลเดอร์ชั่วคราวแล้วอ่านกลับมาตรวจ
- `docs/workbench/USER_GUIDE.md` และ `.th.md`: หัวข้อโปรแกรมบนเดสก์ท็อป
- แผนและผลนี้ ทั้งภาษาอังกฤษและไทย

## การตัดสินใจ

- ใช้ profile ของ Edge เฉพาะใน `<DataDir>/edge-app-profile` เพื่อไม่ให้หน้าต่าง
  ไปรวมกับ Edge ปกติของผู้ใช้ และให้สคริปต์รู้ว่าหน้าต่างปิดแล้ว โดยรอจนไม่มี
  `msedge.exe` ใช้ profile นั้น
- `taskkill /T /F` หยุดทั้ง tree ของเซิร์ฟเวอร์ เผื่อ `python` เป็น launcher
- API key: shortcut มองไม่เห็น key ที่ตั้งด้วย `$env:` ใน terminal คู่มือจึงบอกวิธี
  ตั้งเป็นตัวแปรสภาพแวดล้อมของผู้ใช้ สคริปต์ไม่เขียนอะไรที่เกี่ยวกับ key

## การตรวจสอบ

- `python -m pytest tests/test_workbench_start_script.py tests/test_workbench_shortcut_script.py auto-loop-workbench/acceptance/test_workbench_handin.py -q`
  -> `19 passed` (รอบแรกล้มเหลว 1 ข้อในการทดสอบ shortcut ใหม่: คำสั่งอ่านกลับส่ง
  path ผ่าน `$args` ซึ่ง `-Command` ไม่ได้ตั้งให้ แก้โดยใส่ path ที่ quote แล้วลงใน
  คำสั่ง)
- รันจริง: `run_workbench.ps1 -App -Port 8799 -DataDir <scratchpad>/appdata333`
  -> `/api/health` ตอบหลัง 1 s มี process ของ Edge ที่มี
  `--app=http://127.0.0.1:8799/` และ profile เฉพาะ ชื่อหน้าต่างคือ
  `Formula Ultimate Workbench` หลัง `CloseMainWindow()`: process ของ Edge ที่ใช้
  profile นั้น 0 ตัว process เซิร์ฟเวอร์ 0 ตัว ตัวรันสคริปต์ออกแล้ว และพอร์ตไม่ตอบแล้ว
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  -> รอบแรก Gate 2 ล้มเหลว: `Missing Thai companion for .pytest_cache\README.md`
  ซึ่งเป็นโฟลเดอร์ cache ที่การรัน pytest ข้างบนสร้างขึ้น ลบ cache แล้วรันใหม่ผ่าน:
  `Ran 1315 tests`, `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)`, exit 0

## ข้อจำกัด

- ยังไม่มีคนดับเบิลคลิก shortcut จริงบน Desktop เนื้อหาของ shortcut ตรวจโดยการ
  ทดสอบ และทาง `-App` ตรวจโดยการรันจริงข้างบน
- ยังไม่ได้ทดสอบกรณีใช้เซิร์ฟเวอร์ที่รันอยู่ซ้ำ และ exit 6 (ไม่มี Edge)
- ใช้ได้เฉพาะ Windows กับ Edge แพลตฟอร์มอื่นใช้โหมดปกติกับเบราว์เซอร์ใดก็ได้

## งานต่อ

- ไม่มีที่จำเป็น ทางเลือก: ไฟล์ไอคอนของตัวเองแทนไอคอน Edge
