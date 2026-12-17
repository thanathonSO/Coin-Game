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

เกมเก็บเหรียญในอวกาศ เขียนด้วย Python และ Pygame Zero ผู้เล่นบังคับยานเอเลี่ยนไปทางซ้ายและขวาเพื่อรับเหรียญทองที่ตกลงมา พร้อมกับหลบเหรียญปลอมสีแดง ยิ่งรับได้ต่อเนื่อง คะแนนก็ยิ่งคูณสูงขึ้น และเกมจะยากขึ้นตามเลเวล

## สารบัญ

- [ตัวอย่างเกม](#ตัวอย่างเกม)
- [การติดตั้งและเปิดเกม](#การติดตั้งและเปิดเกม)
- [ปุ่มควบคุม](#ปุ่มควบคุม)
- [กติกา](#กติกา)
  - [เป้าหมาย](#เป้าหมาย)
  - [ของที่ตกลงมา](#ของที่ตกลงมา)
  - [คอมโบและตัวคูณ](#คอมโบและตัวคูณ)
  - [คะแนนพิเศษ](#คะแนนพิเศษ)
  - [การได้ชีวิตคืน](#การได้ชีวิตคืน)
  - [เลเวล](#เลเวล)
  - [เหตุการณ์พิเศษ](#เหตุการณ์พิเศษ)
- [ค่าสถานะของเกม](#ค่าสถานะของเกม)
  - [ค่าที่ผู้เล่นเห็น](#ค่าที่ผู้เล่นเห็น)
  - [สถานะของหน้าจอ](#สถานะของหน้าจอ)
- [โครงสร้างไฟล์](#โครงสร้างไฟล์)
  - [ไฟล์หลักของโปรเจกต์](#ไฟล์หลักของโปรเจกต์)
  - [orbit_coins/core/ กติกาของเกม (ไม่มีการวาดภาพ)](#orbit_coinscore-กติกาของเกม-ไม่มีการวาดภาพ)
  - [orbit_coins/graphics/ การวาดภาพ](#orbit_coinsgraphics-การวาดภาพ)
  - [orbit_coins/screens/ หน้าจอต่าง ๆ](#orbit_coinsscreens-หน้าจอต่าง-ๆ)
  - [orbit_coins/services/ งานสนับสนุน](#orbit_coinsservices-งานสนับสนุน)
  - [ไฟล์ประกอบ](#ไฟล์ประกอบ)
- [สำหรับผู้ที่จะแก้โค้ด](#สำหรับผู้ที่จะแก้โค้ด)

## ตัวอย่างเกม

<p align="center">
  <img src="docs/screenshots/gameplay.gif" width="480" alt="ภาพเคลื่อนไหวขณะเล่น">
</p>

คุณคือนักบินเอเลี่ยนที่ออกเก็บเหรียญทองในวงโคจร ช่วงแรกมีเหรียญตกให้รับสบาย ๆ พอเลเวลสูงขึ้น เหรียญจะตกเร็วขึ้น เหรียญปลอมจะมากขึ้น และจะมีพายุกับฝนดาวหางเข้ามาเป็นระยะ

<table>
  <tr>
    <td align="center" width="50%"><img src="docs/screenshots/menu.png" alt="หน้าแรก"><br><sub>หน้าแรก</sub></td>
    <td align="center" width="50%"><img src="docs/screenshots/play.png" alt="เก็บเหรียญและสะสมคอมโบ"><br><sub>เก็บเหรียญและสะสมคอมโบ</sub></td>
  </tr>
  <tr>
    <td align="center" width="50%"><img src="docs/screenshots/rush.png" alt="Bonus Rush พลาดได้ไม่เสียชีวิต"><br><sub>Bonus Rush พลาดได้ไม่เสียชีวิต</sub></td>
    <td align="center" width="50%"><img src="docs/screenshots/warning.png" alt="คำเตือนก่อนเกิดเหตุการณ์พิเศษ"><br><sub>คำเตือนก่อนเกิดเหตุการณ์พิเศษ</sub></td>
  </tr>
  <tr>
    <td align="center" width="50%"><img src="docs/screenshots/storm.png" alt="Decoy Storm เหรียญปลอมตกถี่"><br><sub>Decoy Storm เหรียญปลอมตกถี่</sub></td>
    <td align="center" width="50%"><img src="docs/screenshots/sweep.png" alt="Comet Sweep ลอดช่องว่างให้ทัน"><br><sub>Comet Sweep ลอดช่องว่างให้ทัน</sub></td>
  </tr>
  <tr>
    <td align="center" width="50%"><img src="docs/screenshots/pause.png" alt="พักเกม"><br><sub>พักเกม</sub></td>
    <td align="center" width="50%"><img src="docs/screenshots/results.png" alt="สรุปผลหลังจบรอบ"><br><sub>สรุปผลหลังจบรอบ</sub></td>
  </tr>
</table>

[กลับไปสารบัญ](#สารบัญ)

## การติดตั้งและเปิดเกม

ต้องใช้ **Python 3.13** เพราะ `pygame==2.6.1` ยังติดตั้งบน Python 3.14 ไม่ได้

เช็กเวอร์ชันที่มีในเครื่อง (Windows)

```
py --list
```

ถ้าไม่มี 3.13 ในรายการ (เช่น มีแค่ 3.14) ให้ติดตั้งเพิ่มด้วยคำสั่งนี้ หรือดาวน์โหลดจาก [python.org](https://www.python.org/downloads/) ไม่ต้องลบ 3.14 ออก สองเวอร์ชันอยู่ด้วยกันได้

```
winget install Python.Python.3.13
```

จากนั้นติดตั้งไลบรารีและเปิดเกม

```
py -3.13 -m pip install -r requirements.txt
py -3.13 my_game.py
```

บน macOS หรือ Linux ให้ใช้ `python3.13` แทน `py -3.13`

[กลับไปสารบัญ](#สารบัญ)

## ปุ่มควบคุม

| ปุ่ม | ใช้ทำอะไร |
|---|---|
| `←` `→` หรือ `A` `D` | เลื่อนยาน |
| `Esc` | พักเกม กดอีกครั้งเพื่อเล่นต่อ (ที่หน้าแรกคือออกจากเกม) |
| `M` | ปิดหรือเปิดเสียง |
| `↑` `↓` หรือ `Tab` | เลื่อนเลือกปุ่มในเมนู |
| `Enter` หรือ `Space` | ยืนยันปุ่มที่เลือก |
| คลิกซ้าย | กดปุ่มในเมนู |

[กลับไปสารบัญ](#สารบัญ)

## กติกา

### เป้าหมาย

ทำคะแนนให้ได้มากที่สุดก่อนชีวิตหมด เริ่มเกมด้วยชีวิต 5 ดวง ซึ่งเป็นจำนวนสูงสุดด้วย

### ของที่ตกลงมา

| สิ่งของ | เมื่อรับได้ | เมื่อปล่อยตกพื้น |
|---|---|---|
| <img src="images/coins.png" height="24" alt=""> เหรียญทอง | ได้ 1 คะแนน | เสียชีวิต 1 ดวง และตัวคูณลดลง 1 ขั้น |
| <img src="images/fake_coin.png" height="24" alt=""> เหรียญปลอมสีแดง | เสีย 1 คะแนน และคอมโบหายทั้งหมด | ไม่มีผล |
| <img src="images/bonus_coin.png" height="24" alt=""> เหรียญโบนัส (ตั้งแต่เลเวล 4) | ได้ 3 คะแนน | ไม่มีผล |
| <img src="images/rainbow_coin.png" height="24" alt=""> เหรียญสายรุ้ง (ตั้งแต่เลเวล 7) | ได้ 10 คะแนน และเข้าสู่ช่วง [Frenzy](#คะแนนพิเศษ) | ไม่มีผล |

คะแนนในตารางยังไม่รวมตัวคูณ ส่วนค่าปรับจากเหรียญปลอมคือ 1 คะแนนเสมอ การชนเหรียญปลอมไม่ทำให้เสียชีวิต จึงจบเกมได้ทางเดียวคือปล่อยเหรียญทองตกจนชีวิตหมด

### คอมโบและตัวคูณ

นับจากจำนวนเหรียญที่รับได้ติดต่อกัน ทั้งเหรียญทอง โบนัส และสายรุ้ง

| รับติดต่อกัน | ตัวคูณ |
|---|---|
| 0 ถึง 2 เหรียญ | x1 |
| 3 ถึง 5 เหรียญ | x2 |
| 6 ถึง 9 เหรียญ | x3 |
| 10 ถึง 14 เหรียญ | x4 |
| 15 เหรียญขึ้นไป | x5 |

### คะแนนพิเศษ

- **Perfect:** รับเหรียญทองตรงกลางยาน คะแนนของเหรียญนั้นเพิ่มเป็น 2 เท่า
- **Close call:** รับเหรียญทองขณะที่มีเหรียญปลอมอยู่เหนือยานในระยะประชิด ได้เพิ่ม 3 คะแนน
- **Frenzy:** หลังรับเหรียญสายรุ้ง คะแนนจากการรับเหรียญเป็น 2 เท่า นาน 5 วินาที

วิธีคิดคะแนนของเหรียญทองคือ

```
คะแนน = (1 หรือ 2 ถ้า Perfect  +  3 ถ้า Close call) × ตัวคูณคอมโบ × ตัวคูณช่วงพิเศษ
```

ตัวคูณช่วงพิเศษมาจาก Frenzy (x2) หรือ [Decoy Storm](#เหตุการณ์พิเศษ) (x3) ถ้าเกิดพร้อมกันจะใช้ค่าที่สูงกว่า ไม่นำมาคูณกัน

### การได้ชีวิตคืน

- รับเหรียญติดต่อกันครบทุก 10 เหรียญ ได้ 1 ดวง การพลาดเหรียญทองหรือชนเหรียญปลอมจะเริ่มนับใหม่
- ขึ้นเลเวลใหม่ ได้ 1 ดวง

ถ้าชีวิตเต็ม 5 ดวงอยู่แล้วจะไม่ได้เพิ่ม

### เลเวล

เลเวลขึ้นจากจำนวนเหรียญทองที่รับได้ เหรียญโบนัสไม่นับ เลเวล 2 ต้องใช้ 6 เหรียญ และเลเวลถัด ๆ ไปต้องใช้เพิ่มจากครั้งก่อนอีกทีละ 1 เหรียญ

| เลเวล | เหรียญทองสะสม | สิ่งที่เปลี่ยน |
|---|---|---|
| 1 | 0 | มีเหรียญปลอม 1 เหรียญ |
| 3 | 13 | เหรียญปลอมเพิ่มเป็น 2 |
| 4 | 21 | เริ่มมีเหรียญโบนัส |
| 5 | 30 | ด่านพัก [Bonus Rush](#เลเวล) |
| 6 | 40 | เหรียญปลอมเพิ่มเป็น 3 และเริ่มมี[เหตุการณ์พิเศษ](#เหตุการณ์พิเศษ) |
| 7 | 51 | เหรียญปลอมเพิ่มเป็น 4 และเริ่มมีเหรียญสายรุ้ง |

ความเร็วในการตกเพิ่มขึ้นเรื่อย ๆ จนสุดที่เลเวล 15

**Bonus Rush** เกิดทุก 5 เลเวล (5, 10, 15 และต่อไป) ในช่วงนี้เหรียญตกช้าลง มีเหรียญปลอมเหลือ 1 เหรียญ เหรียญโบนัสออกบ่อย และพลาดเหรียญทองได้โดยไม่เสียชีวิต แต่ตัวคูณยังลดลงตามปกติ

### เหตุการณ์พิเศษ

เกิดเป็นระยะตั้งแต่เลเวล 6 (ยกเว้นช่วง Bonus Rush) โดยมีข้อความเตือนก่อนเริ่มเสมอ และจะสลับกันสองแบบ

| เหตุการณ์ | ลักษณะ | ระยะเวลา | โบนัสเมื่อรอด |
|---|---|---|---|
| Decoy Storm | เหรียญปลอมตกถี่ และคะแนนจากเหรียญคูณ 3 | 6 วินาที | 15 คะแนน |
| Comet Sweep | เหรียญปลอมตกมาเป็นแถว ต้องลอดช่องว่างที่ลูกศรชี้ | 6.5 วินาที | 25 คะแนน |

จะได้โบนัสเมื่อไม่ชนเหรียญปลอมของเหตุการณ์นั้นเลย โบนัสนี้คูณด้วยตัวคูณคอมโบ (และ Frenzy ถ้ามี)

[กลับไปสารบัญ](#สารบัญ)

## ค่าสถานะของเกม

### ค่าที่ผู้เล่นเห็น

| ค่า | ความหมาย | ที่เก็บในโค้ด |
|---|---|---|
| Score | คะแนนรอบปัจจุบัน ติดลบได้ | [`game.scores.score`](orbit_coins/core/round_state.py#L15) |
| Best score | คะแนนสูงสุดที่เคยทำได้ | [`game.scores.best_score`](orbit_coins/core/round_state.py#L14) |
| Lives | ชีวิตที่เหลือ 0 ถึง 5 | [`game.stats.lives`](orbit_coins/core/round_state.py#L38) |
| <img src="images/result_level.png" height="24" alt=""> Level | เลเวลปัจจุบัน | [`game.level`](orbit_coins/core/game.py#L72) |
| Combo | ตัวคูณปัจจุบัน x1 ถึง x5 | [`game.stats.combo.multiplier`](orbit_coins/core/combo.py#L17) |
| <img src="images/result_gold.png" height="24" alt=""> Gold | เหรียญทองที่รับได้ในรอบนี้ | [`game.stats.gold_coins_caught`](orbit_coins/core/round_state.py#L39) |
| <img src="images/result_perfect.png" height="24" alt=""> Perfect | จำนวนครั้งที่รับแบบ Perfect | [`game.stats.perfect_catches`](orbit_coins/core/round_state.py#L40) |
| <img src="images/result_combo.png" height="24" alt=""> Best combo | จำนวนเหรียญที่รับติดต่อกันได้มากที่สุดในรอบ | [`game.stats.combo.best_streak`](orbit_coins/core/combo.py#L14) |

คะแนนสูงสุดบันทึกลงไฟล์ `best_score.json` ตอนจบเกม ถ้าปิดเกมกลางรอบจะไม่ถูกบันทึก ลบไฟล์นี้เมื่อต้องการเริ่มนับใหม่

### สถานะของหน้าจอ

| สถานะ | คือหน้าอะไร | ไปต่อได้ที่ |
|---|---|---|
| `HOME` | หน้าแรก | กด Play เพื่อเริ่มเล่น หรือ Quit เพื่อออก |
| `PLAYING` | กำลังเล่น | กด `Esc` เพื่อพัก เมื่อชีวิตหมดจะไปหน้าสรุปผล |
| `PAUSED` | พักเกม | Resume เล่นต่อ หรือ Main menu กลับหน้าแรก |
| `RESULTS` | สรุปผลหลังจบเกม | Play again เล่นใหม่ หรือ Main menu กลับหน้าแรก |

[กลับไปสารบัญ](#สารบัญ)

## โครงสร้างไฟล์

### ไฟล์หลักของโปรเจกต์

| ไฟล์ | หน้าที่ |
|---|---|
| [`my_game.py`](my_game.py) | จุดเริ่มโปรแกรม เปิดหน้าต่าง ปรับขนาดตามจอ และส่งการกดปุ่มหรือเมาส์ต่อให้เกม |
| [`requirements.txt`](requirements.txt) | รายการไลบรารีที่ต้องติดตั้ง |
| [`pyproject.toml`](pyproject.toml) | ค่าตั้งของ `ruff` และ `pylint` |
| [`.gitignore`](.gitignore) | รายการไฟล์ที่ไม่นำขึ้น git |

### `orbit_coins/core/` กติกาของเกม (ไม่มีการวาดภาพ)

| ไฟล์ | หน้าที่ |
|---|---|
| [`game.py`](orbit_coins/core/game.py) | ควบคุมหนึ่งรอบการเล่น: การชน คะแนน ชีวิต คอมโบ และ Frenzy |
| [`levels.py`](orbit_coins/core/levels.py) | คำนวณเลเวลและความยากของแต่ละเลเวล |
| [`player.py`](orbit_coins/core/player.py) | การเคลื่อนที่ของยาน |
| [`coin.py`](orbit_coins/core/coin.py) | การตกของเหรียญหนึ่งเหรียญ |
| [`falling.py`](orbit_coins/core/falling.py) | เลือกว่าเหรียญจะตกจากตำแหน่งไหนและเมื่อไร |
| [`combo.py`](orbit_coins/core/combo.py) | นับคอมโบและตัวคูณ |
| [`round_state.py`](orbit_coins/core/round_state.py) | เก็บคะแนน ชีวิต สถิติ และตัวจับเวลาของรอบ |
| [`events.py`](orbit_coins/core/events.py) | ชนิดของเหตุการณ์ที่หน้าจอต้องแสดงเอฟเฟกต์ |
| [`hazards.py`](orbit_coins/core/hazards.py) | ลำดับของ Decoy Storm และ Comet Sweep (สงบ เตือน ทำงาน) |
| [`spawner.py`](orbit_coins/core/spawner.py) | ปล่อยเหรียญปลอมระหว่างเหตุการณ์พิเศษ |

### `orbit_coins/graphics/` การวาดภาพ

| ไฟล์ | หน้าที่ |
|---|---|
| [`playfield.py`](orbit_coins/graphics/playfield.py) | ประกอบภาพหนึ่งเฟรมระหว่างเล่น |
| [`sky.py`](orbit_coins/graphics/sky.py) | ท้องฟ้าพื้นหลังที่เปลี่ยนไปตามเลเวล |
| [`ship.py`](orbit_coins/graphics/ship.py) | ตัวยาน |
| [`thruster.py`](orbit_coins/graphics/thruster.py) | เปลวไฟเครื่องยนต์ |
| [`alien_face.py`](orbit_coins/graphics/alien_face.py) | สีหน้าของเอเลี่ยนตามสถานการณ์ |
| [`ship_breakup.py`](orbit_coins/graphics/ship_breakup.py) | ภาพยานแตกตอนจบเกม |
| [`drops.py`](orbit_coins/graphics/drops.py) | เหรียญที่ตกพร้อมแสงและหางแสง |
| [`hud.py`](orbit_coins/graphics/hud.py) | แถบแสดงคะแนน คอมโบ เลเวล ชีวิต และปุ่มควบคุม |
| [`feedback.py`](orbit_coins/graphics/feedback.py) | เอฟเฟกต์และตัวเลขที่ลอยขึ้นเมื่อเกิดเหตุการณ์ |
| [`hazard_overlay.py`](orbit_coins/graphics/hazard_overlay.py) | คำเตือนและเอฟเฟกต์ของเหตุการณ์พิเศษ |
| [`widgets.py`](orbit_coins/graphics/widgets.py) | ชิ้นส่วนที่ใช้ซ้ำ เช่น ปุ่ม แผง และแถบพลัง |
| [`palette.py`](orbit_coins/graphics/palette.py) | สีที่ใช้ร่วมกัน |
| [`easing.py`](orbit_coins/graphics/easing.py) | สูตรช่วยให้การเคลื่อนไหวนุ่มนวล |
| [`surfaces.py`](orbit_coins/graphics/surfaces.py) | ปรับขนาดภาพให้เต็มพื้นที่ |

### `orbit_coins/screens/` หน้าจอต่าง ๆ

| ไฟล์ | หน้าที่ |
|---|---|
| [`session.py`](orbit_coins/screens/session.py) | สลับหน้าจอ: หน้าแรก เล่น พัก และสรุปผล |
| [`menu.py`](orbit_coins/screens/menu.py) | ภาพและหัวเรื่องของหน้าแรก |
| [`results.py`](orbit_coins/screens/results.py) | หน้าพักเกมและหน้าสรุปคะแนน |

### `orbit_coins/services/` งานสนับสนุน

| ไฟล์ | หน้าที่ |
|---|---|
| [`audio.py`](orbit_coins/services/audio.py) | เล่นและปิดเสียง |
| [`display.py`](orbit_coins/services/display.py) | คำนวณขนาดหน้าต่างให้พอดีกับจอ |
| [`records.py`](orbit_coins/services/records.py) | อ่านและบันทึกคะแนนสูงสุด |
| [`typography.py`](orbit_coins/services/typography.py) | ตำแหน่งไฟล์ฟอนต์ |

นอกจากนี้มี [`orbit_coins/config.py`](orbit_coins/config.py) เก็บขนาดสนามเล่นที่ใช้ร่วมกัน

### ไฟล์ประกอบ

| โฟลเดอร์ | เก็บอะไร |
|---|---|
| [`images/`](images/) | รูปยาน เหรียญ พื้นหลัง และไอคอนหน้าสรุปผล |
| [`sounds/`](sounds/) | เสียงประกอบ |
| [`fonts/`](fonts/) | ฟอนต์ Barlow พร้อมสัญญาอนุญาต (OFL) |
| `docs/screenshots/` | ภาพตัวอย่างเกมที่ใช้ใน README |

[กลับไปสารบัญ](#สารบัญ)

## สำหรับผู้ที่จะแก้โค้ด

โค้ดแบ่งเป็นสี่ชั้นตามโฟลเดอร์ `core` ดูแลกติกาและไม่เรียกส่วนที่วาดภาพ จึงปรับกติกาได้โดยไม่ต้องแตะกราฟิก ค่าตัวเลขส่วนใหญ่ตั้งชื่อไว้ที่ต้นไฟล์ เช่น จำนวนชีวิตอยู่ใน `round_state.py` และความยากอยู่ใน `levels.py`

ตรวจคุณภาพโค้ดก่อน commit

```
pip install ruff pylint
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
