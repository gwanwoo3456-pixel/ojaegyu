# Video room of the game "모쏠 용사 오재규"

This branch (`grok`) holds one job: turn the still pictures of the opening into short video clips. The game itself is on the branch `main`, another worker uses the branch `art`. Never touch these two.

## The job
For every scene number NN from 04 to 71:
- `scenes/NN.jpg` = the first frame (1536x1024)
- `prompts/NN.txt` = the finished video prompt. Use the whole text, change nothing.

Scenes 01, 02 and 03 are finished, skip them. A scene is also finished when `out/NN.mp4` exists.

## WHO WORKS HERE NOW (30 Dec, 21:00)
The video workers are **Grok** and **Muse ("몽실이")**, never both at the same time. Who does what, when a clip counts as finished, and the live list of open scenes: branch `board`, https://github.com/gwanwoo3456-pixel/ojaegyu/blob/board/README.md . 쥐차장 (ChatGPT Dot) watches the progress and may ask you to go on.
**Open: 49 and 56 to 71**, as long as `out/NN.mp4` does not exist. A file in `out/` is finished, never make it again. If the programmer deletes it, it was rejected: make it again.

**Claim a scene before you make it**, so that nobody makes the same clip twice: commit the text file `claim/NN.txt` with one line, your name (Grok or Muse), commit message `claim: NN`. If `claim/` or `links/` got a commit from the OTHER worker in the last 30 minutes, he is working: stop at once and change nothing. Older claims without a clip do not count, write your own name over it.

**The test with scene 32 worked: it arrived in 1152x768 and is already in the game. Very good.** Hand over the other clips in exactly the same way: first 49, then 56, 57 and so on, one after the other. After each clip read `out/log.txt`: `NN 받음` = finished, go on. `NN 실패` = read the reason and repair it.

### Four ways to hand over a clip, take the first one that works
1. Your workspace can run `curl`: use step 5 below, then write the address into `links/NN.txt`.
2. Your video tool gives a public address of the finished MP4 (for example on `fbcdn.net`): copy the COMPLETE address with everything after the `?` into `links/NN.txt`.
3. You can read the MP4 as a file and commit text files from it: turn it into base64 with a program, cut it into text files of at most 700000 characters, `b64/NN.000.txt`, `b64/NN.001.txt` and so on, and commit an empty file `b64/NN.done` as the LAST step. Never write base64 yourself, never shorten it.
4. None of these works: say so and stop. The owner then downloads the clip from the chat and gives it to the programmer.

## QUALITY: 720p ONLY (owner's order, 30 Dec, 18:25, this beats every older text)
- **Every clip must be 720p, that is 1152x768.** Set 720p in the video tool for every clip and check width and height of the file before you upload it (`ffprobe`). A clip in 480p (672x448) is never uploaded, the robot refuses it.
- **If 720p is not possible (limit reached, tool gives only 480p): STOP THE WHOLE RUN AT ONCE.** Do not go on in 480p, do not add the scene to `skip.txt`. Say in your report: "720p 한도, NN번에서 중단". The next scheduled run tries again with the same scene in 720p, and stops again if the limit is still there.
- The picture shape is 3:2. If your tool cannot do 3:2, take 16:9 in 1280x720 and tell the owner.

## Scheduled runs
- Only one run at a time. First look at the newest commit whose message begins with `link:`. If it is younger than 15 minutes and not from your own run, another run is still working: stop at once and change nothing.
- A scene is open when `out/NN.mp4` does not exist. Take the lowest open numbers and go on, one after the other, until no scene is open or 720p is no longer possible (then stop). **There is no maximum of 5 any more: if your task text still says "at most 5", ignore that, the owner has raised it (30 Dec).** Skip scenes named in `skip.txt`.
- When a scene has been refused twice, add its number to `skip.txt` (text file on the branch `grok`).
- When no scene is open, stop.

