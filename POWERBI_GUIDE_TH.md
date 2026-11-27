# คู่มือสร้างแดชบอร์ด Power BI 3 หน้าใหม่ (ใช้ไฟล์ data/accident_province_summary.xlsx)

## 0. นำเข้าข้อมูล
1. Power BI Desktop > Get data > Excel workbook > เลือกไฟล์ > ติ๊กทั้ง 3 ชีต > **Transform Data**
2. เปลี่ยนชื่อตาราง: `Province`, `Cause`, `Vehicle`
3. ตาราง `Vehicle` ทำ **Unpivot**: เลือกคอลัมน์ `จังหวัด` > คลิกขวา > Unpivot Other Columns > เปลี่ยนชื่อ Attribute เป็น `ประเภทรถ`, Value เป็น `จำนวนรถ` > Close & Apply
4. Model view: `Province[จังหวัด]` (1) → `Cause[จังหวัด]` (*) และ `Province[จังหวัด]` (1) → `Vehicle[จังหวัด]` (*) ทิศทางกรอง Single
5. สร้าง Measure ในตาราง Province:
   - `Accidents = SUM(Province[จำนวนครั้งเกิดเหตุ])`
   - `Deaths = SUM(Province[ผู้เสียชีวิตรวม])`
   - `Injured = SUM(Province[บาดเจ็บรวม])`
   - `Deaths per 100 accidents = DIVIDE([Deaths],[Accidents])*100`

## หน้า 1: ภาพรวมรายจังหวัด
- Card 3 ใบ: Accidents (19,390), Deaths (2,347), Injured (16,603)
- Clustered bar: แกน `จังหวัด`, ค่า Accidents / Deaths / Injured, ตั้ง Top N = 15 ตาม Accidents (Filters pane > Top N)
- Slicer: `จังหวัด`
- ข้อสังเกตจากข้อมูล: กรุงเทพฯ อุบัติเหตุมากสุด (2,492) แต่เสียชีวิตเพียง 42 ส่วนจันทบุรีเสียชีวิตมากสุด (84)

## หน้า 2: มูลเหตุสันนิษฐาน
- Bar chart: แกน `Cause[มูลเหตุสันนิษฐาน]`, ค่า SUM ของ `Cause[จำนวนครั้งเกิดเหตุ]` และ `Cause[ผู้เสียชีวิตรวม]`, Top N = 10
- Slicer `Province[จังหวัด]` (กรองมาที่ Cause ผ่าน relationship)
- ข้อสังเกต: ขับรถเร็วเกินอัตรากำหนด 68.8% ของอุบัติเหตุ ส่วน "คน/รถ/สัตว์ตัดหน้ากระชั้นชิด" เป็น 6.6% ของอุบัติเหตุ แต่ 12.1% ของผู้เสียชีวิต

## หน้า 3: ประเภทรถ
- Bar chart: แกน `Vehicle[ประเภทรถ]`, ค่า SUM `จำนวนรถ`
- Stacked bar หรือ Matrix: จังหวัด (Top 10) x ประเภทรถ
- Slicer `Province[จังหวัด]`
- ข้อสังเกต: รถปิคอัพบรรทุก 4 ล้อ 10,225 > รถยนต์นั่ง 8,204 > จักรยานยนต์ 4,217

## ข้อควรระวัง
- **อย่าทำกราฟ "ประเภทรถ x มูลเหตุ"** ตารางรถไม่มีคอลัมน์มูลเหตุ ผลคือทุกแท่งเท่ากัน (เหมือนสไลด์เดิมหน้า 2-3) ต้องใช้ข้อมูลดิบถึงทำได้
- คอลัมน์ `รถโดยสารมากกว่า4ล้อ` และ `รถอีแต๋น` เป็น 0 ทั้งหมด ควรเช็กกับข้อมูลดิบว่าข้อมูลหายหรือไม่
- เสร็จแล้ว File > Save as `.pbix` แล้วแคปภาพ 3 หน้าใส่ `dashboard/` ใน repo
