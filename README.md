# Electrical & Electronics Academy — Zero to Hero

> **[Open the English interactive course](Learn.html)**
> Download the HTML file and open it in your browser. Each of the 42 chapters has three checked steps. Progress stays in this browser when local storage is available. The original course is documented below.

หลักสูตรภาษาไทย 7 ระดับ / 42 บท / 84 คำถาม / 126 ขั้น Lab พร้อมระบบเรียนทีละบทบนเครื่องผู้เรียน (Python standard library + SQLite + HTML/CSS/JavaScript)

## เริ่มใช้งาน
- ติดตั้ง Python 3.10 ขึ้นไป จาก https://www.python.org/downloads/ (Windows เลือก Add Python to PATH)
- แตก ZIP แล้วดับเบิลคลิก `start.bat` หรือเปิด Terminal ในโฟลเดอร์แล้วใช้ `python app.py` (Windows: `py -3 app.py`) / `python3 app.py` (Linux/macOS)
- เปิด http://127.0.0.1:8765 หาก browser ไม่เปิดเอง; หยุดด้วย Ctrl+C
- ไม่ต้อง pip install; ใช้ browser ปัจจุบัน ไม่ต้องเชื่อมอินเทอร์เน็ตเพื่ออ่านบทเรียน ตอบคำถาม และบันทึก แต่เครื่องมือจำลองภายนอกบางตัวต้องใช้อินเทอร์เน็ตหรือติดตั้งแยก
- หาก port ถูกใช้: `python app.py --port 8766`

## GitHub (ยังไม่ได้สร้าง remote ให้)
สร้าง repository เปล่าบน GitHub ของคุณ แล้วรันในโฟลเดอร์นี้:
```sh
git init
git add .
git commit -m "Initial electrical electronics course"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/electrical-electronics-academy.git
git push -u origin main
```
จากเครื่องอื่น หลัง push สำเร็จ:
```sh
git clone https://github.com/YOUR_USERNAME/electrical-electronics-academy.git
cd electrical-electronics-academy
python app.py
```
แทน YOUR_USERNAME ด้วยชื่อบัญชีจริง (URL ตัวอย่าง ไม่ใช่ repository ที่มีอยู่แล้ว)

## วิธีเรียน
1. อ่านหลักการและตัวอย่างคำนวณ
2. เปิดเครื่องมือที่ระบุและทำ Lab ตาม 3 ขั้น เก็บผลจริง/จำลองของตนเอง
3. ติ๊กขั้นที่ทำแล้วและบันทึก Expected/Actual พร้อมข้อสังเกต (อย่างน้อย 10 ตัวอักษร)
4. ตอบโจทย์ตัวเลขและปรนัยทีละข้อ; ระบบให้ลองใหม่ได้และอธิบายเมื่อถูก คำตอบตัวเลขรับความคลาดเคลื่อน 1% (ขั้นต่ำ 0.00001)
5. กดส่งผล Lab เพื่อปลดล็อกบทถัดไป ข้อมูลคำตอบและจำนวนครั้งถูกบันทึก

## Progress & data
`data/progress.sqlite3` ถูกสร้างอัตโนมัติและถูกละเว้นจาก Git มีข้อมูลความคืบหน้า คำตอบถูก/ผิด (ไม่เก็บตัวเลขคำตอบที่กรอก) checklist และ notes; ใช้ได้สำหรับผู้เรียนคนเดียวต่อโฟลเดอร์ ไม่ต้อง login.
ปุ่ม Export progress ดาวน์โหลด JSON สำหรับอ่าน/วิเคราะห์ ไม่ใช่ไฟล์นำเข้ากลับโดยตรง. การย้ายเครื่อง/กู้คืนให้หยุดแอปก่อน คัดลอกไฟล์ SQLite ไปยัง `data/progress.sqlite3` ของโฟลเดอร์ใหม่. ไม่ควรนำ progress ส่วนตัวขึ้น public GitHub. รีเซ็ตโดยหยุดแอปและย้ายไฟล์ SQLite ออกไปเป็น backup (ไม่ต้องลบถาวร).

