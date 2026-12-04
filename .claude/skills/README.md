# 외부 스킬 (Claude Code 프로젝트 스킬)

이 폴더의 스킬은 아래 공개 저장소에서 복사했습니다. impeccable은 Apache-2.0, 나머지는 MIT 라이선스이며, 각 스킬 폴더에 LICENSE를 함께 두었습니다.

| 출처 | 스킬 | 비고 |
|---|---|---|
| https://github.com/multica-ai/andrej-karpathy-skills | karpathy-guidelines | 코딩 시 과잉구현 방지·최소 변경 가이드 |
| https://github.com/ayghri/i-have-adhd (© Ayoub Ghriss) | i-have-adhd | `/i-have-adhd`로 켜고 "stop adhd mode"로 끔. 자동 실행되는 SessionStart 훅(always-on)은 복사하지 않음 |
| https://github.com/mattpocock/skills (© Matt Pocock) | ask-matt, code-review, codebase-design, diagnosing-bugs, domain-modeling, grill-me, grill-with-docs, grilling, handoff, implement, implement-spec, improve-codebase-architecture, pr, prototype, research, retro, setup-matt-pocock-skills, tdd, teach, to-questionnaire, to-spec, to-tickets, triage, wait-what, wayfinder, wizard, writing-for-agents | 공식 플러그인 목록(plugin.json)의 27개. in-progress·misc·deprecated 폴더와 Codex 전용 agents/openai.yaml은 제외 |
| https://github.com/pbakaus/impeccable (© Paul Bakaus) | impeccable (+ `.claude/agents/impeccable-*.md` 서브에이전트 5개) | 플러그인 v4.13.1의 skill·agents. 편집할 때마다 실행되는 훅(SessionStart/PostToolUse/Stop)은 복사하지 않음. `scripts/impeccable` 런처는 처음 실행할 때 엔진 바이너리를 내려받고 engine-checksums.txt로 검증함 |

wizard/template.sh, diagnosing-bugs/scripts/hitl-loop.template.sh는 자동 실행되지 않는 템플릿입니다(스킬이 복사해서 사람이 터미널에서 직접 실행).
