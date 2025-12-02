#!/usr/bin/env python3
"""
Notion Database to Markdown Sync Tool
동기화할 Notion 데이터베이스의 페이지들을 로컬 마크다운 파일로 저장합니다.
"""

import os
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

from notion_client import Client
from dotenv import load_dotenv
import schedule
import time

# 환경 변수 로드
load_dotenv()

# 설정
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./synced_notes")
SYNC_INTERVAL = int(os.getenv("SYNC_INTERVAL_MINUTES", "30"))


class NotionToMarkdown:
    """Notion 페이지를 마크다운으로 변환하는 클래스"""

    def __init__(self, api_key: str):
        self.client = Client(auth=api_key)

    def get_database_pages(self, database_id: str) -> List[Dict[str, Any]]:
        """데이터베이스의 모든 페이지 가져오기"""
        results = []
        has_more = True
        start_cursor = None

        print(f"📚 데이터베이스에서 페이지 가져오는 중...")

        while has_more:
            response = self.client.databases.query(
                database_id=database_id,
                start_cursor=start_cursor
            )
            results.extend(response["results"])
            has_more = response["has_more"]
            start_cursor = response.get("next_cursor")

        print(f"✓ {len(results)}개의 페이지를 찾았습니다.")
        return results

    def get_page_title(self, page: Dict[str, Any]) -> str:
        """페이지 제목 추출"""
        properties = page.get("properties", {})

        # 'Name' 또는 'Title' 속성에서 제목 찾기
        for prop_name, prop_value in properties.items():
            if prop_value["type"] == "title":
                title_list = prop_value.get("title", [])
                if title_list:
                    return "".join([t.get("plain_text", "") for t in title_list])

        return "Untitled"

    def extract_property_value(self, prop_value: Dict[str, Any]) -> str:
        """Notion 속성 값을 문자열로 변환"""
        prop_type = prop_value.get("type", "")

        try:
            if prop_type == "title":
                title_list = prop_value.get("title", [])
                return "".join([t.get("plain_text", "") for t in title_list])

            elif prop_type == "rich_text":
                text_list = prop_value.get("rich_text", [])
                return "".join([t.get("plain_text", "") for t in text_list])

            elif prop_type == "number":
                num = prop_value.get("number")
                return str(num) if num is not None else ""

            elif prop_type == "select":
                select = prop_value.get("select")
                return select.get("name", "") if select else ""

            elif prop_type == "multi_select":
                multi_select = prop_value.get("multi_select", [])
                return ", ".join([item.get("name", "") for item in multi_select])

            elif prop_type == "date":
                date_obj = prop_value.get("date")
                if date_obj:
                    start = date_obj.get("start", "")
                    end = date_obj.get("end")
                    if end:
                        return f"{start} → {end}"
                    return start
                return ""

            elif prop_type == "checkbox":
                return "✅" if prop_value.get("checkbox", False) else "❌"

            elif prop_type == "url":
                return prop_value.get("url", "")

            elif prop_type == "email":
                return prop_value.get("email", "")

            elif prop_type == "phone_number":
                return prop_value.get("phone_number", "")

            elif prop_type == "status":
                status = prop_value.get("status")
                return status.get("name", "") if status else ""

            elif prop_type == "people":
                people = prop_value.get("people", [])
                names = []
                for person in people:
                    if person.get("name"):
                        names.append(person["name"])
                return ", ".join(names)

            elif prop_type == "files":
                files = prop_value.get("files", [])
                file_names = []
                for file in files:
                    if file.get("name"):
                        file_names.append(file["name"])
                return ", ".join(file_names)

            elif prop_type == "relation":
                # Relation은 ID만 표시
                relations = prop_value.get("relation", [])
                return f"{len(relations)} related items" if relations else ""

            elif prop_type == "formula":
                formula = prop_value.get("formula", {})
                formula_type = formula.get("type", "")
                if formula_type == "string":
                    return formula.get("string", "")
                elif formula_type == "number":
                    num = formula.get("number")
                    return str(num) if num is not None else ""
                elif formula_type == "boolean":
                    return "✅" if formula.get("boolean", False) else "❌"
                elif formula_type == "date":
                    date_obj = formula.get("date")
                    return date_obj.get("start", "") if date_obj else ""
                return ""

            elif prop_type == "rollup":
                rollup = prop_value.get("rollup", {})
                rollup_type = rollup.get("type", "")
                if rollup_type == "number":
                    num = rollup.get("number")
                    return str(num) if num is not None else ""
                elif rollup_type == "array":
                    return f"{len(rollup.get('array', []))} items"
                return ""

            elif prop_type == "created_time":
                return prop_value.get("created_time", "")

            elif prop_type == "last_edited_time":
                return prop_value.get("last_edited_time", "")

            elif prop_type == "created_by":
                user = prop_value.get("created_by", {})
                return user.get("name", user.get("id", ""))

            elif prop_type == "last_edited_by":
                user = prop_value.get("last_edited_by", {})
                return user.get("name", user.get("id", ""))

            else:
                return f"[{prop_type}]"

        except Exception as e:
            return f"[Error: {str(e)}]"

    def get_page_properties(self, page: Dict[str, Any]) -> Dict[str, str]:
        """페이지의 모든 속성 추출"""
        properties = page.get("properties", {})
        extracted_props = {}

        for prop_name, prop_value in properties.items():
            # Title은 따로 처리하므로 제외
            if prop_value.get("type") != "title":
                value = self.extract_property_value(prop_value)
                if value:  # 값이 있는 경우만 포함
                    extracted_props[prop_name] = value

        return extracted_props

    def get_page_content(self, page_id: str) -> List[Dict[str, Any]]:
        """페이지의 블록 컨텐츠 가져오기"""
        blocks = []
        has_more = True
        start_cursor = None

        while has_more:
            response = self.client.blocks.children.list(
                block_id=page_id,
                start_cursor=start_cursor
            )
            blocks.extend(response["results"])
            has_more = response["has_more"]
            start_cursor = response.get("next_cursor")

        return blocks

    def block_to_markdown(self, block: Dict[str, Any], indent_level: int = 0) -> str:
        """Notion 블록을 마크다운으로 변환"""
        block_type = block.get("type", "")
        indent = "  " * indent_level

        # 텍스트 추출 헬퍼 함수
        def extract_text(rich_text_array):
            if not rich_text_array:
                return ""
            text = ""
            for rt in rich_text_array:
                content = rt.get("plain_text", "")
                annotations = rt.get("annotations", {})

                if annotations.get("bold"):
                    content = f"**{content}**"
                if annotations.get("italic"):
                    content = f"*{content}*"
                if annotations.get("code"):
                    content = f"`{content}`"
                if annotations.get("strikethrough"):
                    content = f"~~{content}~~"

                # 링크 처리
                if rt.get("href"):
                    content = f"[{content}]({rt['href']})"

                text += content
            return text

        try:
            if block_type == "paragraph":
                text = extract_text(block["paragraph"].get("rich_text", []))
                return f"{indent}{text}\n\n"

            elif block_type == "heading_1":
                text = extract_text(block["heading_1"].get("rich_text", []))
                return f"{indent}# {text}\n\n"

            elif block_type == "heading_2":
                text = extract_text(block["heading_2"].get("rich_text", []))
                return f"{indent}## {text}\n\n"

            elif block_type == "heading_3":
                text = extract_text(block["heading_3"].get("rich_text", []))
                return f"{indent}### {text}\n\n"

            elif block_type == "bulleted_list_item":
                text = extract_text(block["bulleted_list_item"].get("rich_text", []))
                return f"{indent}- {text}\n"

            elif block_type == "numbered_list_item":
                text = extract_text(block["numbered_list_item"].get("rich_text", []))
                return f"{indent}1. {text}\n"

            elif block_type == "to_do":
                text = extract_text(block["to_do"].get("rich_text", []))
                checked = block["to_do"].get("checked", False)
                checkbox = "[x]" if checked else "[ ]"
                return f"{indent}- {checkbox} {text}\n"

            elif block_type == "toggle":
                text = extract_text(block["toggle"].get("rich_text", []))
                return f"{indent}<details><summary>{text}</summary>\n\n"

            elif block_type == "code":
                code_text = extract_text(block["code"].get("rich_text", []))
                language = block["code"].get("language", "")
                return f"{indent}```{language}\n{code_text}\n```\n\n"

            elif block_type == "quote":
                text = extract_text(block["quote"].get("rich_text", []))
                return f"{indent}> {text}\n\n"

            elif block_type == "divider":
                return f"{indent}---\n\n"

            elif block_type == "callout":
                text = extract_text(block["callout"].get("rich_text", []))
                icon = block["callout"].get("icon", {})
                emoji = ""
                if icon.get("type") == "emoji":
                    emoji = icon.get("emoji", "")
                return f"{indent}> {emoji} {text}\n\n"

            else:
                # 지원하지 않는 블록 타입
                return f"{indent}<!-- Unsupported block type: {block_type} -->\n\n"

        except Exception as e:
            return f"{indent}<!-- Error processing block: {str(e)} -->\n\n"

    def page_to_markdown(self, page: Dict[str, Any]) -> str:
        """페이지 전체를 마크다운으로 변환"""
        page_id = page["id"]
        title = self.get_page_title(page)

        # 메타데이터
        created_time = page.get("created_time", "")
        last_edited_time = page.get("last_edited_time", "")

        markdown = f"# {title}\n\n"
        markdown += f"---\n\n"

        # 기본 메타데이터
        markdown += f"**Created:** {created_time}\n\n"
        markdown += f"**Last Edited:** {last_edited_time}\n\n"
        markdown += f"**Notion URL:** https://notion.so/{page_id.replace('-', '')}\n\n"

        # 데이터베이스 속성들 추가
        properties = self.get_page_properties(page)
        if properties:
            markdown += f"\n### Properties\n\n"
            for prop_name, prop_value in properties.items():
                markdown += f"**{prop_name}:** {prop_value}\n\n"

        markdown += f"---\n\n"

        # 페이지 컨텐츠
        blocks = self.get_page_content(page_id)
        for block in blocks:
            markdown += self.block_to_markdown(block)

        return markdown

    def sanitize_filename(self, filename: str) -> str:
        """파일명으로 사용할 수 없는 문자 제거"""
        # 특수문자 제거 및 공백을 언더스코어로 변경
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        filename = filename.replace(' ', '_')
        return filename[:200]  # 파일명 길이 제한

    def sync_database(self, database_id: str, output_dir: str):
        """데이터베이스를 로컬 마크다운 파일로 동기화"""
        print(f"\n🔄 동기화 시작: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # 출력 디렉토리 생성
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        # 페이지 가져오기
        pages = self.get_database_pages(database_id)

        # 각 페이지를 마크다운으로 변환하여 저장
        success_count = 0
        for i, page in enumerate(pages, 1):
            try:
                title = self.get_page_title(page)
                print(f"  [{i}/{len(pages)}] 처리 중: {title}")

                markdown_content = self.page_to_markdown(page)

                # 파일명 생성 (제목 + 페이지 ID)
                safe_title = self.sanitize_filename(title)
                page_id = page["id"].replace("-", "")[:8]
                filename = f"{safe_title}_{page_id}.md"
                filepath = Path(output_dir) / filename

                # 파일 저장
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(markdown_content)

                success_count += 1

            except Exception as e:
                print(f"  ❌ 오류 발생: {title} - {str(e)}")

        print(f"\n✅ 동기화 완료: {success_count}/{len(pages)} 페이지 성공")
        print(f"📁 저장 위치: {Path(output_dir).absolute()}\n")


def main():
    """메인 함수"""
    # 설정 확인
    if not NOTION_API_KEY:
        print("❌ NOTION_API_KEY가 설정되지 않았습니다. .env 파일을 확인해주세요.")
        return

    if not NOTION_DATABASE_ID or NOTION_DATABASE_ID == "your_database_id_here":
        print("❌ NOTION_DATABASE_ID가 설정되지 않았습니다. .env 파일을 확인해주세요.")
        print("\n📖 데이터베이스 ID 찾는 방법:")
        print("   1. Notion에서 데이터베이스 페이지를 엽니다")
        print("   2. URL을 확인합니다: https://notion.so/workspace/DATABASE_ID?v=...")
        print("   3. DATABASE_ID 부분을 복사하여 .env 파일에 입력합니다")
        return

    # NotionToMarkdown 인스턴스 생성
    syncer = NotionToMarkdown(NOTION_API_KEY)

    # 첫 동기화 실행
    print(f"🚀 Notion Sync 시작")
    print(f"📊 데이터베이스 ID: {NOTION_DATABASE_ID}")
    print(f"📁 출력 디렉토리: {OUTPUT_DIR}")
    print(f"⏰ 동기화 주기: {SYNC_INTERVAL}분마다")

    syncer.sync_database(NOTION_DATABASE_ID, OUTPUT_DIR)

    # 주기적 동기화 스케줄 설정
    schedule.every(SYNC_INTERVAL).minutes.do(
        syncer.sync_database,
        database_id=NOTION_DATABASE_ID,
        output_dir=OUTPUT_DIR
    )

    print(f"⏰ 스케줄러 시작: {SYNC_INTERVAL}분마다 자동 동기화")
    print("   종료하려면 Ctrl+C를 누르세요.\n")

    # 스케줄러 실행
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 동기화 종료")


if __name__ == "__main__":
    main()
