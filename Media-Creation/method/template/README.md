# 창작 작업 틀

분야와 상관없이 같은 8단계로 진행하는 빈 작업 폴더와, 단계가 이어지는지 확인하는 도구입니다.
드라이 런 결과: https://convention.ddanjitgames.com/Media-Creation/method/dry-run.html

사람은 정하기, 글 확인, 외부 도구 작업, 검토, 올리기를 맡고, 파일 정리와 아래 명령은 Claude가 맡습니다.

| 단계 | 넘기는 것 | 맡는 쪽 |
|---|---|---|
| 1. 정하기 | `1-brief.md` | 사람 |
| 2. 쓰기 | `2-script.md` | Claude |
| 3. 나누기 | `3-units.csv`, `3-approval.md` | Claude가 쓰고 사람이 확인 |
| 4. 재료 만들기 | `4-materials/` | 사람(외부 도구), Claude |
| 5. 재료 확인 | `5-record.csv` | Claude |
| 6. 합치기 | `6-draft/` | Claude |
| 7. 검토 | `7-review.md` | 사람 |
| 8. 내보내기 | `8-publish.md`, `8-publish/` | 정보와 올리기는 사람, 파일은 Claude |

## 쓰는 법
Python 3와 ffmpeg가 필요합니다. 작업 폴더는 저장소 밖에 만듭니다.

```bash
python3 flow.py new 작업폴더 영상        # 또는 음악
python3 flow.py check 작업폴더          # 지금 단계와 막힌 이유
python3 flow.py take 작업폴더 받은파일 scene-01 도구 요금제 "이용 조건"
python3 flow.py build 작업폴더          # 초안 만들기
python3 flow.py publish 작업폴더        # 게시용 파일 만들기
python3 flow.py fill 작업폴더           # 지금 단계를 자리표시로 채우기(드라이 런)
```

## 규칙
- 번호 하나는 도구가 한 번에 만들 수 있는 덩어리입니다. 영상은 장면 하나, 음악은 곡 하나입니다.
- 외부에서 받은 파일은 반드시 `take`로 넣습니다. 이름을 맞추고 출처를 기록합니다.
- 단위의 길이는 소리가 정하고, 계획한 길이보다 짧아지지 않습니다.
- 자막을 넣지 않을 번호는 단위표의 글에 `없음`이라고 적습니다.
- 장면에 딸려 온 소리는 쓰지 않습니다. 있으면 `check`가 알려 줍니다.
- 글에 `자리표시`가 남아 있으면 `publish`가 멈춥니다.
- 분야를 늘릴 때는 `flow.py`의 재료 자리(`slots`)와 합치기(`build`)만 더합니다.
