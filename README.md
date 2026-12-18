# Orbit Coins

<p align="center">
  <img src="images/alien.png" height="72" alt="ยานเอเลี่ยน">
  <img src="images/coins.png" height="48" alt="เหรียญทอง">
  <img src="images/bonus_coin.png" height="48" alt="เหรียญโบนัส">
  <img src="images/rainbow_coin.png" height="48" alt="เหรียญสายรุ้ง">
  <img src="images/fake_coin.png" height="48" alt="เหรียญปลอม">
</p>
<p align="center">
  <a href="https://www.python.org/"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/python/python-original.svg" height="56" alt="Python"></a>
  &nbsp;&nbsp;&nbsp;
  <a href="https://www.pygame.org/"><img src="https://www.pygame.org/docs/_static/pygame_logo.png" height="56" alt="pygame"></a>
</p>

เกมอาร์เคดอวกาศที่เขียนด้วย Python และ Pygame Zero บังคับยานรับเหรียญทองทำคอมโบ หลบเหรียญปลอม และพายานลอดคลื่นดาวตก

## สารบัญ

- [ตัวอย่างเกม](#ตัวอย่างเกม)
- [เปิดเกม](#เปิดเกม)
- [วิธีเล่น](#วิธีเล่น)
  - [ปุ่มควบคุม](#ปุ่มควบคุม)
  - [เหรียญและชีวิต](#เหรียญและชีวิต)
  - [คอมโบและคะแนน](#คอมโบและคะแนน)
  - [คะแนนพิเศษ](#คะแนนพิเศษ)
  - [การได้ชีวิตคืน](#การได้ชีวิตคืน)
  - [เลเวล](#เลเวล)
- [เหตุการณ์พิเศษ](#เหตุการณ์พิเศษ)
- [ภาพในเกม](#ภาพในเกม)
- [หน้าจอและสถิติ](#หน้าจอและสถิติ)
  - [สถานะของหน้าจอ](#สถานะของหน้าจอ)
  - [ค่าที่ผู้เล่นเห็น](#ค่าที่ผู้เล่นเห็น)
- [โครงสร้างโค้ด](#โครงสร้างโค้ด)
  - [กติกาและการเคลื่อนที่](#กติกาและการเคลื่อนที่)
  - [ภาพและเอฟเฟกต์](#ภาพและเอฟเฟกต์)
  - [หน้าจอและงานสนับสนุน](#หน้าจอและงานสนับสนุน)
  - [ตรวจโค้ด](#ตรวจโค้ด)

## ตัวอย่างเกม

<p align="center">
  <img src="docs/screenshots/gameplay.gif" width="512" alt="ตัวอย่างการเล่น Orbit Coins ช่วงเก็บเหรียญ Frenzy และ Comet Sweep">
</p>

## เปิดเกม

ใช้ **Python 3.13** ถ้ายังไม่มี ให้ดาวน์โหลดจาก [python.org](https://www.python.org/downloads/) หรือใช้ `winget install Python.Python.3.13` บน Windows

เปิด PowerShell ในโฟลเดอร์เกม แล้วรัน

```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 my_game.py
```

บน Windows ใช้ `py --list` เช็กรุ่นที่ติดตั้ง ส่วน macOS และ Linux ใช้ `python3.13` แทน `py -3.13` ในคำสั่งด้านบน

เกมเลือกความละเอียดการวาดตามขนาดจอ หากต้องการกำหนดเอง ให้ตั้ง `$env:ORBIT_RENDER_SCALE = '2'` ก่อนเปิดเกมใน PowerShell เลือกได้ตั้งแต่ `1` ถึง `3`

[กลับไปสารบัญ](#สารบัญ)

## วิธีเล่น

ทำคะแนนให้ได้มากที่สุดก่อนชีวิตหมด เริ่มด้วย 5 ชีวิต

### ปุ่มควบคุม

| ปุ่ม | การควบคุม |
| --- | --- |
| `←` `→` หรือ `A` `D` | เลื่อนยาน |
| `Esc` | พักหรือเล่นต่อ กลับเมนูจากหน้าสรุป |
| `M` | เปิดหรือปิดเสียง |
| `F11` หรือ `Alt` + `Enter` | สลับเต็มจอ ในโหมดหน้าต่างลากขอบเพื่อปรับขนาดได้ |
| `↑` `↓` หรือ `Tab` | เลื่อนเลือกปุ่มในเมนู |
| `Enter` `Space` หรือคลิกซ้าย | กดปุ่มในเมนู |

### เหรียญและชีวิต

| สิ่งที่ตกลงมา | เมื่อรับได้ | เมื่อปล่อยตกพื้น |
| --- | --- | --- |
| <img src="images/coins.png" width="24" alt=""> **เหรียญทอง** | +1 คะแนน | เสีย 1 ชีวิตและตัวคูณลดลง 1 ขั้น |
| <img src="images/fake_coin.png" width="24" alt=""> **เหรียญปลอม** | −1 คะแนนและเสียคอมโบทั้งหมด | ไม่มีผล |
| <img src="images/bonus_coin.png" width="24" alt=""> **เหรียญโบนัส** | +3 คะแนน เริ่มที่เลเวล 4 | ไม่มีผล |
| <img src="images/rainbow_coin.png" width="24" alt=""> **เหรียญสายรุ้ง** | +10 คะแนนและเริ่ม Frenzy มีตั้งแต่เลเวล 7 | ไม่มีผล |

คะแนนที่ได้ในตารางเป็นคะแนนก่อนคูณ ส่วนโทษจากเหรียญปลอมเสียครั้งละ 1 คะแนน

### คอมโบและคะแนน

เหรียญทอง โบนัส และสายรุ้งนับรวมในคอมโบ

| รับติดต่อกัน | 0–2 | 3–5 | 6–9 | 10–14 | 15 ขึ้นไป |
| --- | ---: | ---: | ---: | ---: | ---: |
| ตัวคูณ | ×1 | ×2 | ×3 | ×4 | ×5 |

### คะแนนพิเศษ

- **Perfect** รับเหรียญทองตรงกลางยาน ได้คะแนนพื้นฐานของเหรียญนั้น 2 คะแนน
- **Close Call** รับเหรียญทองขณะมีเหรียญปลอมอยู่เหนือยานในระยะประชิด ได้เพิ่ม 3 คะแนน

**คะแนนเหรียญทอง** = (คะแนนพื้นฐาน 1 หรือ 2 + แต้ม Close Call ถ้ามี) × ตัวคูณคอมโบ × ตัวคูณช่วงพิเศษ

ถ้า Frenzy กับ Decoy Storm เกิดพร้อมกัน เกมใช้ตัวคูณช่วงพิเศษ ×3

### การได้ชีวิตคืน

ได้ชีวิตคืน 1 ดวงเมื่อขึ้นเลเวลหรือรับเหรียญติดกันครบทุก 10 เหรียญ ชีวิตมีได้สูงสุด 5 ดวง การพลาดเหรียญทองหรือชนเหรียญปลอมจะเริ่มนับใหม่

### เลเวล

นับเฉพาะเหรียญทอง เลเวล 2 ใช้ 6 เหรียญ หลังจากนั้นแต่ละเลเวลต้องเก็บเพิ่มจากครั้งก่อนอีก 1 เหรียญ แรงโน้มถ่วงพื้นฐานเพิ่มขึ้นจนถึงเลเวล 15

| เลเวล | เหรียญทองสะสม | สิ่งที่เปลี่ยน |
| ---: | ---: | --- |
| 1 | 0 | มีเหรียญปลอม 1 เหรียญ |
| 2 | 6 | เหรียญตกเร็วขึ้น |
| 3 | 13 | เหรียญปลอมเพิ่มเป็น 2 เหรียญ |
| 4 | 21 | เริ่มมีเหรียญโบนัส |
| 5 | 30 | Bonus Rush ครั้งแรก |
| 6 | 40 | เหรียญปลอมเพิ่มเป็น 3 เหรียญ เริ่มมี Decoy Storm และ Comet Sweep |
| 7 | 51 | เหรียญปลอมเพิ่มเป็น 4 เหรียญ เริ่มมีเหรียญสายรุ้ง |

## เหตุการณ์พิเศษ

| เหตุการณ์ | ลักษณะ | ระยะเวลา | โบนัสพื้นฐานเมื่อรอด |
| --- | --- | --- | ---: |
| <img src="docs/icons/decoy-storm.png" width="30" alt=""> **[Decoy Storm](docs/screenshots/storm.png)** | เหรียญปลอมตกถี่และเร็วขึ้น คะแนนจากการรับเหรียญ ×3 | 6 วินาที | 15 คะแนน |
| <img src="docs/icons/comet-sweep.png" width="30" alt=""> **[Comet Sweep](docs/screenshots/sweep.png)** | ดาวตกสีแดงมี × และหางสีส้ม กวาดลงมาเป็นแถว ให้มองช่องว่างระหว่างดาวตก | 6.5 วินาที | 25 คะแนน |
| <img src="docs/icons/bonus-rush.png" width="30" alt=""> **[Bonus Rush](docs/screenshots/rush.png)** | ทุก 5 เลเวล เหรียญตกช้าลง เหรียญปลอมลดเหลือ 1 เหรียญ และโบนัสออกถี่ขึ้น พลาดเหรียญทองได้ฟรีแต่ตัวคูณลดลง | ตลอดเลเวล | — |
| <img src="docs/icons/frenzy.png" width="30" alt=""> **[Frenzy](docs/screenshots/frenzy.png)** | รับเหรียญสายรุ้งแล้วคะแนนจากการรับเหรียญ ×2 ตัวเลขคะแนนขึ้นสีรุ้ง | 5 วินาที | — |

Decoy Storm และ Comet Sweep สลับกันตั้งแต่เลเวล 6 นอกช่วง Bonus Rush เกมจะขึ้นคำเตือนก่อนเริ่ม และให้โบนัสเมื่อหลบเหรียญปลอมหรือดาวตกของเหตุการณ์นั้นได้ครบช่วง ตัวเลขโบนัสในตารางเป็นคะแนนก่อนคูณด้วยคอมโบและ Frenzy ที่ยังทำงานอยู่

[กลับไปสารบัญ](#สารบัญ)

## ภาพในเกม

| เมนูหลัก | เล่นและสะสมคอมโบ |
| --- | --- |
| ![เมนูหลัก Orbit Coins](docs/screenshots/menu.png) | ![เก็บเหรียญและสะสมคอมโบ](docs/screenshots/play.png) |

| Comet Sweep | Frenzy |
| --- | --- |
| ![คลื่นดาวตกสีแดงและเหรียญทอง](docs/screenshots/sweep.png) | ![คะแนนสีรุ้งระหว่าง Frenzy](docs/screenshots/frenzy.png) |

| พักเกม | สรุปผล |
| --- | --- |
| ![หน้าพักเกม](docs/screenshots/pause.png) | ![คะแนนและสถิติหลังจบรอบ](docs/screenshots/results.png) |

[ภาพ Bonus Rush](docs/screenshots/rush.png) · [ภาพคำเตือน](docs/screenshots/warning.png) · [ภาพ Decoy Storm](docs/screenshots/storm.png) · [ภาพทั้งหมด](docs/screenshots/)

## หน้าจอและสถิติ

### สถานะของหน้าจอ

| หน้าจอ | การใช้งาน |
| --- | --- |
| `HOME` | เลือก Play เพื่อเริ่มรอบ หรือ Quit เพื่อออก |
| `PLAYING` | เก็บเหรียญจนชีวิตหมด กด `Esc` เพื่อพัก |
| `PAUSED` | Resume เล่นต่อ หรือ Main menu เพื่อกลับหน้าแรก |
| `RESULTS` | ดูสถิติหลังจบรอบ เลือก Play again หรือ Main menu |

### ค่าที่ผู้เล่นเห็น

| ค่า | ความหมาย |
| --- | --- |
| Score / Best score | คะแนนรอบปัจจุบันและคะแนนสูงสุด คะแนนรอบปัจจุบันติดลบได้ |
| Lives / Level / Combo | ชีวิตที่เหลือ เลเวล และตัวคูณคอมโบปัจจุบัน |
| <img src="images/result_gold.png" width="22" alt=""> Gold | จำนวนเหรียญทองที่รับในรอบนี้ |
| <img src="images/result_perfect.png" width="22" alt=""> Perfect | จำนวนครั้งที่รับเหรียญทองตรงกลางยาน |
| <img src="images/result_combo.png" width="22" alt=""> Best combo | จำนวนเหรียญที่รับติดกันสูงสุดในรอบนี้ |

เกมบันทึกคะแนนสูงสุดเมื่อจบรอบลง `best_score.json` ลบไฟล์นี้ได้เมื่อต้องการเริ่มนับใหม่

[กลับไปสารบัญ](#สารบัญ)

## โครงสร้างโค้ด

| ส่วน | หน้าที่ |
| --- | --- |
| [`my_game.py`](my_game.py) | เปิดหน้าต่างเกมและรับอินพุต |
| [`orbit_coins/core/`](orbit_coins/core/) | กติกา คะแนน การเคลื่อนที่ และเหตุการณ์ |
| [`orbit_coins/graphics/`](orbit_coins/graphics/) | ภาพ แอนิเมชัน ไอคอน และเอฟเฟกต์ |
| [`orbit_coins/screens/`](orbit_coins/screens/) | เมนู พักเกม และสรุปผล |
| [`orbit_coins/services/`](orbit_coins/services/) | เสียง หน้าต่าง ฟอนต์ และบันทึกสถิติ |

### กติกาและการเคลื่อนที่

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`config.py`](orbit_coins/config.py) | ขนาดสนาม ขอบพื้น และตำแหน่งเลน |
| [`game.py`](orbit_coins/core/game.py) | การชน การให้คะแนน ชีวิต และลำดับการเล่นหนึ่งรอบ |
| [`levels.py`](orbit_coins/core/levels.py) | เกณฑ์เลเวล แรงโน้มถ่วง และจำนวนเหรียญปลอม |
| [`player.py`](orbit_coins/core/player.py) | ความเร็วและการเบรกของยาน |
| [`coin.py`](orbit_coins/core/coin.py) | จังหวะปล่อยและเส้นทางของเหรียญ |
| [`falling.py`](orbit_coins/core/falling.py) | เลือกเลนและเวลาปล่อยเหรียญปกติ |
| [`combo.py`](orbit_coins/core/combo.py) | เกณฑ์ตัวคูณและสถิติคอมโบ |
| [`round_state.py`](orbit_coins/core/round_state.py) | คะแนน ชีวิต สถิติ และตัวจับเวลา |
| [`events.py`](orbit_coins/core/events.py) | ข้อมูลเหตุการณ์ที่ใช้แสดงผล |
| [`hazards.py`](orbit_coins/core/hazards.py) | ลำดับช่วงพัก คำเตือน และเหตุการณ์ |
| [`spawner.py`](orbit_coins/core/spawner.py) | ปล่อยเหรียญปลอมและจัดแถวดาวตก |

### ภาพและเอฟเฟกต์

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`playfield.py`](orbit_coins/graphics/playfield.py) · [`sky.py`](orbit_coins/graphics/sky.py) | ประกอบเฟรมเกมและเปลี่ยนบรรยากาศตามเลเวล |
| [`ship.py`](orbit_coins/graphics/ship.py) · [`thruster.py`](orbit_coins/graphics/thruster.py) · [`alien_face.py`](orbit_coins/graphics/alien_face.py) · [`ship_breakup.py`](orbit_coins/graphics/ship_breakup.py) | ยาน เปลวเครื่องยนต์ สีหน้า และแอนิเมชันก่อนขึ้นหน้าสรุป |
| [`drops.py`](orbit_coins/graphics/drops.py) · [`art.py`](orbit_coins/graphics/art.py) | สไปรต์เหรียญ ดาวตก หางไฟ และแสงรอบวัตถุ |
| [`feedback.py`](orbit_coins/graphics/feedback.py) · [`frenzy_effects.py`](orbit_coins/graphics/frenzy_effects.py) | ข้อความคะแนน เอฟเฟกต์กระทบ และแสงสีรุ้ง |
| [`hazard_overlay.py`](orbit_coins/graphics/hazard_overlay.py) · [`event_icons.py`](orbit_coins/graphics/event_icons.py) | คำเตือน แถบเวลา และไอคอนเหตุการณ์ |
| [`hud.py`](orbit_coins/graphics/hud.py) · [`widgets.py`](orbit_coins/graphics/widgets.py) | แถบคะแนน ปุ่ม และชิ้นส่วนหน้าจอ |
| [`canvas.py`](orbit_coins/graphics/canvas.py) · [`shapes.py`](orbit_coins/graphics/shapes.py) · [`surfaces.py`](orbit_coins/graphics/surfaces.py) | พิกัดวาด รูปทรง และการปรับขนาดภาพ |
| [`palette.py`](orbit_coins/graphics/palette.py) · [`easing.py`](orbit_coins/graphics/easing.py) | สีและจังหวะการเคลื่อนไหวที่ใช้ร่วมกัน |

### หน้าจอและงานสนับสนุน

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`session.py`](orbit_coins/screens/session.py) · [`menu.py`](orbit_coins/screens/menu.py) · [`results.py`](orbit_coins/screens/results.py) | สลับหน้าจอ วาดเมนู และแสดงผลหลังจบรอบ |
| [`display.py`](orbit_coins/services/display.py) · [`window.py`](orbit_coins/services/window.py) | เลือกความละเอียด สลับเต็มจอ และแปลงพิกัดเมาส์ |
| [`audio.py`](orbit_coins/services/audio.py) · [`records.py`](orbit_coins/services/records.py) · [`typography.py`](orbit_coins/services/typography.py) | เสียง คะแนนสูงสุด และฟอนต์ |
| [`requirements.txt`](requirements.txt) · [`pyproject.toml`](pyproject.toml) · [`.gitignore`](.gitignore) | ไลบรารี การตั้งค่าเครื่องมือตรวจโค้ด และไฟล์ที่ Git ข้าม |

ไฟล์ประกอบอยู่ใน [`images/`](images/), [`sounds/`](sounds/), [`fonts/`](fonts/) และ [`docs/`](docs/) ฟอนต์ Barlow ใช้สัญญาอนุญาต OFL

### ตรวจโค้ด

```powershell
py -3.13 -m pip install ruff pylint
ruff check .
pylint my_game.py orbit_coins
```

[กลับไปสารบัญ](#สารบัญ)

---

<p align="center">โปรเจกต์นี้พัฒนาโดยมีผู้ช่วย AI สองตัว</p>

<table align="center">
  <tr>
    <td align="center" width="200">
      <a href="https://openai.com/codex/"><img src="https://github.com/openai.png" height="56" alt="โลโก้ OpenAI"></a><br>
      <b>Codex (ChatGPT)</b><br>
      <sub>Sol 6.2</sub>
    </td>
    <td align="center" width="200">
      <a href="https://claude.com/claude-code"><img src="https://cdn.jsdelivr.net/npm/@lobehub/icons-static-svg@latest/icons/claude-color.svg" height="56" alt="โลโก้ Claude"></a><br>
      <b>Claude Code</b><br>
      <sub>Sonnet 5.5</sub>
    </td>
  </tr>
</table>
