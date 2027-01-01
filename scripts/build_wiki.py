from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from llm_wiki_common import add_root_arg, read_yaml_md, write_yaml_md

SYNTHESIS = {
    "2023-09-jeon-lee-eait-chatgpt": ["overviews/ai-language-education"],
    "2024-04-lee-jeon-system": ["overviews/genai-teacher-education"],
    "2024-05-jeon-lee-choi-ile": ["overviews/chatbots-language-learning"],
    "2024-05-jeon-lee-eait": ["overviews/chatbots-language-learning"],
    "2024-08-jeon-lee-ets": ["overviews/chatbots-language-learning"],
    "2024-09-05-jeon-lee-coronel-molina-elt": ["overviews/critical-ai-literacy"],
    "2024-11-05-lee-jeon-llt": ["overviews/genai-teacher-education"],
    "2025-03-lee-jeon-choe-tq": ["overviews/critical-ai-literacy", "overviews/genai-teacher-education"],
    "2025-04-genai-and-agency-eltj": ["overviews/genai-teacher-education"],
    "2025-08-29-jeon-et-al-applied-linguistics": ["overviews/critical-ai-literacy"],
    "20250909-seongyong-et-al-aral": ["overviews/critical-ai-literacy"],
    "20260115-jeon-et-al-literacy": ["overviews/critical-ai-literacy"],
    "20260131-lee-et-al-review-ile": ["overviews/ai-language-education"],
    "20260606-lee-jeon-llt": ["overviews/genai-teacher-education"],
    "20260905-lee-et-al-tesol-journal": ["overviews/ai-language-education"],
}

WIKI_KO = {
    "2023-09-jeon-lee-eait-chatgpt": ("생성형 AI와 ChatGPT를 영어교육에 도입할 때의 가능성과 교수·학습 설계 쟁점을 정리한 연구입니다.", "ChatGPT는 상호작용과 피드백을 지원할 수 있지만, 정확성·편향·교사 매개가 핵심 조건입니다."),
    "2024-04-lee-jeon-system": ("예비교사의 AI 활용과 교사 역할 변화를 체계적으로 검토한 연구입니다.", "AI는 교사를 대체하기보다 교사의 판단과 설계를 보완하는 방향으로 통합되어야 합니다."),
    "2024-05-jeon-lee-choi-ile": ("언어교육에서 AI 챗봇의 활용 가능성과 학습자 상호작용을 검토한 연구입니다.", "챗봇의 효과는 과업 설계, 피드백의 질, 학습자의 비판적 점검에 좌우됩니다."),
    "2024-05-jeon-lee-eait": ("영어교육에서 AI 도구를 활용하는 방식과 교육적 고려사항을 논의한 연구입니다.", "AI 활용은 학습 기회를 넓히지만 목표·평가·교사 지원과 함께 설계되어야 합니다."),
    "2024-08-jeon-lee-ets": ("영어 학습에서 생성형 AI와 챗봇의 적용을 검토하고 실천적 시사점을 제시한 연구입니다.", "개인화된 연습과 즉각적 상호작용이 장점이지만, 오류 검증과 윤리적 사용이 필요합니다."),
    "2024-09-05-jeon-lee-coronel-molina-elt": ("Global Englishes 관점에서 AI와 영어교육의 관계를 비판적으로 검토한 연구입니다.", "AI 출력은 특정 영어 규범을 재생산할 수 있으므로 다양한 영어와 화자 정체성을 반영해야 합니다."),
    "2024-11-05-lee-jeon-llt": ("언어교사교육에서 생성형 AI의 역할과 교사 전문성의 변화를 논의한 연구입니다.", "교사교육은 도구 사용법을 넘어 AI 결과를 평가하고 교육적으로 재구성하는 역량을 길러야 합니다."),
    "2025-03-lee-jeon-choe-tq": ("3D 메타버스 환경에서 AI 챗봇을 활용해 예비교사의 Global Englishes 인식을 높이는 방안을 탐색한 연구입니다.", "AI 챗봇과 몰입형 과업은 인식 확장을 지원할 수 있으나, 성찰적 안내와 맥락화가 필요합니다."),
    "2025-04-genai-and-agency-eltj": ("생성형 AI 시대의 교사 agency와 교육적 의사결정을 이론적으로 검토한 연구입니다.", "교사 agency는 AI를 수동적으로 수용하는 것이 아니라 목적에 맞게 선택·조정·거부하는 실천으로 나타납니다."),
    "2025-08-29-jeon-et-al-applied-linguistics": ("생성형 AI와 언어교육에서 비판적 문식성의 의미를 종합한 연구입니다.", "학습자는 AI의 출처·편향·대표성·소유권을 검토하고 출력을 맥락에 맞게 재구성해야 합니다."),
    "20250909-seongyong-et-al-aral": ("AI와 Global Englishes를 연결해 언어 다양성과 교육 실천의 쟁점을 검토한 연구입니다.", "AI 기반 언어활동은 표준 영어 중심성을 강화할 수 있으므로 다양한 언어 자원을 의도적으로 포함해야 합니다."),
    "20260115-jeon-et-al-literacy": ("AI 문식성 연구를 검토하고 언어학습 맥락에서 필요한 역량을 정리한 연구입니다.", "AI 문식성은 프롬프트 작성만이 아니라 평가·검증·윤리·전이까지 포함하는 복합적 역량입니다."),
    "20260131-lee-et-al-review-ile": ("언어교육 연구에서 생성형 AI의 활용과 연구 동향을 종합한 문헌고찰입니다.", "연구는 효율성과 개인화를 보고하지만, 장기 학습효과·공정성·교사 역할에 대한 검증은 더 필요합니다."),
    "20260606-lee-jeon-llt": ("언어교실에서 AI 활용과 교사·학습자 상호작용의 변화를 검토한 연구입니다.", "AI는 상호작용을 확장할 수 있지만 교사의 중재와 학습자 주도성이 교육적 성과를 결정합니다."),
    "20260905-lee-et-al-tesol-journal": ("영어교육에서 생성형 AI의 교육적 활용을 비판적으로 종합한 연구입니다.", "효과적인 통합에는 명확한 학습목표, 근거 기반 과업, 결과 검증, 윤리적·포용적 설계가 필요합니다."),
}


