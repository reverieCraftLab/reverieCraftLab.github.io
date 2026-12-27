# Reverie Craft Lab

https://reveriecraftlab.com — [Chirpy](https://github.com/cotes2020/jekyll-theme-chirpy) 테마(Chirpy Starter 방식)로 만든 기술 블로그.

## 글 올리는 흐름

1. 옵시디언 `Spring-study` 볼트에 노트를 쓴다.
2. 올릴 노트를 `tools/publish.json`의 `posts`에 추가한다.
3. 변환한다.
   ```bash
   python3 tools/obsidian2chirpy.py --check   # 미리 확인 (파일을 쓰지 않음)
   python3 tools/obsidian2chirpy.py           # _posts 와 썸네일 생성
   ```
4. 커밋하고 push 하면 GitHub Actions(깃허브 액션)가 빌드·배포한다.

## publish.json

| 키 | 뜻 |
|---|---|
| `vault` | 옵시디언 볼트 경로. 환경 변수 `OBSIDIAN_VAULT`로 덮어쓸 수 있음 |
| `categories` | 강의 폴더 → `[상위, 하위]` 카테고리 규칙. 새 강의를 시작하면 여기만 맞으면 됨 |
| `posts[].note` | 볼트 기준 노트 경로 |
| `posts[].slug` | 글 주소(`/posts/<slug>/`). **한 번 정하면 바꾸지 않는다** (링크가 깨짐) |
| `posts[].date` | 발행 시각 `YYYY-MM-DD HH:MM` (KST). 목록 정렬 기준 |
| `posts[].title` | 선택. 없으면 노트의 `# 제목` |
| `posts[].publish` | 선택. `false`면 건너뜀 |

## 변환 규칙

- 콜아웃: `abstract·info` → 파란 상자, `question·tip` → 초록, `warning` → 노랑, `danger·bug` → 빨강, `example` → 상자 없이 제목만
- 블로그에서 빼는 것: `헷갈렸던 것`, `면접 답변` 콜아웃과 `## 면접 답변` 소제목 아래 콜아웃 (볼트 노트에는 그대로 남음)
- 접힘 콜아웃 `[!type]-` → 클릭해서 펼치는 `<details>` 상자
- 위키링크: 함께 올리는 노트(파일명, 제목, aliases, 영문 `##` 소제목)면 링크로, 아니면 글자만 남김
- Mermaid(머메이드) 블록이 있으면 `mermaid: true` 자동 추가
- 이 스크립트가 만든 글에는 `generated_by: obsidian2chirpy`가 붙고, 다시 돌리면 그 글만 새로 만든다. `_posts`에 직접 쓴 글은 건드리지 않는다.

## 로컬 미리보기 (선택)

```bash
bundle install
bash tools/run.sh   # http://127.0.0.1:4000
```