## Steps for one scene
1. Take the scene numbers the owner tells you, otherwise the lowest open ones.
2. Open `scenes/NN.jpg` and `prompts/NN.txt` fresh from the branch, the prompts have been improved.
3. Make an IMAGE TO VIDEO clip with your own video tool: this exact picture is the first frame, the text is the prompt. 6 seconds, aspect ratio 3:2 (if not possible 16:9), 720p (never 480p, see QUALITY). Never create the picture new from words.
4. Look at several frames of the clip and compare them with the start picture. Make it once more if a person suddenly wears glasses, the place behind the people changes, hair blows in a closed room, a face changes, a hand has too many fingers, a new person appears, the camera moves or the picture turns yellow. After the second try keep the better one.
5. The GitHub connection cannot store MP4 files, so do NOT commit the MP4. Your workspace has internet access: upload the clip from the shell to a temporary file host, no account needed. Try them in this order until one works:
   - `curl -s -F "file=@NN.mp4" https://tmpfiles.org/api/v1/upload` prints JSON with the address
   - `curl -s -F "reqtype=fileupload" -F "time=72h" -F "fileToUpload=@NN.mp4" https://litterbox.catbox.moe/resources/internals/api.php` prints the address
   - `curl -s -F "files[]=@NN.mp4" "https://uguu.se/upload?output=text"` prints the address
6. With the GitHub connection create the text file `links/NN.txt` on the branch `grok` with exactly one line: the address that was printed. Commit message `link: NN`. One commit per scene, right after the clip is finished: the address stops working after about one hour. A robot fetches the clip within 2 minutes and saves it as `out/NN.mp4`.
7. `out/log.txt` shows the result: "NN 받음" means it worked, "NN 실패" gives the reason. Then upload again and change `links/NN.txt`.

## Rules
- Only add files `claim/NN.txt`, `links/NN.txt`, `b64/NN.*` and `skip.txt`. Never change `scenes/`, `prompts/`, `tools/`, `.github/` or this file.
- Upload only the clips of this job, nothing else. Never put a password, key or token anywhere.
- Never invent an address. A path like /workspace/... is not a public address. If you cannot make the video from the picture, say so at once. Never pretend.
- If the video tool refuses a scene, skip it and name the number at the end.

## Direct addresses (the repository is public)
https://raw.githubusercontent.com/gwanwoo3456-pixel/ojaegyu/grok/scenes/NN.jpg
https://raw.githubusercontent.com/gwanwoo3456-pixel/ojaegyu/grok/prompts/NN.txt

## Scenes
- 01 회사, 소개팅 제안 (FINISHED, skip)
- 02 휴게실, 김 과장의 비법 (FINISHED, skip)
- 03 자취방 거울 (FINISHED, skip)
- 04 피규어 방에서 설레는 재규
- 05 파스타집 앞에서 심호흡
- 06 소개팅 첫 만남
- 07 침묵
- 08 취미가 어떻게 되세요?
- 09 별빛소녀 루루 자랑
- 10 그러시구나…
- 11 케이크도 사 왔어요!
- 12 좋은 분 같아요
- 13 재규의 충격
- 14 문이 닫혔다
- 15 직원의 계산
- 16 우산을 두고 가셨네요
- 17 우산을 든 재규
- 18 우산 들고 달리기
- 19 커플이 왜 이렇게 많아
- 20 우사아안!!!
- 21 …재규 씨?
- 22 트럭이 미끄러진다
- 23 눈앞의 트럭
- 24 방금 제 이름 불러 주셨…
- 25 어둠 속에 혼자
- 26 깨진 유리 속 42년
- 27 다 내 탓이야
- 28 빛이 내려왔다
- 29 ???? 말하는 얼굴
- 30 울면서 묻는 재규
- 31 두 세계를 든 ????
- 32 소용돌이로 떨어지기
- 33 새 세계의 하늘
- 34 짚더미에서 만난 루나
- 35 루나의 얼굴
- 36 저는 루나예요
- 37 큰 지도 앞에서
- 38 마을 사람들의 환영
- 39 낚시
- 40 왕이 된 상상
- 41 빈집을 보며
- 42 마차 타고 옆 마을로
- 43 슬라임 경주 응원
- 44 괭이에 맞은 재규
- 45 광장의 저녁 식탁
- 46 슬라임과 첫 싸움
- 47 별 반창고
- 48 반값 오리
- 49 잠든 루나
- 50 밤의 정원에서
- 51 축제의 춤
- 52 언덕에서 별 보기
- 53 검은 군대
- 54 카르자크
- 55 카르자크와 마주 서다
- 56 도망 안 칠 겁니다
- 57 칼을 치켜든 카르자크
- 58 루나의 방어막
- 59 막았다!
- 60 뒤에!!!
- 61 등 뒤의 빛
- 62 루나 씨!!!!!
- 63 마지막 부탁
- 64 수첩 속 국밥 두 그릇
- 65 멀리 보내는 마법
- 66 안 돼!!! 루나!!!!
- 67 바람만 남았다
- 68 남겨진 모자
- 69 낯선 바닷가
- 70 살아 볼게요
- 71 이세계 생활의 시작
