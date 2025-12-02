# notion2md-sync

Sync Notion database pages to local markdown files with automatic scheduling. Perfect for AI collaboration - includes all database properties (status, tags, URLs, dates).

노션 데이터베이스를 로컬 마크다운 파일로 자동 동기화하는 도구입니다. AI와의 협업을 위해 업무 기록을 쉽게 접근할 수 있도록 만들어졌습니다.

## 주요 기능

- 📥 Notion 데이터베이스의 모든 페이지 가져오기
- 📝 Notion 블록을 마크다운 형식으로 변환
- 💾 로컬 파일 시스템에 자동 저장
- ⏰ 설정한 주기마다 자동 동기화
- 🔄 증분 업데이트 (변경된 내용 자동 반영)

## 지원하는 Notion 블록 타입

- 텍스트 포맷팅 (굵게, 기울임, 코드, 취소선)
- 제목 (H1, H2, H3)
- 목록 (불릿, 번호, 체크박스)
- 코드 블록
- 인용구 (Quote)
- Callout
- 구분선 (Divider)
- 링크

## 설치 방법

### 1. 필요한 패키지 설치

자동 설치 스크립트 사용 (권장):

```bash
./setup.sh
```

또는 수동 설치:

```bash
pip install -r requirements.txt
```

직접 패키지 설치:

```bash
pip install notion-client python-dotenv schedule
```

### 2. Notion Integration 생성 및 API Key 발급

**2-1. Integration 생성**

