#!/bin/bash

echo "🚀 Notion Sync 설치 시작"
echo ""

# Python 버전 확인
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3가 설치되어 있지 않습니다."
    echo "   https://www.python.org/downloads/ 에서 설치해주세요."
    exit 1
fi

echo "✓ Python 발견: $(python3 --version)"

# pip 확인
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3가 설치되어 있지 않습니다."
    exit 1
fi

echo "✓ pip 발견: $(pip3 --version)"
echo ""

# 가상환경 생성 (선택사항)
read -p "가상환경을 생성할까요? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 가상환경 생성 중..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✓ 가상환경 활성화됨"
fi

# 패키지 설치
echo ""
echo "📦 필요한 패키지 설치 중..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ 패키지 설치 완료"
else
    echo "❌ 패키지 설치 실패"
    exit 1
fi

# .env 파일 확인
echo ""
if [ ! -f .env ]; then
    echo "📝 .env 파일을 .env.example에서 복사합니다..."
    cp .env.example .env
    echo "⚠️  .env 파일을 편집하여 API 키와 Database ID를 입력해주세요!"
else
    echo "✓ .env 파일이 이미 존재합니다"
fi

# 실행 권한 부여
chmod +x notion2md_sync.py

echo ""
echo "✅ 설치 완료!"
echo ""
echo "다음 단계:"
echo "1. .env 파일을 편집하여 Notion API 정보를 입력하세요"
echo "2. python notion2md_sync.py 명령으로 실행하세요"
echo ""
echo "자세한 사용법은 README.md를 참고해주세요."
