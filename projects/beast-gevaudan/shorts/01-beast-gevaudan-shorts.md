# Shorts Cutter — The Beast Behind 100+ Attacks in France

**Sach pehle:** Ye employee video asal mein nahi kaat-ta — exact section timestamps, hook line, caption aur on-screen text deta hai. Actual cutting CapCut / Premiere / VN / ffmpeg se hogi.
**Timestamps:** FINAL EN VO = `am_liam`, speed 0.73, total **10:32** (`am_liam_speed073/chapters.json` / `beast-gevaudan-en.srt`). Short 1 aur Short 2 ke timings isi VO se lock kiye hain (sentence-level ±1–2 s ho sakta hai — cut se pehle preview dekh lein). Hinglish VO = `hm_omega`, speed 1.05, total **10:11** (`hm_omega_speed105/chapters.json` / `beast-gevaudan-hi.srt`) — Hinglish Shorts ke cuts HI timestamps se alag lock karenge.

Channel plan: **2 supporting Shorts** per long video — best 2 neeche mark hain. Baaki 3 back-up ideas hain.

**Video Doctor update (30 Dec):** Channel data shows best Shorts are **0:22–0:35** (top: 0:25, 0:34, 0:46, 0:22); 1:05–1:08 Shorts crash to 6–7% ending retention. Isliye supporting Shorts ko **~0:30–0:40** rakhein (60 s nahi), loop ending + title mein keyword "Beast of Gévaudan". Suggested titles:
- Short 1: "Beast of Gévaudan: Not a Wolf"
- Short 2: "The Beast of Gévaudan Fooled the King's Hunter"

---

## Short 1 ⭐ — "NOT A WOLF"
- **Start–End (`am_liam` VO, locked):** 0:00.0–0:26.9 (**26.9 s** — poora Hook, self-contained + loop ending; best 0:22–0:35 range me)
- **Hook line (first 2 s):** "1764, France. Something nobody could identify." (VO: "In 1764, a remote region in southern France was stalked by something nobody could identify.")
- **Kyun chalega:** strongest hook + first official victim (Jeanne Boulet) — self-contained, end mein open question.
- **On-screen text (first frame):** `NOT A WOLF` (3 words)
- **Caption:**
  ```
  In 1764, something hunted the French countryside. Nobody could identify it. #BeastOfGevaudan #DarkHistory #Shorts #Mystery
  ```
- **ffmpeg (source 16:9 ho toh):**
  `ffmpeg -ss 00:00:00 -to 00:00:26.9 -i long.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy short1.mp4`
  (first-frame text `NOT A WOLF` + burned-in captions editor me; end frame par wahi text loop ke liye repeat kar sakte hain)

## Short 2 ⭐ — "THE KING'S HUNTER WAS WRONG"
- **Start–End (`am_liam` VO, locked):** 5:38.0–6:06.2 (**~28.2 s**, continuous cut) — "Survivors… identified it as the beast → wolf taken to the King, stuffed → Antoine was celebrated → the people believed the nightmare was over. It was not. The attacks continued. Almost two years later, the killings were still going on."
  - Hook on-screen text: `THE KING'S HUNTER WAS WRONG` (spoken audio `Survivors...` se shuru hota hai; text se context turant milta hai)
- **Kyun chalega:** mid-video twist jo long video ki retention bhi support karta hai; "he was wrong" wala hook.
- **On-screen text (first frame):** `HE WAS WRONG` (3 words)
- **Caption:**
  ```
  The King sent his best hunter. He killed the beast. Then people kept dying. #BeastOfGevaudan #DarkHistory #Shorts #History
  ```
- **ffmpeg:**
  `ffmpeg -ss 00:05:38.0 -to 00:06:06.2 -i long.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy short2.mp4`
  (SRT-proportional timing hai — exact sentence start 1–2 s aage/peeche ho sakta hai; cut se pehle preview check karein. Vertical crop mein hunter/beast face center me rakhein.)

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