1. 웹 브라우저에서 [Notion Integrations 페이지](https://www.notion.so/my-integrations)를 엽니다
2. 우측 상단의 **"+ New integration"** 버튼을 클릭합니다
3. 다음 정보를 입력합니다:
   - **Name**: 알아보기 쉬운 이름 (예: "My Sync Tool", "업무 동기화")
   - **Associated workspace**: 사용할 워크스페이스 선택
   - **Logo**: (선택사항) 원하는 이미지 업로드
4. **Capabilities** 섹션에서 다음 권한이 체크되어 있는지 확인:
   - ✅ **Read content**: 페이지 내용을 읽기 위해 필요
   - ✅ **Read user information**: (선택사항)
   - ⬜ Update content, Insert content, Read comments 등은 불필요
5. **"Submit"** 또는 **"생성"** 버튼을 클릭합니다

**2-2. API Key 복사**

1. Integration이 생성되면 자동으로 설정 페이지가 열립니다
2. **"Internal Integration Token"** 또는 **"내부 통합 토큰"** 섹션을 찾습니다
3. **"Show"** 버튼을 클릭하여 토큰을 표시합니다
4. 토큰을 복사합니다 (형식: `ntn_...`)
   - ⚠️ 이 토큰은 다시 표시할 수 없으니 안전한 곳에 보관하세요
   - 분실 시 새로 생성해야 합니다

### 3. 데이터베이스와 Integration 연결 ⭐ 중요!

**이 단계를 빠뜨리면 "Could not find database" 오류가 발생합니다!**

**3-1. 데이터베이스 페이지 열기**

1. Notion에서 동기화할 **데이터베이스 페이지**를 엽니다
   - Full page 데이터베이스여야 합니다 (인라인 데이터베이스는 해당 페이지를 먼저 full page로 열어야 함)

**3-2. Connection 추가**

1. 데이터베이스 페이지 우측 상단의 **"⋯" (점 3개)** 버튼을 클릭합니다
2. 메뉴에서 다음 항목을 찾습니다:
   - **"Add connections"** (영문)
   - 또는 **"연결 추가"** (한글)
3. 검색창에서 앞서 만든 Integration 이름을 입력합니다
4. Integration을 선택합니다
5. 확인 대화상자가 나타나면:
   - "이 통합에 [페이지 이름] 페이지에 대한 액세스 권한을 부여하시겠습니까?"
   - **"Confirm"** 또는 **"확인"**을 클릭합니다

**3-3. 연결 확인**

- 페이지 상단에 작은 알림이 표시됩니다: "Connected to [Integration 이름]"
- 또는 "⋯" 메뉴에서 "Connections"를 다시 열어보면 연결된 Integration이 표시됩니다

### 4. Database ID 확인

**4-1. URL에서 Database ID 찾기**

1. 데이터베이스 페이지를 엽니다
2. 브라우저 주소창의 URL을 확인합니다
3. URL 형식:
   ```
   https://www.notion.so/WORKSPACE_NAME/DATABASE_ID?v=VIEW_ID
   ```

**4-2. Database ID 복사**

- `?` 물음표 **앞**에 있는 32자의 영숫자 조합이 Database ID입니다
- 하이픈(`-`)이 포함되어 있을 수도 있고 없을 수도 있습니다 (둘 다 가능)

**예시:**

```
URL: https://www.notion.so/myworkspace/1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p?v=12345
Database ID: 1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p

또는

URL: https://www.notion.so/myworkspace/1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p?v=12345
Database ID: 1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p
```

### 5. 환경 변수 설정

**5-1. .env 파일 편집**

프로젝트 폴더의 `.env` 파일을 텍스트 에디터로 엽니다:

```bash
# VS Code 사용 시
code .env

# Vim 사용 시
vim .env

# 기본 에디터 사용 시
open .env
```

**5-2. 값 입력**

복사한 API Key와 Database ID를 입력합니다:

```bash
# Notion API Configuration
NOTION_API_KEY=ntn_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
NOTION_DATABASE_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Sync Configuration
SYNC_INTERVAL_MINUTES=30
OUTPUT_DIR=./synced_notes
```

**주의사항:**
- `NOTION_API_KEY`: `ntn_`으로 시작하는 긴 문자열
- `NOTION_DATABASE_ID`: 32자의 영숫자 (하이픈 포함/불포함 모두 가능)
- 따옴표 없이 직접 값을 입력합니다
- 앞뒤 공백이 없도록 주의합니다

## 사용 방법

### 기본 실행 (자동 동기화 모드)

```bash
python notion2md_sync.py
```

이 명령어는:
1. 즉시 첫 동기화를 실행합니다
2. 설정한 주기(기본 30분)마다 자동으로 동기화합니다
3. Ctrl+C를 누르면 종료됩니다

### 출력 예시

```
🚀 Notion Sync 시작
📊 데이터베이스 ID: 12345678901234567890123456789012
📁 출력 디렉토리: ./synced_notes
⏰ 동기화 주기: 30분마다

🔄 동기화 시작: 2025-12-02 10:00:00
📚 데이터베이스에서 페이지 가져오는 중...
✓ 42개의 페이지를 찾았습니다.
  [1/42] 처리 중: 프로젝트 A 회의록
  [2/42] 처리 중: 버그 수정 작업
  ...

✅ 동기화 완료: 42/42 페이지 성공
📁 저장 위치: /Users/jess.jang/Workspace/notion-sync/synced_notes

⏰ 스케줄러 시작: 30분마다 자동 동기화
   종료하려면 Ctrl+C를 누르세요.
```

## 설정 옵션

`.env` 파일에서 다음 항목들을 설정할 수 있습니다:

| 변수명 | 설명 | 기본값 |
|--------|------|--------|
| `NOTION_API_KEY` | Notion Integration API Key | (필수) |
| `NOTION_DATABASE_ID` | 동기화할 데이터베이스 ID | (필수) |
| `SYNC_INTERVAL_MINUTES` | 자동 동기화 주기 (분) | 30 |
| `OUTPUT_DIR` | 마크다운 파일 저장 경로 | ./synced_notes |

## 파일 이름 규칙

생성되는 마크다운 파일의 이름은 다음 형식을 따릅니다:

```
{페이지_제목}_{페이지_ID}.md
```

예시:
- `프로젝트_회의록_12ab34cd.md`
- `버그_수정_작업_56ef78gh.md`

## 백그라운드 실행 (선택사항)

프로그램을 백그라운드에서 지속적으로 실행하려면:

### macOS/Linux

```bash
nohup python notion_sync.py > sync.log 2>&1 &
```

종료하려면:
```bash
pkill -f notion2md_sync.py
```

### systemd 서비스 (Linux)

`/etc/systemd/system/notion-sync.service` 파일 생성:

```ini
[Unit]
Description=Notion Database Sync Service
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/notion-sync
ExecStart=/usr/bin/python3 /path/to/notion2md-sync/notion2md_sync.py
Restart=always

[Install]
WantedBy=multi-user.target
```

서비스 시작:
```bash
sudo systemctl enable notion-sync
sudo systemctl start notion-sync
sudo systemctl status notion-sync
```

## 문제 해결

### ❌ API Key 오류

**증상:**
```
❌ NOTION_API_KEY가 설정되지 않았습니다.
```

**해결 방법:**
1. `.env` 파일이 프로젝트 폴더에 존재하는지 확인
2. `.env` 파일을 열어서 `NOTION_API_KEY` 값이 입력되어 있는지 확인
3. API Key가 `ntn_`으로 시작하는지 확인
4. 앞뒤에 공백이나 따옴표가 없는지 확인

**올바른 형식:**
```bash
NOTION_API_KEY=ntn_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### ❌ Database ID 오류

**증상:**
```
❌ NOTION_DATABASE_ID가 설정되지 않았습니다.
```

**해결 방법:**
1. `.env` 파일에서 `NOTION_DATABASE_ID` 값이 `your_database_id_here`로 되어있는지 확인
2. 실제 Database ID로 교체해야 합니다
3. Database ID는 32자의 영숫자 조합입니다

**올바른 형식:**
```bash
NOTION_DATABASE_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### ❌ Permission 오류 (가장 흔한 오류!)

**증상:**
```
notion_client.errors.APIResponseError: Could not find database with ID: xxxxx.
Make sure the relevant pages and databases are shared with your integration.
```

**원인:**
Integration이 데이터베이스에 연결되어 있지 않습니다.

**해결 방법:**
1. Notion에서 해당 데이터베이스 페이지를 엽니다
2. 우측 상단 **"⋯"** (점 3개) 메뉴를 클릭
3. **"Add connections"** 또는 **"연결 추가"**를 선택
4. 생성한 Integration을 검색하여 선택
5. **"Confirm"** 클릭

**확인 방법:**
- 데이터베이스 페이지에서 "⋯" 메뉴 → "Connections"를 열면 연결된 Integration이 보여야 합니다

### ❌ 404 Not Found 오류

**증상:**
```
httpx.HTTPStatusError: Client error '404 Not Found'
```

**원인:**
1. Database ID가 잘못되었거나
2. Integration이 데이터베이스에 연결되어 있지 않습니다

**해결 방법:**
1. Database ID를 다시 확인:
   - Notion에서 데이터베이스 페이지 URL 확인
   - `?` 앞의 32자 ID 복사
   - `.env` 파일의 `NOTION_DATABASE_ID`에 정확히 입력
2. Integration 연결 확인 (위의 Permission 오류 해결 방법 참고)

### ❌ 401 Unauthorized 오류

**증상:**
```
notion_client.errors.APIResponseError: API token is invalid
```

**원인:**
API Key가 올바르지 않습니다.

**해결 방법:**
1. [Notion Integrations 페이지](https://www.notion.so/my-integrations)에서 Integration 선택
2. "Internal Integration Token"을 다시 확인
3. 필요시 새 토큰 생성 ("Regenerate secret")
4. `.env` 파일의 `NOTION_API_KEY`를 업데이트

### 🔧 한글 파일명 문제

**증상:**
파일명에서 특수문자가 제거되고 공백이 언더스코어로 변경됩니다.

**설명:**
이는 의도된 동작입니다. 다양한 OS(Windows, macOS, Linux)에서의 호환성을 위한 것입니다.

**예시:**
- Notion 페이지 제목: `프로젝트 A - 회의록 (2024)`
- 저장되는 파일명: `프로젝트_A_회의록_2024_12ab34cd.md`

### 🐛 기타 문제

**패키지 설치 오류:**
```bash
# Python 버전 확인 (3.7 이상 필요)
python3 --version

# pip 업그레이드
pip3 install --upgrade pip

# 패키지 재설치
pip3 install --force-reinstall -r requirements.txt
```

**권한 오류 (macOS/Linux):**
```bash
# 스크립트 실행 권한 부여
chmod +x notion2md_sync.py setup.sh
```

**여전히 문제가 해결되지 않는다면:**
1. 프로그램 실행 시 전체 오류 메시지를 복사
2. `.env` 파일 내용 확인 (API Key는 가리고)
3. Notion Integration 설정 확인
4. GitHub Issues에 문의

## AI와 함께 사용하기

동기화된 마크다운 파일들은 다음과 같은 방식으로 AI와 협업할 수 있습니다:

1. **Claude Code**: 프로젝트 폴더를 열고 동기화된 파일들을 참조
2. **ChatGPT**: 파일 내용을 복사하여 대화에 포함
3. **Cursor**: 로컬 파일로 코드베이스와 함께 작업
4. **VS Code Copilot**: 워크스페이스에서 자동으로 컨텍스트 활용

## 라이선스

MIT License

## 기여

이슈나 풀 리퀘스트는 언제든 환영합니다!