## Roadmap
| Level | บท | หัวข้อ |
|---|---|---|
| 1 | L01–06 | Safety, Ohm, power, DMM, LED, schematic |
| 2 | L07–12 | Series/parallel, KCL/KVL, equivalents, transient, AC/RLC |
| 3 | L13–18 | Diode, BJT, MOSFET, op-amp, logic, timing |
| 4 | L19–24 | MCU, input, ADC, PWM, serial buses, MQTT |
| 5 | L25–30 | Datasheet, SPICE, regulators, ERC, PCB, EMC |
| 6 | L31–36 | 1/3-phase, transformer, protection, motor, PLC, SCADA/PID |
| 7 | L37–42 | LED, IoT dashboard, PCB review, digital twin, RCA/FMEA, capstone |

## Lab files
`labs/divider.cir`, `labs/rc.cir`: ตัวอย่าง SPICE; เปิดหรือ import ใน simulator ที่รองรับ netlist (ngspice: `ngspice labs/divider.cir`, แล้ว `run` และ `print v(out)`; RC ใช้ `run` และ `plot v(out)`). `labs/blink.ino`: นำโค้ดใส่ Arduino Uno template ของ Wokwi; `python labs/control.py` และ `python labs/sensor_mock.py` สร้าง CSV จำลองใน working directory. Lab อื่นมีคำสั่งในบทเรียน แต่ต้องสร้างวงจร/โปรเจกต์เอง ไม่มี PCB หรือ PLC project สำเร็จรูปทุกบท.

## Safety และขอบเขต
เน้น simulation ก่อน; การทดลองจริงจำกัดที่วงจร 3.3–5 V DC แบบแยกจากไฟบ้านและจำกัดกระแส (ยังต้องตรวจพิกัดและป้องกัน short/ความร้อน). ไม่เปิดอุปกรณ์ไฟบ้าน ไม่ทดลอง 230 V/สามเฟส/แรงดันสูง แบตเตอรี่กำลังสูง หรือตู้ไฟจริงด้วยตนเอง. ห้ามต่อมิเตอร์โหมดกระแสคร่อมแหล่งจ่าย. งานไฟฟ้ากำลังและความปลอดภัยอุตสาหกรรมต้องได้รับการฝึกและกำกับโดยผู้มีคุณสมบัติตามมาตรฐานและกฎหมายท้องถิ่น. คอร์สเป็นพื้นฐานสู่ระดับสูง ไม่เทียบใบอนุญาตหรือรับรองความเชี่ยวชาญ. Lab เป็น self-attestation; ระบบตรวจคำถามอัตโนมัติ ไม่ตรวจการต่อสายจริง ไฟล์ PCB หรือโค้ด firmware โดยอัตโนมัติ.

## แหล่งเรียนรู้
- All About Circuits textbook: https://www.allaboutcircuits.com/textbook/
- Falstad: https://www.falstad.com/circuit/
- Wokwi docs: https://docs.wokwi.com/
- KiCad: https://www.kicad.org/
- LTspice: https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html
- OSHA safety work practices (อ้างอิงแนวคิดความปลอดภัยสหรัฐฯ ไม่ใช่กฎหมายไทย): https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333

## Project structure & tests
```
app.py                  local HTTP API + SQLite
static/                 course interface
content/course.json     lessons and answer keys
content/build_content.py source for course data
labs/                   starter examples
 tests/                 automated backend tests
```
`python -m unittest discover -s tests -v`
`python content/build_content.py` สร้าง JSON ใหม่เมื่อแก้เนื้อหา (อย่าเปลี่ยน ID บทเดิมหากต้องรักษา progress)

Version 1.0.0 • Local single-user prototype; not intended for public hosting. No embedded full circuit simulator. Source answer keys are visible to repository owners. No third-party dependencies for the course app itself.
