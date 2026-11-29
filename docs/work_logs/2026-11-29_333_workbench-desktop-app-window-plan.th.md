# แผน Work 333: เปิด workbench เป็นหน้าต่างโปรแกรมบนเดสก์ท็อป

ต้นฉบับภาษาอังกฤษ: `2026-11-29_333_workbench-desktop-app-window-plan.md`

Status: Completed

## วัตถุประสงค์

ให้ผู้ใช้เปิด workbench ได้เหมือนโปรแกรมทั่วไป คือดับเบิลคลิกไอคอนบน Desktop
แล้วหน้าต่างแยกเปิดขึ้น (ไม่มีแถบที่อยู่หรือแท็บ) และเมื่อปิดหน้าต่าง เซิร์ฟเวอร์
หยุดเอง ผู้ใช้เลือกแบบที่ 1 (หน้าต่างแอปของ Edge) แทน pywebview หรือ
Electron/Tauri

## ขอบเขต

- `scripts/run_workbench.ps1` เพิ่ม `-App`:
  - build UI เฉพาะเมื่อไม่มี `ui/dist/index.html` หรือไฟล์นั้นเก่ากว่า
    `ui/src`, `ui/index.html`, `ui/package.json` หรือ `ui/vite.config.ts`
    (ยกเว้นใช้ `-SkipBuild`)
  - หา `msedge.exe` (Program Files, Program Files (x86), PATH) ไม่พบออกด้วย
    exit 6
  - ถ้า `/api/health` ตอบอยู่แล้วบนพอร์ตนั้น ใช้เซิร์ฟเวอร์เดิมและไม่ปิดมัน
  - ไม่เช่นนั้นเริ่มเซิร์ฟเวอร์เบื้องหลัง เก็บ output ใน
    `<DataDir>/logs/server.out.log` / `server.err.log` รอ `/api/health` ไม่เกิน
    60 s ถ้าเซิร์ฟเวอร์ปิดไปหรือไม่ตอบ ออกด้วย exit 7
  - เปิด `msedge --app=http://127.0.0.1:<Port>/` ด้วย profile เฉพาะ
    `<DataDir>/edge-app-profile` รอจนไม่มี process ของ Edge ใช้ profile นั้น
    แล้วหยุด process tree ของเซิร์ฟเวอร์
  - ในโหมด `-App` ข้อความ error แสดงใน popup ด้วย เพราะ shortcut ซ่อน console
- ไฟล์ใหม่ `scripts/install_workbench_shortcut.ps1`: สร้าง
  `Formula Ultimate Workbench.lnk` บน Desktop (หรือ `-Destination`) ที่รัน
  `pwsh -NoProfile -WindowStyle Hidden -File scripts/run_workbench.ps1 -App`
- การทดสอบใน `tests/test_workbench_start_script.py` (ตรวจแบบ static สำหรับ
  `-App`, host, profile, การปิดเซิร์ฟเวอร์) และไฟล์ใหม่
  `tests/test_workbench_shortcut_script.py` (สร้าง shortcut ในโฟลเดอร์ชั่วคราว
  แล้วอ่าน target กลับมาตรวจ)
- `docs/workbench/USER_GUIDE.md` และ `.th.md`: หัวข้อโปรแกรมบนเดสก์ท็อป
  exit code ใหม่ และวิธีให้ key ถึงแอปที่เปิดจาก shortcut

## การตรวจสอบ

- `python -m pytest tests/test_workbench_start_script.py tests/test_workbench_shortcut_script.py tests/test_workbench_handin.py -q`
- รันจริง: เริ่ม `-App` ด้วยพอร์ตทดสอบ ยืนยันว่า `/api/health` ตอบและมี process
  หน้าต่างแอปของ Edge ที่ใช้ profile เฉพาะ ปิด Edge แล้วยืนยันว่า process
  เซิร์ฟเวอร์หายไปและพอร์ตไม่ตอบแล้ว
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gate 1-2)
- `git diff --cached --check`

## เกณฑ์ความสำเร็จ

การทดสอบทั้งหมดผ่าน การรันจริงเปิดและปิดได้เรียบร้อยโดยไม่มีเซิร์ฟเวอร์ค้าง และ
คู่มือบันทึกฟีเจอร์นี้ทั้งสองภาษา

## ความเสี่ยง

- Edge อาจส่งการเปิดต่อให้ process ที่มีอยู่แล้ว profile เฉพาะและการรอตาม
  profile แก้เรื่องนี้
- `python` บน PATH อาจเป็นตัว launcher ที่มี process ลูก การ kill ทั้ง tree
  (`taskkill /T`) แก้เรื่องนี้
- key ที่ตั้งไว้เฉพาะใน terminal จะไม่ถึงแอปที่เปิดจาก shortcut

## สิ่งที่ไม่ทำ

ไม่ใช้ pywebview, Electron, Tauri หรือแพ็กเป็น .exe ไม่แก้โค้ด UI ไม่แก้
เซิร์ฟเวอร์ แบบจำลองฟิสิกส์ หรือแบบจำลองการจำลอง
