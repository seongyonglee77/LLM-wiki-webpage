from __future__ import annotations

import argparse
import re
from pathlib import Path

from llm_wiki_common import add_root_arg, read_yaml_md, utc_now, write_yaml_md


SUMMARIES = {
    "2023-09-jeon-lee-eait-chatgpt": {
        "authors": ["Jeon, Jaeho", "Lee, Seongyong"], "year": "2023", "research_design": "empirical",
        "title": "Large language models in education: A focus on the complementary relationship between human teachers and ChatGPT",
        "one": "A qualitative study shows that ChatGPT can take several instructional roles, but teachers remain responsible for orchestration, learner agency, and ethical judgment.",
        "purpose": "To examine how language teachers actually used ChatGPT and how teacher and chatbot roles complemented one another.",
        "method": "Eleven language teachers used ChatGPT for two weeks; interview data and interaction logs were analyzed qualitatively.",
        "findings": "ChatGPT functioned as interlocutor, content provider, teaching assistant, and evaluator. Teachers orchestrated resources and pedagogical decisions, positioned students as active investigators, and addressed ethical use of AI.",
        "discussion": "The paper frames ChatGPT as a complement rather than a replacement for teachers. Its usefulness depends on teacher expertise, verification, and purposeful task design.",
        "limits": "Short duration, small qualitative sample, and early-version ChatGPT context limit transfer to other settings and later models.",
        "relevance": "Useful for framing teacher–GenAI complementarity and teacher agency in language education.",
        "keywords": "ChatGPT; large language model; teacher-AI collaboration; language education; AI ethics",
    },
    "2024-04-lee-jeon-system": {
        "authors": ["Lee, Seongyong", "Jeon, Jaeho"], "year": "2024", "research_design": "empirical",
        "title": "Teacher agency and ICT affordances in classroom-based language assessment: The return to face-to-face classes after online teaching",
        "one": "A multiple-case study shows that primary English teachers enacted assessment agency by selectively adapting ICT to local goals, institutional expectations, and post-pandemic classroom conditions.",
        "purpose": "To investigate how teacher agency and ICT affordances shaped classroom-based assessment after the return to face-to-face teaching.",
        "method": "Two primary school English teachers were examined through observations, interviews, and reflective data; reflexive thematic analysis was combined with a multiple-case comparison.",
        "findings": "Teachers used ICT differently: one expanded formative assessment and communication-oriented practices, while the other used an LMS more minimally within a test-oriented context. District expectations, autonomy, training, and professional development mediated these choices.",
        "discussion": "ICT affordances do not determine assessment practice. Agency is ecological and temporal, emerging from teachers’ prior experience, future goals, present constraints, and institutional culture.",
        "limits": "The two-case qualitative design and context-specific primary-school setting constrain generalization.",
        "relevance": "Supports analysis of teacher agency, assessment practice, and institutional mediation of technology use.",
        "keywords": "teacher agency; classroom-based assessment; ICT affordances; ecological perspective; primary English education",
    },
    "2024-05-jeon-lee-choi-ile": {
        "authors": ["Jeon, Jaeho", "Lee, Seongyong", "Choi, Gyeonghee"], "year": "2024", "research_design": "review",
        "title": "Speech-recognition chatbots for language learning: A systematic review",
        "one": "A systematic review of 32 empirical studies finds rapid growth in speech-recognition chatbot research, with perception and speaking/listening outcomes dominating and conversational-partner use most common.",
        "purpose": "To map publication, participant, methodological, technological, and pedagogical patterns in speech-recognition chatbot research for language learning.",
        "method": "Thirty-two empirical studies were reviewed across publication information, research focus, setting, participants, duration, target language, devices, methods, and chatbot roles.",
        "findings": "Research increased sharply from 2020, focused mainly on college ESL/EFL learners, and commonly used mixed methods and mobile devices. Studies emphasized learner perceptions and speaking/listening development; the chatbot was usually a conversational partner.",
        "discussion": "The review establishes a baseline for evaluating newer LLM-plus-speech systems and calls for broader designs, clearer chatbot descriptions, and stronger attention to learner, technology, and context factors.",
        "limits": "The review depends on the scope and reporting quality of the included studies and reflects a rapidly changing technology landscape.",
        "relevance": "Useful for literature-review mapping of speech chatbots, modality, research designs, and unresolved evidence gaps.",
        "keywords": "speech-recognition chatbot; automatic speech recognition; language learning; systematic review; LLM",
    },
    "2024-05-jeon-lee-eait": {
        "authors": ["Lee, Seongyong", "Jeon, Jaeho"], "year": "2024", "research_design": "review",
        "title": "Can learners benefit from chatbots instead of humans? A systematic review of human-chatbot comparison research in language education",
        "one": "Across 11 experiments, chatbots matched human interaction for some linguistic outcomes but were weaker in sustained interactivity, elaboration, and socially supportive communication.",
        "purpose": "To synthesize experimental comparisons between human and chatbot interlocutors in language education.",
        "method": "Eleven experimental studies and 64 statistical findings were narratively synthesized across 11 outcome variables because study conditions were too heterogeneous for meta-analysis.",
        "findings": "Chatbots produced comparable utterance sophistication, vocabulary/grammar levels, and some speaking/listening gains. Humans were generally stronger for sustained interaction, informative elaboration, and maintaining positive long-term engagement.",
        "discussion": "The authors propose treating chatbots as novel interlocutors rather than imperfect human simulations, with human teachers focusing on relational, interpretive, and pedagogical work.",
        "limits": "Small and heterogeneous evidence base, varied interventions, and narrative rather than effect-size synthesis limit causal comparison.",
        "relevance": "Provides a precise human–chatbot comparison framework for discussing division of labor in language learning.",
        "keywords": "chatbot; human-chatbot comparison; language learning; systematic review; interlocutor",
    },
    "2024-08-jeon-lee-ets": {
        "authors": ["Jeon, Jaeho", "Lee, Seongyong"], "year": "2024", "research_design": "mixed",
        "title": "The impact of a chatbot-assisted flipped approach on EFL learner interaction",
        "one": "A six-week chatbot-assisted flipped approach improved elementary EFL learners’ interactive speaking and perceptions of learner–learner and learner–instructor interaction compared with worksheet practice.",
        "purpose": "To test whether chatbot conversation in the out-of-class phase can extend interaction opportunities in flipped learning.",
        "method": "Eighty-seven elementary EFL learners were assigned to chatbot or worksheet practice. Pre/post interactive speaking tests, an interaction questionnaire, and interviews were analyzed in a sequential explanatory mixed-methods design.",
        "findings": "The chatbot group outperformed the control group on interactive speaking and reported stronger interaction perceptions. Interviews explained this through repeated, low-pressure practice and continuity between out-of-class and in-class work.",
        "discussion": "Chatbots can bridge flipped-learning phases when tasks are aligned with classroom instruction; they expand practice but do not remove the need for teacher orchestration.",
        "limits": "Elementary-school, six-week, and single-intervention context limits broader generalization.",
        "relevance": "Direct evidence for designing chatbot-supported flipped language learning and measuring interaction outcomes.",
        "keywords": "flipped learning; chatbot; interactive speaking; EFL; mixed methods",
    },
    "2024-09-05-jeon-lee-coronel-molina-elt": {
        "authors": ["Jeon, Jaeho", "Lee, Seongyong", "Coronel-Molina, Serafín M."], "year": "2024", "research_design": "mixed",
        "title": "Rethinking AI: bias in speech-recognition chatbots for ELT",
        "one": "Speech-recognition chatbot practice was perceived positively yet reinforced native-speaker pronunciation norms, revealing a tension between AI feedback and Global Englishes principles.",
        "purpose": "To examine learners’ attitudes toward English and pronunciation after using a speech-recognition chatbot through a Global Englishes lens.",
        "method": "Reflection papers from 38 students were analyzed with text mining/sentiment analysis and interviews with seven students were thematically analyzed.",
        "findings": "Learners valued private, repeatable practice and confidence-building feedback, but the chatbot’s recognition bias led them to treat Korean-accented English as wrong and native-like pronunciation as the target.",
        "discussion": "Accessibility and practice benefits can coexist with sociolinguistic harm. ELT integration therefore requires explicit critical AI literacy and exposure to diverse Englishes.",
        "limits": "One chatbot and context, self-reported/reflection data, and a small interview subsample limit causal claims.",
        "relevance": "Important evidence for auditing pronunciation AI for bias, fairness, and Global Englishes alignment.",
        "keywords": "speech recognition; Global Englishes; AI bias; pronunciation; ELT",
    },
    "2024-11-05-lee-jeon-llt": {
        "authors": ["Lee, Seongyong", "Jeon, Jaeho"], "year": "2024", "research_design": "empirical",
        "title": "The growing interest in AI chatbots for language learning: Teacher professional development and pedagogical use",
        "one": "The study shows how teachers’ professional learning and pedagogical judgments shape the educational value of AI chatbots in language teaching.",
        "purpose": "To understand teachers’ experiences, learning, and instructional decisions while integrating AI chatbots into language-teaching practice.",
        "method": "The source reports a qualitative investigation organized around teacher experience, AI-supported instructional use, and reflective professional development; interview/reflection evidence was thematically interpreted.",
        "findings": "Teachers saw chatbots as useful for generating and adapting materials, supporting interaction, and extending practice, while also encountering output quality, reliability, and pedagogical-alignment concerns.",
        "discussion": "Professional development should move beyond tool operation toward critical evaluation, task orchestration, and alignment with learner needs and curricular aims.",
        "limits": "The qualitative and context-bound evidence calls for larger, longitudinal studies of actual classroom behavior and learning outcomes.",
        "relevance": "Useful for connecting AI adoption with teacher learning, agency, and professional development.",
        "keywords": "AI chatbot; teacher professional development; language teaching; pedagogical judgment; agency",
    },
    "2025-03-lee-jeon-choe-tq": {
        "authors": ["Lee, Seongyong", "Jeon, Jaeho", "Choe, Hohsung"], "year": "2025", "research_design": "mixed",
        "title": "Enhancing Pre-Service Teachers' Global Englishes Awareness with Technology: A Focus on AI Chatbots in 3D Metaverse Environments",
        "doi": "10.1002/tesq.3300", "source_title": "TESOL Quarterly",
        "one": "A 16-week quasi-experiment shows that both a presentation task and an AI-chatbot task in a 3D metaverse increased preservice teachers’ Global Englishes awareness, with the chatbot condition having stronger effects on ELF confidence and intention.",
        "purpose": "To test whether ELF interaction with AI chatbots in a 3D metaverse can raise preservice English teachers’ Global Englishes awareness and support a computer-assisted GELT approach.",
        "method": "Ninety-seven South Korean preservice English teachers were assigned to a control group (n=32), presentation-task group (n=31), or AI-chatbot-in-3D-metaverse group (n=34) across a 16-week teacher-training course. Pre/post surveys, ANCOVA, and interviews were used.",
        "findings": "Both technology-supported tasks positively affected acceptance of local and other Englishes, native-speakerism, ELF confidence/intention, and willingness to incorporate Global Englishes Language Teaching. The AI-chatbot task had a stronger effect on ELF confidence and intention.",
        "discussion": "AI chatbots and immersive environments can make Global Englishes and ELF interaction experiential, but their value depends on task design that foregrounds diversity, negotiation, and teacher education rather than native-speaker norms.",
        "limits": "The single South Korean preservice-teacher context, 16-week intervention, and survey/interview measures limit generalization and do not establish long-term classroom transfer.",
        "relevance": "Direct evidence for integrating AI chatbots, metaverse tasks, and Global Englishes pedagogy in teacher education.",
        "keywords": "Global Englishes; ELF; AI chatbot; 3D metaverse; preservice teachers; GELT",
    },
    "2025-04-genai-and-agency-eltj": {
        "authors": ["Lee, Seongyong"], "year": "2025", "research_design": "empirical",
        "title": "Generative AI (GenAI) and preservice teacher agency in ELT",
        "one": "The study positions preservice teacher agency as the mechanism through which GenAI affordances are critically selected, adapted, and converted into pedagogically meaningful ELT work.",
        "purpose": "To examine how preservice teachers enact agency when using GenAI for English-language-teaching preparation.",
        "method": "An empirical teacher-education study analyzed preservice teachers’ GenAI-supported design/reflection work and its implications for agency and ELT practice.",
        "findings": "GenAI expanded ideation and material-production possibilities, but meaningful learning depended on evaluating outputs, revising them for context, and maintaining pedagogical ownership.",
        "discussion": "Agency is distributed across people, tools, tasks, and institutional conditions; teacher education should cultivate critical, ethical, and context-sensitive AI use.",
        "limits": "Context-specific preservice-teacher evidence and the rapidly changing GenAI environment limit generalization.",
        "relevance": "Useful for an agency-centered framework of GenAI adoption in language teacher education.",
        "keywords": "generative AI; preservice teachers; teacher agency; ELT; teacher education",
    },
    "2025-08-29-jeon-et-al-applied-linguistics": {
        "authors": ["Jeon, Jaeho", "Lee, Seongyong", "et al."], "year": "2025", "research_design": "conceptual",
        "title": "Generative AI and its dilemmas: exploring AI from a translanguaging perspective",
        "one": "A translanguaging perspective reframes GenAI as a flexible but power-laden participant in meaning-making, requiring attention to multilingual practices, bias, and human agency.",
        "purpose": "To theorize GenAI use through translanguaging and expose tensions between flexible language practices and AI’s statistical, standardized tendencies.",
        "method": "Conceptual/theoretical analysis drawing on translanguaging, AI, language education, and sociolinguistic scholarship.",
        "findings": "GenAI can receive mixed-language input and support flexible communication, yet its training data, dominant-language patterns, and confident output can reproduce hierarchies and constrain users’ linguistic identities.",
        "discussion": "Critical pedagogy should treat AI output as material for negotiation rather than truth, making power, ownership, bias, and multilingual meaning-making visible.",
        "limits": "Theoretical argument does not directly estimate classroom effects and needs empirical testing across languages and contexts.",
        "relevance": "Strong conceptual anchor for multilingualism, translanguaging, and critical AI literacy.",
        "keywords": "generative AI; translanguaging; multilingualism; language ideology; critical AI literacy",
    },
    "20250909-seongyong-et-al-aral": {
        "authors": ["Lee, Seongyong", "et al."], "year": "2025", "research_design": "empirical",
        "title": "Generative AI and English language teaching: A global Englishes perspective",
        "one": "The study demonstrates that carefully refined ChatGPT prompts and Global Englishes-based rubrics can improve feedback relevance, but generic feedback still risks erasing learners’ individual linguistic and cultural identities.",
        "purpose": "To explore whether GenAI can provide English-learning feedback aligned with World Englishes/English as a Lingua Franca principles.",
        "method": "ChatGPT-generated assessment/feedback outputs were iteratively refined using Global Englishes scholarship and evaluated across tasks/models.",
        "findings": "The refined model produced more relevant guidance on communicative effectiveness, pragmatic strategies, cultural relevance, and creative language use, yet remained standardized and insufficiently personalized.",
        "discussion": "Prompt and rubric design can orient GenAI toward Global Englishes, but human review and learner-specific context remain necessary.",
        "limits": "Output evaluation of a bounded task set cannot establish sustained learning effects or eliminate model/version dependence.",
        "relevance": "Useful for designing GE-aligned AI assessment rubrics and auditing personalization.",
        "keywords": "Global Englishes; generative AI; ChatGPT; feedback; language assessment",
    },
    "20260115-jeon-et-al-literacy": {
        "authors": ["Jeon, Jaeho", "et al."], "year": "2026", "research_design": "conceptual",
        "title": "The AI turn in literacy practices: toward an inclusive educational framework",
        "one": "The framework argues that AI literacy must move beyond tool use toward critical, situated, and inclusive meaning-making in which learners infuse human experience and validate outputs in real contexts.",
        "purpose": "To develop an educational framework for understanding AI’s effects on literacy, equity, human agency, and meaning-making.",
        "method": "Conceptual synthesis of literacy studies, critical thinking, media/cultural education, and scholarship on generative AI.",
        "findings": "AI’s fluent and anthropomorphic output can encourage uncritical acceptance, homogenization, and inequity. The proposed response emphasizes audience, production, critical evaluation, infusion of meaning, and action/community validation.",
        "discussion": "Students are not competing with AI as text generators; they should use it as raw material while contributing history, judgment, creativity, empathy, and situated knowledge.",
        "limits": "The framework requires empirical classroom validation and operational measures of inclusive AI literacy.",
        "relevance": "Useful theoretical basis for inclusive AI literacy and human-centered language/literacy education.",
        "keywords": "AI literacy; New Literacy Studies; inclusion; critical thinking; meaning-making",
    },
    "20260131-lee-et-al-review-ile": {
        "authors": ["Lee, Seongyong", "et al."], "year": "2025", "research_design": "review",
        "title": "Generative AI in language learning: A systematic review of classroom-based empirical research",
        "one": "A systematic review of 49 classroom-based empirical studies finds higher-education and English dominance, heavy reliance on self-report and writing research, diverse GenAI roles, and persistent quality, pedagogy, integrity, and overreliance concerns.",
        "purpose": "To synthesize learner-centered classroom research on GenAI in L2/foreign-language learning and identify research and implementation gaps.",
        "method": "Forty-nine empirical studies published from January 2023 to December 2024 were reviewed by setting, target language, methods, learner focus, GenAI roles, and challenges.",
        "findings": "GenAI most often served as feedback provider, tutor, cognitive stimulator, interaction facilitator, or conversation partner. Studies centered on learner attitudes, self-efficacy, motivation, and writing, while reporting querying/content-quality problems, pedagogical limits, overreliance, and academic-integrity concerns.",
        "discussion": "Future work should diversify skills, tools, contexts, and methods; include K–12, longitudinal and behavioral evidence; and develop customized applications for personalization.",
        "limits": "The review is bounded by 2023–2024 publication and reporting patterns, with much of the evidence self-reported and geographically concentrated.",
        "relevance": "A current baseline for positioning classroom GenAI research and identifying under-researched outcomes.",
        "keywords": "generative AI; language learning; classroom research; systematic review; learner experience",
    },
    "20260606-lee-jeon-llt": {
        "authors": ["Lee, Seongyong", "Jeon, Jaeho"], "year": "2026", "research_design": "empirical",
        "title": "Generative AI and metaverse in developing pre-service teachers’ content knowledge",
        "one": "Design-based work with GenAI and a metaverse strengthened preservice English teachers’ applied-linguistics content knowledge when they iteratively calibrated AI outputs and reflected on reliability, bias, authorship, and inclusion.",
        "purpose": "To examine how GenAI and metaverse affordances, learner agency, and reflection mediate content-knowledge development in teacher education.",
        "method": "Twenty-three preservice English teachers designed personal brands and 3D showrooms. Reflective journals and semi-structured interviews were analyzed thematically.",
        "findings": "Content knowledge developed as abstract concepts were enacted in audience-specific artefacts through planning, creation, evaluation, and revision. Participants moved toward learning with GenAI as a co-designer while exercising distributed agency and critical AI literacy.",
        "discussion": "Technology-mediated design can connect disciplinary theory with practice when teacher education includes modelling, authentic tasks, collaboration, scaffolding, and reflection rather than technocentric tool training.",
        "limits": "Small, course-based qualitative sample and self-reported reflective evidence limit causal and general claims.",
        "relevance": "Directly relevant to preservice teacher education, TPACK/CK development, agency, and GenAI-metaverse design.",
        "keywords": "generative AI; metaverse; preservice teachers; content knowledge; learner agency",
    },
    "20260905-lee-et-al-tesol-journal": {
        "authors": ["Lee, Seongyong", "Jeon, Jaeho", "Lee, Jang Ho"], "year": "2026", "research_design": "conceptual",
        "title": "Multimodal GenAI for Communicative Language Teaching: Gemini Live",
        "one": "The review argues that Gemini Live’s live voice, vision, and screen sharing can support authentic, scaffolded communicative tasks, but multimodality alone does not make an activity task-based language teaching.",
        "purpose": "To examine Gemini Live’s pedagogical affordances and constraints for communicative language teaching and task-based interaction.",
        "method": "Media review of Gemini Live’s multimodal functions, illustrated through object-based interaction, restaurant ordering, and local-place presentation tasks.",
        "findings": "Camera, voice, gesture, and screen-sharing afford integrated reading, writing, listening, and speaking, contextual follow-up questions, information gaps, rehearsal, feedback, and reflection. Carefully designed prompts and lesson sequencing are required.",
        "discussion": "The tool is best treated as a resource within a teacher-designed task cycle; collaborative screen writing may support planning or reflection rather than constitute a task itself.",
        "limits": "It is a conceptual/media review rather than classroom outcome research, and affordances depend on product version, access, and prompt quality.",
        "relevance": "Useful for designing multimodal GenAI tasks and distinguishing affordances from evidence of learning.",
        "keywords": "Gemini Live; multimodal GenAI; communicative language teaching; TBLT; task design",
    },
}

