# Shorts Cutter — The Beast Behind 100+ Attacks in France

**Sach pehle:** Ye employee video asal mein nahi kaat-ta — exact section timestamps, hook line, caption aur on-screen text deta hai. Actual cutting CapCut / Premiere / VN / ffmpeg se hogi.
**Timestamps:** script section timings par based hain; final VO render ke baad exact frame lock karna.

Channel plan: **2 supporting Shorts** per long video — best 2 neeche mark hain. Baaki 3 back-up ideas hain.

**Video Doctor update (30 Dec):** Channel data shows best Shorts are **0:22–0:35** (top: 0:25, 0:34, 0:46, 0:22); 1:05–1:08 Shorts crash to 6–7% ending retention. Isliye supporting Shorts ko **~0:30–0:40** rakhein (60 s nahi), loop ending + title mein keyword "Beast of Gévaudan". Suggested titles:
- Short 1: "Beast of Gévaudan: Not a Wolf"
- Short 2: "The Beast of Gévaudan Fooled the King's Hunter"

---

## Short 1 ⭐ — "NOT A WOLF"
- **Start–End (script timing):** 0:00–0:35 + 1:05–1:40 (~50 s; 60 s se kam)
- **Hook line (first 2 s):** "In 1764, something in France killed more than a hundred times — and it was not a wolf."
- **Kyun chalega:** strongest hook + first official victim (Jeanne Boulet) — self-contained, end mein open question.
- **On-screen text (first frame):** `NOT A WOLF` (3 words)
- **Caption:**
  ```
  In 1764, something hunted the French countryside. Nobody could identify it. #BeastOfGevaudan #DarkHistory #Shorts #Mystery
  ```
- **ffmpeg (source 16:9 ho toh):**
  `ffmpeg -ss 00:00:00 -to 00:00:35 -i long.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy s1a.mp4`
  `ffmpeg -ss 00:01:05 -to 00:01:40 -i long.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy s1b.mp4`
  (phir editor mein join + first-frame text `NOT A WOLF` + captions)

## Short 2 ⭐ — "THE KING'S HUNTER WAS WRONG"
- **Start–End (script timing):** 5:35–7:05 + 7:05–7:25 (~50–55 s)
- **Hook line (first 2 s):** "The King's best hunter killed the beast. The attacks kept coming."
- **Kyun chalega:** mid-video twist jo long video ki retention bhi support karta hai; "he was wrong" wala hook.
- **On-screen text (first frame):** `HE WAS WRONG` (3 words)
- **Caption:**
  ```
  The King sent his best hunter. He killed the beast. Then people kept dying. #BeastOfGevaudan #DarkHistory #Shorts #History
  ```
- **ffmpeg:**
  `ffmpeg -ss 00:05:35 -to 00:07:25 -i long.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy short2.mp4`
  (vertical crop mein hunter/beast face center mein hai ya nahi editor mein check karein)

## Short 3 — "NO SILVER BULLETS"
- **Start–End (script timing):** 7:50–8:25 (~35–40 s)
- **Hook line:** "The most famous part of this story is a lie."
- **Kyun chalega:** myth-busting; comments mein debate.
- **On-screen text:** `NO SILVER BULLETS`
- **Caption:**
  ```
  Silver bullets? Praying before the shot? That part was invented later. #BeastOfGevaudan #HistoryMystery #Shorts #DarkHistory
  ```
- **ffmpeg:**
  `ffmpeg -ss 00:07:50 -to 00:08:25 -i long.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy short3.mp4`

## Short 4 — "4 THEORIES IN 50 SECONDS"
- **Start–End (script timing):** 8:25–9:15 (~50 s)
- **Hook line:** "Four theories for what hunted France for three years."
- **Kyun chalega:** list format, fast cuts, comment question built in.
- **On-screen text:** `WHAT WAS IT?`
- **Caption:**
  ```
  Wolf? Wolf-dog? Pack? Or something darker? Four theories. #BeastOfGevaudan #UnsolvedMysteries #Shorts #DarkHistory
  ```
- **ffmpeg:**
  `ffmpeg -ss 00:08:25 -to 00:09:15 -i long.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy short4.mp4`

## Short 5 — "SHE FOUGHT BACK"
- **Start–End (script timing):** 3:05–3:55 (~50 s)
- **Hook line:** "The beast charged her. She grabbed a spear."
- **Kyun chalega:** hero moment, positive twist, female lead — share-worthy.
- **On-screen text:** `SHE FOUGHT BACK`
- **Caption:**
  ```
  The Maid of Gévaudan drove her spear into the beast's chest — and survived. #BeastOfGevaudan #DarkHistory #Shorts #History
  ```
- **ffmpeg:**
  `ffmpeg -ss 00:03:05 -to 00:03:55 -i long.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy short5.mp4`

---

## Notes
- Shorts ke liye Hindi audio version alag track/upload ho toh captions Hindi mein translate karein; English captions English version par.
- Short 1 aur Short 2 pehle schedule karein (long video ke baad same week — Wed/Fri).
- Vertical crop check: source 16:9 ho toh crop ke baad face/beast cut na ho — editor mein preview dekhein.

Skill by @virexoai
