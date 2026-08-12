# 제목 우선형 카라오케 유튜브 숏츠 제작 스킬

롱폼 영상의 핵심 구간을 아래 형식의 세로 숏츠로 재구성하는 Codex 스킬입니다.

- 첫 화면에 대사가 아닌 클릭을 유도하는 핵심 제목 표시
- 상단 고정 가이드 카드
- 중앙 16:9 원본 영상
- 음성에 맞춰 흰색에서 초록색으로 바뀌는 단어 단위 자막
- 실제 오디오에 반응하는 하단 파형
- 전체 화면 플래시 없이 자연스러운 장면 전환
- 유튜브 업로드 제목 후보 5개와 추천 제목 생성
- 1080×1920 전용 업로드 썸네일 생성
- 관련 롱폼 영상 연결을 위한 YouTube Studio 인계 패키지 생성
- 최종 영상의 해상도, 코덱, 음량, 검은 화면 구간 검증

> 이 저장소는 영상 제작용 스킬과 템플릿만 제공합니다. 원본 영상, 완성 영상, 채널 인증정보는 포함하지 않습니다.

## 화면 구성

```text
┌─────────────────────────────┐
│ 상단 고정 가이드 카드       │
├─────────────────────────────┤
│                             │
│     중앙 16:9 원본 영상     │
│                             │
├─────────────────────────────┤
│ 흰색 + 초록색 카라오케 자막 │
│       오디오 반응형 파형     │
└─────────────────────────────┘
```

첫 장면은 대사 자막이 아니라 영상 전체 내용을 압축한 제목 카드로 시작합니다. 본문 구간에서는 현재 발화 중인 단어만 초록색으로 강조하고 나머지는 흰색으로 유지합니다.

## 설치

### Windows PowerShell

```powershell
git clone https://github.com/aiebrain/create-ebrain-karaoke-short.git "$env:USERPROFILE\.codex\skills\create-ebrain-karaoke-short"
```

### macOS 또는 Linux

```bash
git clone https://github.com/aiebrain/create-ebrain-karaoke-short.git ~/.codex/skills/create-ebrain-karaoke-short
```

설치 후 Codex를 새로 시작하거나 스킬 목록을 다시 불러오세요. 이미 설치되어 있다면 저장소 폴더에서 `git pull`로 갱신할 수 있습니다.

## 필요한 환경

- Python 3.10 이상
- Python 패키지 `Pillow`
- FFmpeg와 ffprobe
- Node.js
- 기존 Remotion 프로젝트
- Windows, macOS 또는 Linux에서 실행 가능한 PowerShell 7

Python 의존성은 다음 명령으로 설치할 수 있습니다.

```powershell
python -m pip install Pillow
```

## Codex에서 사용하는 방법

원본 영상과 원하는 핵심 구간을 알려주고 다음처럼 요청합니다.

```text
$create-ebrain-karaoke-short를 사용해서 이 롱폼 영상의 핵심 구간을
첫 화면 제목, 초록색·흰색 싱크 자막, 움직이는 파형이 있는 숏츠로 만들어줘.
업로드 제목 5개와 전용 썸네일, 관련 영상 연결 패키지도 준비해줘.
```

스킬은 새 버전을 별도 이름으로 제작하며, 기존 승인본을 덮어쓰지 않는 것을 기본 원칙으로 합니다.

## 빠른 시작

아래 명령은 기존 Remotion 프로젝트 안에 새로운 숏츠 컴포지션을 만듭니다.

```powershell
$SKILL_DIR = "$env:USERPROFILE\.codex\skills\create-ebrain-karaoke-short"

python -X utf8 "$SKILL_DIR\scripts\scaffold_short.py" `
  --project "C:\path\to\remotion-project" `
  --slug "customer-insight-short-v1" `
  --source "C:\path\to\source-clip.mp4" `
  --title "고객이 말하지 않는 진짜 욕구" `
  --accent "진짜 욕구" `
  --eyebrow "GPT로 고객 욕구 찾기" `
  --subtitle "대화로 구매 이유를 찾는 법" `
  --related-video-id "ABCDEFGHIJK"
```