KEYS = {
    "2023-09-jeon-lee-eait-chatgpt": "jeonlee2023llm",
    "2024-04-lee-jeon-system": "leejeon2024agency",
    "2024-05-jeon-lee-choi-ile": "jeonleechoi2024speech",
    "2024-05-jeon-lee-eait": "leejeon2024humanai",
    "2024-08-jeon-lee-ets": "jeonlee2024flipped",
    "2024-09-05-jeon-lee-coronel-molina-elt": "jeonlee2024gebias",
    "2024-11-05-lee-jeon-llt": "leejeon2024teacherpd",
    "2025-03-lee-jeon-choe-tq": "leejeonchoe2025tesol",
    "2025-04-genai-and-agency-eltj": "lee2025genaiagency",
    "2025-08-29-jeon-et-al-applied-linguistics": "jeonlee2025transling",
    "20250909-seongyong-et-al-aral": "lee2025gefeedback",
    "20260115-jeon-et-al-literacy": "jeon2026ailiteracy",
    "20260131-lee-et-al-review-ile": "lee2025genaireview",
    "20260606-lee-jeon-llt": "leejeon2026ck",
    "20260905-lee-et-al-tesol-journal": "leejeonlee2026gemini",
}


def body(s: dict) -> str:
    def bullets(text: str) -> str:
        parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]
        return "\n".join(f"- {p}" for p in parts)

    return f'''# Quick Card

## Bibliographic Metadata

- Authors: {"; ".join(s["authors"])}
- Year: {s["year"]}
- Design: {s["research_design"]}

## One-sentence Summary

{s["one"]}

## Keywords

{s["keywords"]}

# Structured Summary

## Purpose

{s["purpose"]}

## Method

{s["method"]}

## Findings

{s["findings"]}

## Discussion & Conclusion

{s["discussion"]}

# Deep Summary

## Research Problem and Purpose

{s["purpose"]}

## Source Structure and Analytical Lens

- Source type/design: {s["research_design"]}
- Main concepts: {s["keywords"]}
- The source is read as an argument about how the technology/practice is shaped by context, pedagogy, and human judgment; it is not treated as evidence beyond the design described above.

## Methodology in Detail

{bullets(s["method"])}

## Findings in Detail

{bullets(s["findings"])}

## Interpretation and Implications

{bullets(s["discussion"])}

## Key Claims

{bullets(s["one"])}
- The interpretation is based on the parsed source; page-specific quotation verification remains pending.

## Directly Citable Evidence

| Claim or theme | Direct quotation or labelled paraphrase | Relative page | Verification |
|---|---|---:|---|
| Main contribution | Paraphrase (page unverified): {s["findings"]} | — | partial |
| Implication | Paraphrase (page unverified): {s["discussion"]} | — | partial |

## Limitations

{bullets(s["limits"])}

## Future Work

Validate the claims with page-level checking and, where appropriate, classroom or longitudinal evidence.

## Relevance to My Study

{s["relevance"]}

## Possible Use in Literature Review

Use this record for the themes and evidence stated above; check the source before quoting or making quantitative claims.

## Citation Notes

This card was reconstructed from the local parsed source. No external metadata or invented page numbers were added.

## Related Links

- Source: [[../sources/{s["stem"]}|parsed source]]
- Wiki: [[../wiki/{s["stem"]}|synthesis node]]
'''


