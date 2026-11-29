# รายงานปัญหา: การทดสอบ UI ของ ParameterForm ล้มเหลวในการรันครั้งแรกหลังย้าย `node_modules` กลับ

ต้นฉบับภาษาอังกฤษ: `2026-11-29_320_parameterform-test-flaky-first-run.md`

Status: Open

## ปัญหา

`ui/src/params/ParameterForm.test.tsx` > "renders units, validates drafts,
cancels, applies, and resets on study switch" บางครั้งล้มเหลวด้วย:

```
TestingLibraryElementError: Unable to find an element by: [data-testid="param-error-mass"]
 ❯ src/params/ParameterForm.test.tsx:20:19
```

บรรทัด 20 รันทันทีหลัง `fireEvent.change(input, '1e30')` และ
`fireEvent.blur(input)` แปลว่าข้อความ error ของค่าที่เกินขอบเขตยังไม่ถูกแสดง
ในขณะนั้น ผล: `Tests 1 failed | 91 passed (92)`

## พบได้อย่างไร

การตรวจสอบของ Work 319: การรัน `npm --prefix ui run test` ครั้งแรกหลังย้าย
`artifacts/ui-node_modules-parked` กลับไปเป็น `ui/node_modules` ทำให้การทดสอบนี้
ล้มเหลว (ผลอยู่ใน `artifacts/w319_vitest3.txt` ซึ่งถูก gitignore) การรันซ้ำสามครั้ง
ทันทีหลังจากนั้นผ่าน `92 passed (92)` Work 315 บันทึกความล้มเหลวหนึ่งครั้งที่ไม่ทราบชื่อ
ในสถานการณ์เดียวกัน (`1 failed | 44 passed` ทันทีหลังย้าย `ui/node_modules` กลับ)
นี่เป็นครั้งที่สอง

## เกิดขึ้นใน

การทดสอบถูกเพิ่มใน `2bcbdf6` (Work 314) ความล้มเหลวไม่ได้ขึ้นกับการเปลี่ยนแปลง sweep
ของ Work 319: เคยเกิดใน Work 315 ก่อนที่แผง sweep จะมีอยู่

## ผลกระทบ

Gate 4 (`npm --prefix ui run test`) อาจล้มเหลวแบบสุ่ม ซึ่งจะขวาง commit หรือทำให้
verify ของ runner ล้มเหลวโดยไม่มีข้อบกพร่องในโค้ด ยังไม่พบพฤติกรรมที่ผู้ใช้เห็นว่าผิด

## สาเหตุหลัก

ยังไม่ยืนยัน สมมติฐาน: เมื่อ cache การแปลงของ Vite/Vitest ยังเย็น ไฟล์ทดสอบแรกรันช้า
และการอัปเดต state จากการโหลด study ของ `App` (`setStudies` แล้ว effect ของ Shell
ที่รีเซ็ต `draft` และ `touched` เมื่อ `study` เปลี่ยน) มาถึงหลังจาก `waitFor` เห็น
`param-mass` แล้ว แต่ก่อนหรือหลัง change/blur แบบ synchronous ทำให้ `touched` ถูกล้าง
และ error ยังถูกซ่อน วิธีตรวจ: ทำซ้ำโดยล้าง cache (`ui/node_modules/.vite` / cache ของ
Vitest) แล้วบันทึกลำดับการ render

## การแก้ไข

วางแผนเป็น Work 320 ไฟล์ทดสอบถูกป้องกัน การแก้จึงต้องอยู่ในโค้ด UI (เช่น ไม่รีเซ็ต
`touched` เมื่อ study ไม่ได้เปลี่ยนจริง หรือให้ effect การรีเซ็ตผูกกับ `study_id`)
พร้อมการทดสอบ regression ใหม่ที่บังคับให้การรีเซ็ตมาช้า

## การทดสอบ regression

จะเพิ่มใน Work 320 เป็นไฟล์ทดสอบใหม่