생성된 샘플 타임라인을 실제 발화 시간에 맞게 수정한 뒤 파형 데이터를 생성합니다.

```powershell
python -X utf8 "$SKILL_DIR\scripts\karaoke_json_to_ts.py" `
  --input "C:\path\to\cues.json" `
  --output "C:\path\to\remotion-project\src\customer-insight-short-v1\karaoke-timeline.ts"

python -X utf8 "$SKILL_DIR\scripts\generate_waveform.py" `
  --input "C:\path\to\source-clip.mp4" `
  --output "C:\path\to\remotion-project\src\customer-insight-short-v1\waveform-data.json" `
  --fps 30 `
  --frame-count 900
```

렌더링한 원본 파일은 다음 명령으로 음량을 정규화하고 기술 검수를 진행합니다.

```powershell
& "$SKILL_DIR\scripts\finalize_and_qa.ps1" `
  -RawPath "C:\path\to\raw.mp4" `
  -FinalPath "C:\path\to\final.mp4"
```

## 주요 산출물

- 1080×1920, 30fps 세로 숏츠 MP4
- 영상 첫 화면용 제목 카드
- 1080×1920 전용 업로드 썸네일 PNG
- 단어 단위 카라오케 자막 타임라인과 SRT
- 오디오 반응형 파형 데이터
- 유튜브 제목 후보 5개와 추천 제목
- 관련 롱폼 영상 ID와 썸네일 해시가 포함된 게시 인계 패키지
- 코덱, 음량, 검은 화면 여부를 확인한 QA 보고서

## 디자인 원칙

- 제목과 대사 자막에는 초록색과 흰색만 사용합니다.
- 첫 화면에는 대사 대신 핵심 제목을 표시합니다.
- 원본 영상은 중앙 16:9 구도를 유지합니다.
- 상단 카드, 본문 영상, 하단 자막과 파형의 위계를 유지합니다.
- 전체 화면 플래시를 사용하지 않습니다.
- 제목 장면이 사라지는 시점과 첫 대사 자막이 겹치지 않게 합니다.
- 자동 음성 인식의 오탈자는 실제 음성을 확인해 교정합니다.

세부 규격은 [`references/design-spec.md`](references/design-spec.md), 입력과 타이밍 규칙은 [`references/input-and-timing.md`](references/input-and-timing.md)를 참고하세요.

## 게시 관련 안전 원칙

이 스킬이 제목, 썸네일, 관련 영상 인계 파일을 만들더라도 유튜브 업로드나 채널 설정 변경 권한이 자동으로 부여되는 것은 아닙니다. 다음 작업은 사용자가 별도로 요청한 경우에만 진행해야 합니다.

- 유튜브 업로드 또는 공개
- 커스텀 썸네일 적용
- 관련 롱폼 영상 지정
- 제목, 설명, 공개 범위, 시청자 설정 변경

인증정보, 쿠키, 브라우저 프로필, 비공개 원본 영상은 스킬 폴더에 저장하지 마세요.

## 저장소 구성

```text
create-ebrain-karaoke-short/
├── SKILL.md
├── agents/openai.yaml
├── assets/remotion-template/
├── references/
└── scripts/
```

- `SKILL.md`: Codex가 실행하는 핵심 작업 절차
- `assets/remotion-template/`: Remotion 레이아웃, 스타일, 샘플 타임라인, 폰트
- `references/`: 디자인, 타이밍, 제목, 게시 인계 규격
- `scripts/`: 프로젝트 생성, 파형, 자막, 썸네일, 제목 및 QA 자동화

## 라이선스

코드와 문서는 [MIT License](LICENSE)를 따릅니다. 포함된 Pretendard 폰트는 [SIL Open Font License 1.1](assets/remotion-template/fonts/OFL.txt)을 따릅니다.