def main() -> int:
    parser = argparse.ArgumentParser()
    add_root_arg(parser)
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path.cwd().resolve()
    now = utc_now()
    for stem, summary in SUMMARIES.items():
        path = root / "cards" / f"{stem}.md"
        if not path.exists():
            raise SystemExit(f"Missing card for {stem}")
        data, _ = read_yaml_md(path)
        summary = {**summary, "stem": stem}
        data.update({"title": summary["title"], "authors": summary["authors"], "year": summary["year"], "research_design": summary["research_design"], "citation_key": KEYS[stem], "status": "summarized"})
        if summary.get("doi"):
            data["doi"] = summary["doi"]
        if summary.get("source_title"):
            data.setdefault("citation_info", {})["source_title"] = summary["source_title"]
        data.setdefault("verification", {})["requires_human_review"] = True
        data["verification"]["summary_verified"] = False
        data["verification"]["quote_verification_status"] = "partial"
        data.setdefault("review_log", []).append({"event": "summary_written", "at": now, "source": data.get("provenance", {}).get("source_path", "")})
        pdf_name = Path(data.get("file_name", ""))
        papers = list((root / "papers").glob(f"{stem}.*"))
        if papers:
            data.setdefault("provenance", {})["pdf_path"] = str(papers[0].relative_to(root))
        write_yaml_md(path, data, body(summary))
        print(path.relative_to(root))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
