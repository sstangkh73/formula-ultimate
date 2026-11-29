# รายงานปัญหา: การทดสอบ UI ของ ParameterForm ล้มเหลวในการรันครั้งแรกหลังย้าย `node_modules` กลับ

ต้นฉบับภาษาอังกฤษ: `2026-11-29_320_parameterform-test-flaky-first-run.md`

Status: Resolved (Work 320)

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

ยืนยันใน Work 320: `Shell.tsx` รีเซ็ต `draft`, `applied`, `touched`, `seed` และ
`appliedSeed` ใน `useEffect` แบบ passive ที่ผูกกับออบเจ็กต์ `study` commit แรกที่มี
study แสดง `param-mass` ด้วย draft ว่าง ค่าเริ่มต้นมาเมื่อ effect ทำงานเท่านั้น
`waitFor` อาจเห็นช่องกรอกในช่วงนั้น `fireEvent.change` ถัดไปทำให้ React flush effect
ที่ค้าง ซึ่ง `setDraft(defaults)` และ `setTouched(new Set())` เข้าคิวหลังค่า `1e30`
ที่พิมพ์ ค่าจึงกลายเป็น `800` และไม่มี error probe แบบ layout effect แสดงว่าค่า
`param-mass` ที่ commit ครั้งแรกคือ `''` effect นี้ยังรีเซ็ตฟอร์มทุกครั้งที่มีอาร์เรย์
`studies` ใหม่ที่ id เดิม

## การแก้ไข

Work 320: `Shell.tsx` รีเซ็ตสถานะฟอร์มระหว่าง render เมื่อ `study?.study_id` ต่างจาก
`formStudyKey` ที่เก็บไว้ (รูปแบบปรับ state เมื่อ prop เปลี่ยนของ React) และลบ effect
แบบ passive ออก ไม่มี commit ใดแสดง study ที่ draft ว่าง และอาร์เรย์ `studies` ที่
รีเฟรชด้วย id เดิมยังคงค่าที่ผู้ใช้แก้และ error

## การทดสอบ regression

`ui/src/params/ParameterFormReset.test.tsx` (3 เทสต์) กับ `Shell.tsx` เดิมล้มสองเทสต์:
"first commit with a study already shows its defaults" (`expected false to be true`)
และ "a refreshed studies array with the same id keeps edits and errors"
(`expected '800' to be '1e30'`) กับฉบับแก้ผ่านทั้ง 3 ชุดทดสอบทั้งหมดผ่าน 5 จาก 5 รอบ
(`95 passed (95)`) รอบแรกหลังล้าง cache ของ Vite/Vitest และรอบสุดท้ายทันทีหลังย้าย
`ui/node_modules` กลับ
