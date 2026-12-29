# 컨벤션(ai-projects) 구조

`master`에 올라가면 https://convention.ddanjitgames.com 에 배포됩니다. 홈 화면 `index.html`이 모든 자료의 지도입니다.

## 폴더

| 폴더 | 분야 | 넣을 것 |
|---|---|---|
| `Planning-Convention/` | 기획 | 분야와 상관없이 기획하는 방법 |
| `Prompt-Convention/` | 프롬프트와 AI 활용 | AI에게 시키는 방법 |
| `Coding-Convention/` | 웹·앱 개발 | 바이브 코딩, 언어별 가이드, 데모, 디자인 시스템 |
| `Media-Creation/` | 영상·음악 | `method/`는 모든 작품에 쓰는 방법, `works/`는 작품 하나의 기획 |
| `Business/` | 수익화와 홍보 | 수익화, xPrivacy |
| `deploy/` | 배포 | 사이트를 만드는 파일. 자료를 넣지 않음 |

## 자료를 더하거나 옮길 때

1. 분야를 먼저 고릅니다. 맞는 분야가 있으면 최상위에 새 폴더를 만들지 않습니다.
2. 같은 내용은 한 곳에만 두고 다른 곳에서는 링크합니다.
3. `index.html`의 그 분야에 링크를 더합니다. 링크가 없는 폴더가 있으면 배포가 멈춥니다.
4. 폴더나 파일을 옮기면 `deploy/moved.txt`에 옛 주소와 새 주소를 한 줄로 더합니다.
5. 새 분야를 만들면 `index.html`에 `<section id="…" data-folder="폴더">`를 더하고 이 표에도 적습니다.

## 주의

- `.gitignore`가 `*.js`를 제외합니다. 새 JS 파일은 `git add -f`로 넣습니다. 빠지면 사이트에서 빈 화면이 됩니다.
- 영상과 음악은 `media/` 폴더 바로 아래에 둡니다. 그래야 Safari에서 재생됩니다.
- 검색엔진 제외, 파비콘, 홈으로 가는 단추는 배포할 때 자동으로 붙습니다.
- 확인: `node deploy/build.mjs` 뒤에 `npx wrangler dev`