def wiki_language(root: Path) -> str:
    try:
        config = json.loads((root / "km-config.json").read_text(encoding="utf-8"))
        return str(config.get("wiki_language", "en")).lower()
    except (OSError, ValueError):
        return "en"


def build_wiki(root: Path, card: Path) -> Path:
    data, card_body = read_yaml_md(card)
    stem = data.get("stem") or card.stem
    wiki_path = root / "wiki" / f"{stem}.md"
    wiki_data = {
        "record_id": data.get("record_id", ""),
        "stem": stem,
        "metadata_status": data.get("metadata_status", "open"),
        "citation_key": data.get("citation_key", ""),
    }
    def section(name: str) -> str:
        match = re.search(rf"^## {re.escape(name)}\s*$([\s\S]*?)(?=^## |^# |\Z)", card_body, re.MULTILINE)
        return re.sub(r"\s+", " ", match.group(1)).strip() if match else ""

    one_sentence = section("One-sentence Summary")
    findings = section("Findings")
    labels = ("요약", "핵심 결과", "연결된 종합 페이지", "메모", "관련 종합 페이지", "상세 요약 카드", "전체 추출 원문") if wiki_language(root) == "ko" else ("Summary", "Key Findings", "Synthesis Links", "Notes", "related synthesis", "detailed summary and evidence", "full parsed text")
    if wiki_language(root) == "ko" and stem in WIKI_KO:
        one_sentence, findings = WIKI_KO[stem]
    synthesis = SYNTHESIS.get(stem, [])
    synthesis_links = "\n".join(f"- [[{target}|{labels[4]}]]" for target in synthesis)
    body = f"""# {data.get("title") or stem}

- Card: [[../cards/{stem}|summary card]]
- Source: [[../sources/{stem}|parsed source]]
- Bibliography key: `@{data.get("citation_key", "")}`
- Metadata status: `{data.get("metadata_status", "open")}`

## {labels[0]}

{one_sentence or "Summary pending."}

## {labels[1]}

{findings or "Findings pending."}

## {labels[2]}

- Card: [[../cards/{stem}|{labels[5]}]]
- Source: [[../sources/{stem}|{labels[6]}]]
{synthesis_links}

## {labels[3]}

{"이 문서는 탐색과 종합을 위한 위키 노드입니다. 상세한 근거와 주장은 영어 카드와 source에서 확인합니다." if wiki_language(root) == "ko" else "This node is a navigation and synthesis layer. Detailed claims belong in the card and source."}
"""
    write_yaml_md(wiki_path, wiki_data, body)
    return wiki_path


def main() -> int:
    parser = argparse.ArgumentParser()
    add_root_arg(parser)
    parser.add_argument("card")
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path.cwd().resolve()
    print(build_wiki(root, Path(args.card).resolve()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
