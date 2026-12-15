import random
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from html import escape

import streamlit as st


st.set_page_config(
    page_title="위기의 구단! 우리 팀의 약점을 보완하라!",
    page_icon="⚾",
    layout="wide",
)

PLAYERS = {
    "김영웅": {"at_bats": 20, "hits": 6, "walks": 1},
    "안현민": {"at_bats": 20, "hits": 9, "walks": 2},
    "박해민": {"at_bats": 25, "hits": 7, "walks": 5},
    "김도영": {"at_bats": 20, "hits": 10, "walks": 4},
    "강백호": {"at_bats": 20, "hits": 8, "walks": 1},
    "윤동희": {"at_bats": 25, "hits": 8, "walks": 6},
    "박성한": {"at_bats": 20, "hits": 7, "walks": 4},
    "안치홍": {"at_bats": 25, "hits": 9, "walks": 6},
    "김주원": {"at_bats": 25, "hits": 11, "walks": 5},
    "정수빈": {"at_bats": 20, "hits": 5, "walks": 3},
}
GOALS = {
    "안타를 잘 치는 선수": {
        "icon": "⚾",
        "description": "안타를 많이 치는 선수를 영입하고 싶어요.",
        "metric": "타율",
    },
    "출루를 잘하는 선수": {
        "icon": "🧤",
        "description": "안타뿐 아니라 볼넷으로도 출루를 잘하는 선수를 영입하고 싶어요.",
        "metric": "출루율",
    },
}
THREE_PLACES = Decimal("0.001")


def rate_for(player: str, metric: str) -> Decimal:
    record = PLAYERS[player]
    if metric == "타율":
        numerator, denominator = record["hits"], record["at_bats"]
    else:
        numerator = record["hits"] + record["walks"]
        denominator = record["at_bats"] + record["walks"]
    return Decimal(numerator) / Decimal(denominator)


def displayed_rate(value: Decimal) -> str:
    return f"{value.quantize(THREE_PLACES, rounding=ROUND_HALF_UP):.3f}"


def format_ratio(player: str, metric: str) -> str:
    record = PLAYERS[player]
    if metric == "타율":
        return f'{record["hits"]} ÷ {record["at_bats"]}'
    return (
        f'({record["hits"]} + {record["walks"]}) ÷ '
        f'({record["at_bats"]} + {record["walks"]})'
    )


def init_state() -> None:
    defaults = {
        "stage": "intro",
        "goal": None,
        "selected_players": [],
        "seen_players": [],
        "calculation_correct": {},
        "calculation_submitted": False,
        "comparison_correct": False,
        "decimal_correct": [False, False],
        "decimal_submitted": False,
        "recruited_candidate": None,
        "final_player": None,
        "final_metric": None,
        "reason": "",
        "manager_name": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def select_new_players() -> None:
    seen_players = list(st.session_state.seen_players)
    seen_player_set = set(seen_players)
    current_players = set(st.session_state.selected_players)
    unseen_players = [player for player in PLAYERS if player not in seen_player_set]

    if len(unseen_players) >= 2:
        selected_players = random.sample(unseen_players, 2)
    else:
        selected_players = list(unseen_players)
        remaining_players = [
            player
            for player in PLAYERS
            if player not in current_players and player not in selected_players
        ]
        selected_players.extend(
            random.sample(remaining_players, 2 - len(selected_players))
        )

    st.session_state.selected_players = selected_players
    st.session_state.seen_players = seen_players + [
        player for player in selected_players if player not in seen_player_set
    ]
    st.session_state.calculation_correct = {}
    st.session_state.calculation_submitted = False
    st.session_state.comparison_correct = False
    st.session_state.decimal_correct = [False, False]
    st.session_state.decimal_submitted = False

    for key in ("comparison_answer", "player_comparison_answer"):
        if key in st.session_state:
            del st.session_state[key]
    for index in range(2):
        key = f"decimal_answer_{index}"
        if key in st.session_state:
            del st.session_state[key]
    for player in PLAYERS:
        for metric in ("타율", "출루율"):
            key = f"answer_{metric}_{player}"
            if key in st.session_state:
                del st.session_state[key]


def get_metric() -> str:
    return GOALS[st.session_state.goal]["metric"]


def get_better_player(players: list[str], metric: str) -> str:
    return max(players, key=lambda player: rate_for(player, metric))


def render_player_card(player: str) -> None:
    record = PLAYERS[player]
    st.markdown(
        f"""
        <div class="player-card">
          <div class="player-name">⚾ {player} 선수</div>
          <div class="record-grid">
            <div><span>타수</span><strong>{record["at_bats"]}</strong></div>
            <div><span>안타</span><strong>{record["hits"]}</strong></div>
            <div><span>볼넷</span><strong>{record["walks"]}</strong></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        '<div class="top-ball">⚾ Cheongju Teachers League · 우리 구단 문제 해결단</div>',
        unsafe_allow_html=True,
    )
    st.title("위기의 구단! 우리 팀의 약점을 보완하라!")
    stage_order = [
        "intro",
        "goal",
        "analysis",
        "compare",
        "decimals",
        "signing",
        "final_pick",
        "report_writing",
        "report",
        "download",
    ]
    stage_labels = ["작전 회의", "영입 목표", "기록 분석", "선수 비교", "소수 미션", "후보 등록", "최종 선택", "보고서 작성", "최종 보고서", "다운로드"]
    current_index = stage_order.index(st.session_state.stage)
    if st.session_state.stage != "intro":
        steps = "　›　".join(
            f"**{label}**" if i == current_index else label
            for i, label in enumerate(stage_labels)
        )
        st.markdown(f'<div class="step-strip">{steps}</div>', unsafe_allow_html=True)
        st.progress(current_index / (len(stage_order) - 1))
    goal = st.session_state.goal
    status = GOALS[goal]["description"] if goal else "아직 영입 목표를 정하지 않았어요."
    st.markdown(
        f'<div class="goal-banner">🎯 현재 영입 목표　{status}</div>',
        unsafe_allow_html=True,
    )
    st.divider()


def render_intro() -> None:
    st.markdown(
        """
        <div class="hero-card">
          <div class="hero-label">⚠️ 감독님의 긴급 작전 지시</div>
          <h2>큰일 났어요! 우리 구단이 위기에 빠졌습니다!</h2>
          <p>최근 우리 팀은 득점 기회를 많이 놓치고 있습니다. 안타를 잘 치는 선수도 부족하고, 출루하는 선수도 많지 않습니다.</p>
          <p>다음 시즌 우승을 위해서는 우리 팀에 꼭 필요한 새로운 타자를 영입해야 합니다.</p>
          <p>감독님은 여러분에게 특별한 임무를 맡겼습니다.</p>
          <blockquote>“우리 팀의 약점을 파악하고, 그 약점을 보완할 선수를 찾아라! 단순히 기록이 높은 선수가 아니라 우리 팀에 정말 필요한 선수를 선택해야 한다!”</blockquote>
          <p>여러분은 이제 우리 구단의 문제 해결단입니다.</p>
          <p class="hero-last">과연 우리 팀을 위기에서 구해낼 수 있을까요?</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.info("기록을 직접 계산하고 비교해 우리 팀에 필요한 능력을 찾아보세요!")
    manager_name = st.text_input(
        "우리 구단의 해결사",
        placeholder="이름을 입력해 주세요",
        key="manager_name_input",
    )
    if st.button(
        "⚾ 게임 시작하기",
        type="primary",
        use_container_width=True,
        disabled=not manager_name.strip(),
    ):
        st.session_state.manager_name = manager_name.strip()
        st.session_state.stage = "goal"
        st.rerun()


def render_goal() -> None:
    st.header("1회 | 우리 팀에 필요한 선수는?")
    st.markdown(
        '<div class="coach-bubble">“먼저 우리 팀을 어떤 능력으로 강하게 만들지 작전 목표를 정해 보자!”</div>',
        unsafe_allow_html=True,
    )
    left, right = st.columns(2)
    for column, goal in zip((left, right), GOALS):
        with column:
            detail = GOALS[goal]
            st.markdown(
                f"""
                <div class="choice-card{' glove-choice' if detail['icon'] == '🧤' else ''}">
                  <div class="choice-icon">{detail["icon"]}</div>
                  <h3>{goal}</h3>
                  <p>{detail["description"]}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                f"{goal} 선택하기",
                key=f"goal_{goal}",
                type="primary",
                use_container_width=True,
            ):
                st.session_state.goal = goal
                select_new_players()
                st.session_state.stage = "analysis"
                st.rerun()


def render_analysis() -> None:
    metric = get_metric()
    st.header("2회 | 선수 기록을 분석하라")
    if metric == "타율":
        question = "두 선수의 타율을 직접 계산하고, 기록이 의미하는 바를 살펴볼까요?"
        formula = "타율 = 안타 수 ÷ 타수"
        explanation = "타율은 타수 중 안타를 친 비율을 나타내요. 볼넷은 타율 계산 시에는 이용하지 않아요."
    else:
        question = "두 선수의 안타와 볼넷 기록으로 출루율을 계산해 볼까요?"
        formula = "출루율 = (안타 수 + 볼넷) ÷ (타수 + 볼넷)"
        explanation = "출루율은 안타와 볼넷으로 출루한 비율이에요."
    st.markdown(f'<div class="coach-bubble">“{question}”</div>', unsafe_allow_html=True)
    with st.expander("힌트 보기"):
        st.markdown(
            f'<div class="formula-box"><strong>{formula}</strong><br>{explanation}</div>',
            unsafe_allow_html=True,
        )
    selected_players = st.session_state.selected_players
    first, second = st.columns(2)
    for column, player in zip((first, second), selected_players):
        with column:
            render_player_card(player)
    st.subheader(f"직접 계산하기 | {metric}")
    st.caption("각 선수의 계산 결과를 소수로 입력해 보세요. 반올림해 소수 셋째자리까지 입력하세요")
    with st.form("calculation_form"):
        cols = st.columns(2)
        answers: dict[str, str] = {}
        for column, player in zip(cols, selected_players):
            with column:
                st.markdown(f"**{player} 선수**")
                with st.expander("힌트 보기"):
                    st.markdown(f"`{format_ratio(player, metric)} = ?`")
                answers[player] = st.text_input(
                    f"{player} 선수의 {metric}",
                    key=f"answer_{metric}_{player}",
                    placeholder="예: 0.400",
                )
        submitted = st.form_submit_button("계산 결과 확인하기", type="primary", use_container_width=True)
    if submitted:
        correct = {}
        for player, raw_answer in answers.items():
            try:
                parsed = Decimal(raw_answer.strip())
                if not parsed.is_finite() or parsed < 0 or parsed > 1:
                    raise InvalidOperation
                rounded = parsed.quantize(THREE_PLACES, rounding=ROUND_HALF_UP)
                expected = rate_for(player, metric).quantize(
                    THREE_PLACES, rounding=ROUND_HALF_UP
                )
                correct[player] = rounded == expected
            except (InvalidOperation, ValueError):
                correct[player] = False
        st.session_state.calculation_correct = correct
        st.session_state.calculation_submitted = True
    if st.session_state.calculation_submitted:
        feedback = st.columns(2)
        for column, player in zip(feedback, selected_players):
            with column:
                if st.session_state.calculation_correct[player]:
                    st.success(
                        f'{player} 선수 정답! {format_ratio(player, metric)} = '
                        f'**{displayed_rate(rate_for(player, metric))}**'
                    )
                else:
                    st.warning(f"{player} 선수의 계산을 다시 확인해 보세요.")
    if all(
        st.session_state.calculation_correct.get(player, False)
        for player in selected_players
    ):
        if st.button("계산 결과 비교하기", type="primary", use_container_width=True):
            st.session_state.stage = "compare"
            st.rerun()
    else:
        st.caption("두 선수 모두 정답을 입력하면 비교 미션이 열립니다.")


def render_compare() -> None:
    metric = get_metric()
    goal = st.session_state.goal
    selected_players = st.session_state.selected_players
    candidate = get_better_player(selected_players, metric)
    other_player = next(player for player in selected_players if player != candidate)
    st.header("3회 | 기록이 알려주는 답은?")
    st.markdown(
        f'<div class="coach-bubble">“{goal} 목표에 맞춰 생각해 보자. 두 선수 중 {metric}이 더 높은 선수는 누구일까?”</div>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)
    for column, player in zip((c1, c2), selected_players):
        with column:
            st.metric(f"{player} 선수 · {metric}", displayed_rate(rate_for(player, metric)))
    with st.form("player_comparison"):
        answer = st.radio(
            f"두 선수 중 {metric}이 더 높은 선수는 누구일까요?",
            selected_players,
            horizontal=True,
            key="player_comparison_answer",
        )
        submitted = st.form_submit_button("선택 확인하기", type="primary", use_container_width=True)
    if submitted:
        st.session_state.comparison_correct = answer == candidate
        st.session_state.comparison_answer = answer
    if st.session_state.comparison_correct:
        st.success(f"정답이에요! **{candidate} 선수**의 {metric}이 더 높습니다.")
    elif hasattr(st.session_state, "comparison_answer"):
        st.warning(
            f"선택한 선수는 {st.session_state.comparison_answer} 선수예요. "
            f"두 계산 결과를 다시 비교해 보세요."
        )
    if st.session_state.comparison_correct:
        st.markdown(
            f"""
            <div class="learning-note">
              <strong>비교해 보기</strong><br>
              {candidate}: {displayed_rate(rate_for(candidate, metric))} &nbsp;›&nbsp;
              {other_player}: {displayed_rate(rate_for(other_player, metric))}<br>
              소수 셋째 자리까지 나타낸 값으로도 {candidate} 선수의 수가 더 큽니다.
              선수의 평가는 어떤 능력을 중요하게 보는지에 따라 달라질 수 있어요.
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("소수 크기 비교 미션으로", type="primary", use_container_width=True):
            st.session_state.stage = "decimals"
            st.rerun()


def build_decimal_questions(players: list[str], metric: str) -> list[dict[str, object]]:
    first_player, second_player = players
    first_rate = displayed_rate(rate_for(first_player, metric))
    second_rate = displayed_rate(rate_for(second_player, metric))
    first_option = f"{first_player}: {first_rate}"
    second_option = f"{second_player}: {second_rate}"
    first_value = rate_for(first_player, metric)
    second_value = rate_for(second_player, metric)

    if first_value > second_value:
        higher_player, lower_player = first_player, second_player
    elif second_value > first_value:
        higher_player, lower_player = second_player, first_player
    else:
        higher_player = lower_player = None

    higher_option = (
        first_option if higher_player == first_player else second_option
    )
    lower_option = (
        first_option if lower_player == first_player else second_option
    )
    ordered_options = [
        f"{lower_option} < {higher_option}",
        f"{higher_option} < {lower_option}",
        "두 값이 같아요",
    ]
    ordered_answer = (
        ordered_options[0]
        if higher_player is not None
        else ordered_options[2]
    )

    return [
        {
            "question": f"두 선수 중 {metric}이 더 높은 선수는 누구일까요?",
            "options": [first_option, second_option, "두 값이 같아요"],
            "answer": higher_option if higher_player is not None else "두 값이 같아요",
            "explanation": (
                f"{higher_option}이 {lower_option}보다 크므로 "
                f"{higher_player} 선수의 {metric}이 더 높아요."
                if higher_player is not None
                else f"두 선수의 {metric}은 {first_rate}로 같아요."
            ),
        },
        {
            "question": f"두 선수의 {metric}을 작은 수부터 바르게 나열한 것은?",
            "options": ordered_options,
            "answer": ordered_answer,
            "explanation": (
                f"{lower_option}이 더 작고 {higher_option}이 더 커요."
                if higher_player is not None
                else f"두 선수의 {metric}은 {first_rate}로 같아요."
            ),
        },
    ]


def render_decimals() -> None:
    questions = build_decimal_questions(
        st.session_state.selected_players,
        get_metric(),
    )
    st.header("4회 | 소수의 크기를 비교하라")
    st.markdown(
        '<div class="coach-bubble">“기록을 읽을 때는 소수의 자릿값을 살펴보자. 두 문제를 모두 풀어야 다음 작전으로 갈 수 있어!”</div>',
        unsafe_allow_html=True,
    )
    with st.form("decimal_comparisons"):
        answers = []
        for index, item in enumerate(questions):
            st.markdown(f"**미션 {index + 1}. {item['question']}**")
            answers.append(
                st.radio(
                    f"미션 {index + 1} 답",
                    item["options"],
                    horizontal=True,
                    key=f"decimal_answer_{index}",
                    label_visibility="collapsed",
                )
            )
        submitted = st.form_submit_button("소수 비교 답안 확인하기", type="primary", use_container_width=True)
    if submitted:
        st.session_state.decimal_correct = [
            answer == item["answer"]
            for answer, item in zip(answers, questions)
        ]
        st.session_state.decimal_submitted = True
    if st.session_state.decimal_submitted:
        result_lines = []
        for index, item in enumerate(questions):
            if st.session_state.decimal_correct[index]:
                result_lines.append(
                    f'<p class="mission-result-correct">미션 {index + 1} 정답! '
                    f'{escape(item["explanation"])}</p>'
                )
            else:
                result_lines.append(
                    f'<p class="mission-result-retry">미션 {index + 1}을 다시 생각해 보세요. '
                    f'정답은 <strong>{escape(item["answer"])}</strong>예요. '
                    f'{escape(item["explanation"])}</p>'
                )
        if all(st.session_state.decimal_correct):
            result_lines.append(
                '<p class="mission-result-complete">소수 비교 미션을 모두 해결했어요!</p>'
            )
        st.markdown(
            f'<div class="mission-results">{"".join(result_lines)}</div>',
            unsafe_allow_html=True,
        )
    if all(st.session_state.decimal_correct):
        if st.button("영입 후보 등록하기", type="primary", use_container_width=True):
            st.session_state.stage = "signing"
            st.rerun()


def render_signing() -> None:
    goal = st.session_state.goal
    candidate = get_better_player(st.session_state.selected_players, get_metric())
    st.header("5회 | 첫 영입 후보 등록")
    st.markdown(
        f'<div class="coach-bubble">“우리 팀 목표가 {goal}이야. 분석 결과에 따라 {candidate} 선수를 첫 영입 후보로 등록할까?”</div>',
        unsafe_allow_html=True,
    )
    render_player_card(candidate)
    st.markdown(
        f"선택한 목표에 맞는 지표는 **{GOALS[goal]['metric']}**이고, "
        f"{candidate} 선수의 {GOALS[goal]['metric']}은 "
        f"**{displayed_rate(rate_for(candidate, GOALS[goal]['metric']))}**입니다."
    )
    left, right = st.columns(2)
    with left:
        if st.button("✅ 영입하기", type="primary", use_container_width=True):
            st.session_state.recruited_candidate = candidate
            st.session_state.stage = "final_pick"
            st.rerun()
    with right:
        if st.button("🔎 다른 선수 살펴보기", use_container_width=True):
            select_new_players()
            st.session_state.stage = "analysis"
            st.rerun()


def render_final_pick() -> None:
    available_players = st.session_state.seen_players
    st.header("6회 | 최종 영입 결정을 내려라")
    st.markdown(
        f'<div class="coach-bubble">“첫 후보는 {st.session_state.recruited_candidate} 선수로 등록했어. '
        "하지만 마지막 선택은 기록과 우리 팀의 필요를 다시 생각해서 결정해 보자!”</div>",
        unsafe_allow_html=True,
    )
    st.info("어떤 선수가 무조건 더 뛰어난 것은 아니에요. 우리 팀이 중요하게 생각하는 능력을 기준으로 최종 영입 선수를 선택해 주세요.")
    st.caption("앞 단계에서 살펴본 선수들의 기록입니다.")
    st.table(
        [
            {
                "선수": player,
                "타율": displayed_rate(rate_for(player, "타율")),
                "출루율": displayed_rate(rate_for(player, "출루율")),
            }
            for player in available_players
        ]
    )
    with st.form("final_pick_form"):
        player = st.radio(
            "최종 영입 선수",
            available_players,
            horizontal=True,
            key="final_player_choice",
        )
        metric = st.radio("활용한 통계 지표", ["타율", "출루율"], horizontal=True, key="final_metric_choice")
        submitted = st.form_submit_button("최종 영입 결정하기", type="primary", use_container_width=True)
    if submitted:
        st.session_state.final_player = player
        st.session_state.final_metric = metric
        st.session_state.stage = "report_writing"
        st.rerun()


def render_report_writing() -> None:
    player = st.session_state.final_player
    metric = st.session_state.final_metric
    st.header("7회 | 영입 보고서를 작성하라")
    st.markdown(
        f'<div class="coach-bubble">최종 선택한 {player} 선수의 기록을 근거로 영입 이유를 작성해 보세요.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f"선택한 지표는 **{metric}**이고, {player} 선수의 {metric}은 "
        f"**{displayed_rate(rate_for(player, metric))}**입니다."
    )
    st.markdown("**선수를 선택한 이유**")
    st.caption("예: 우리 팀에는 안타를 더 많이 치는 능력이 필요하다. 따라서 타율이 더 높은 선수를 선택했다.")
    st.caption("예: 우리 팀에는 다양한 방법으로 출루하는 능력이 필요하다. 따라서 출루율이 더 높은 선수를 선택했다.")
    with st.form("report_reason_form"):
        reason = st.text_area(
            "영입 이유",
            placeholder="우리 팀에 어떤 능력이 필요한지, 선택한 지표와 선수 기록을 근거로 작성해 보세요.",
            height=180,
            key="final_reason_input",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("최종 영입 보고서 작성하기", type="primary", use_container_width=True)
    if submitted:
        if not reason.strip():
            st.error("선택 이유를 작성해 주세요. 기록을 근거로 생각을 정리해 봅시다.")
        else:
            st.session_state.reason = reason.strip()
            st.session_state.stage = "report"
            st.rerun()


def report_html() -> str:
    player = st.session_state.final_player
    metric = st.session_state.final_metric
    rows = "".join(
        f"<tr><th>{name}</th><td>{PLAYERS[name]['at_bats']}</td>"
        f"<td>{PLAYERS[name]['hits']}</td><td>{PLAYERS[name]['walks']}</td>"
        f"<td>{displayed_rate(rate_for(name, '타율'))}</td>"
        f"<td>{displayed_rate(rate_for(name, '출루율'))}</td></tr>"
        for name in st.session_state.seen_players
    )
    return f"""<!doctype html>
<html lang="ko"><meta charset="utf-8"><title>우리 구단 최종 영입 보고서</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Jua&family=Nunito:wght@400;600;700;800&display=swap');
body{{font-family:'Nunito','Jua','Malgun Gothic',sans-serif;color:#000;background:#fff;max-width:900px;margin:40px auto;padding:24px;line-height:1.7}}
header{{border-bottom:5px solid #d73835;padding-bottom:16px}}h1,h2{{color:#174465}}
table{{border-collapse:collapse;width:100%;margin:18px 0;background:#fffcf7;border-radius:12px;overflow:hidden}}th,td{{border:1px solid #e6e6e6;padding:10px;text-align:center}}
th{{background:#174465;color:#fff}}.reason{{white-space:pre-wrap;background:#fffcf7;padding:18px;border-left:5px solid #b57a53;border-radius:0 12px 12px 0}}
footer{{margin-top:32px;background:#174465;border:2px solid #174465;border-radius:16px;padding:18px;text-align:center;font-weight:bold;color:#fff}}
button{{background:#46862c;border:1px solid #46862c;border-radius:10px;color:#fff;padding:10px 16px;font:inherit}}
@media print{{body{{margin:0 auto}}button{{display:none}}}}
</style><body><header><p>⚾ Cheongju Teachers League · 공식 문서</p>
<h1>우리 구단 최종 영입 보고서</h1></header>
<p><b>선택한 선수 유형:</b> {escape(st.session_state.goal)}</p>
<p><b>처음에 선택한 영입 목표:</b> {escape(GOALS[st.session_state.goal]['description'])}</p>
<p><b>첫 영입 후보 등록:</b> {escape(st.session_state.recruited_candidate or '')}</p>
<p><b>우리 구단을 위기에서 구해낸 해결사:</b> {escape(st.session_state.manager_name)}</p>
<h2>선수 기록 및 지표</h2><table><thead><tr><th>선수</th><th>타수</th><th>안타</th><th>볼넷</th><th>타율</th><th>출루율</th></tr></thead>
<tbody>{rows}</tbody></table>
<p><b>계산식:</b> 타율 = 안타 ÷ 타수 &nbsp; | &nbsp; 출루율 = (안타 + 볼넷) ÷ (타수 + 볼넷)</p>
<h2>최종 영입 결정</h2><p><b>최종 영입 선수:</b> {escape(player)}</p>
<p><b>활용한 통계 지표:</b> {escape(metric)} ({displayed_rate(rate_for(player, metric))})</p>
<h2>영입 이유</h2><div class="reason">{escape(st.session_state.reason)}</div>
<footer>🏆 {escape(st.session_state.manager_name)}님의 판단으로 우리 구단의 약점을 보완할 수 있게 되었습니다!</footer>
<p><button onclick="window.print()">인쇄하기 / PDF로 저장</button></p></body></html>"""


def render_report() -> None:
    st.markdown(
        '<div class="report-heading"><span>⚾ Cheongju Teachers League · 공식 문서</span>'
        "<h1>8회 | 우리 구단 최종 영입 보고서</h1></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"**선택한 선수 유형:** {st.session_state.goal}  \n"
        f"**처음에 선택한 영입 목표:** {GOALS[st.session_state.goal]['description']}  \n"
        f"**첫 영입 후보 등록:** {st.session_state.recruited_candidate}  \n"
        f"**우리 구단을 위기에서 구해낸 해결사:** {escape(st.session_state.manager_name)}"
    )
    st.subheader("선수 기록 및 계산 결과")
    table_rows = []
    for name in st.session_state.seen_players:
        record = PLAYERS[name]
        table_rows.append(
            {
                "선수": name,
                "타수": record["at_bats"],
                "안타": record["hits"],
                "볼넷": record["walks"],
                "타율": displayed_rate(rate_for(name, "타율")),
                "출루율": displayed_rate(rate_for(name, "출루율")),
            }
        )
    st.table(table_rows)
    st.markdown(
        "**타율 = 안타 수 ÷ 타수**  \n"
        "**출루율 = (안타 수 + 볼넷) ÷ (타수 + 볼넷)**"
    )
    st.subheader("최종 영입 결정")
    left, right = st.columns(2)
    with left:
        st.metric("최종 영입 선수", st.session_state.final_player)
    with right:
        st.metric(
            f"활용한 지표 · {st.session_state.final_metric}",
            displayed_rate(rate_for(st.session_state.final_player, st.session_state.final_metric)),
        )
    st.markdown("### 영입 이유")
    st.markdown(f'<div class="reason-card">{escape(st.session_state.reason)}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="victory">🏆 {escape(st.session_state.manager_name)}님의 판단으로 '
        "우리 구단의 약점을 보완할 수 있게 되었습니다! 🏆</div>",
        unsafe_allow_html=True,
    )
    if st.button("다음 단계: 보고서 다운로드", type="primary", use_container_width=True):
        st.session_state.stage = "download"
        st.rerun()


def render_download() -> None:
    st.header("9회 | 최종 영입 보고서 다운로드")
    st.download_button(
        "📄 인쇄용 보고서 HTML 다운로드",
        data=report_html(),
        file_name="우리_구단_최종_영입_보고서.html",
        mime="text/html",
        use_container_width=True,
    )
    st.caption("다운로드한 HTML 보고서를 브라우저에서 열고 ‘인쇄하기 / PDF로 저장’을 누르면 PDF로 보관할 수 있어요.")
    if st.button("처음부터 다시 하기", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        init_state()
        st.rerun()


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Jua&family=Nunito:wght@400;600;700;800&display=swap');
    :root {--paper:#fffcf7;--navy:#174465;--glove:#b57a53;--button:#46862c;--red:#d73835;--ink:#000;--line:#e6e6e6}
    body,.stApp,.stApp input,.stApp textarea,.stApp select {font-family:'Nunito','Jua','Malgun Gothic',sans-serif;color:var(--ink)}
    html,body,[data-testid="stAppViewContainer"],.stApp {background:#fff;color:var(--ink)}
    .block-container {max-width:1050px;padding-top:3rem;padding-bottom:3rem}
    h1,h2,h3 {font-family:'Jua','Nunito','Malgun Gothic',sans-serif;color:var(--navy);letter-spacing:-.025em}
    h1 {letter-spacing:-.035em}
    .top-ball {display:inline-flex;align-items:center;box-sizing:border-box;min-height:2.6rem;overflow:visible;vertical-align:middle;background:var(--navy);color:#fff;font-weight:800;letter-spacing:.06em;font-size:.86rem;line-height:1.7;border-radius:999px;padding:.65rem 1rem;margin:.5rem 0 .3rem}
    .step-strip {background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:10px 0;color:var(--navy);font-size:.88rem}
    .goal-banner {background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:12px 16px;color:var(--navy);font-weight:700}
    .goal-banner::before {content:"⚾ ";color:var(--glove)}
    .hero-card,.choice-card,.player-card {background:var(--paper);border:1px solid var(--line);border-radius:20px;box-shadow:0 8px 24px #17446512}
    .hero-card {padding:clamp(20px,5vw,42px);border-top:8px solid var(--red);margin:12px 0 20px}
    .hero-card h2 {margin-top:12px}
    .hero-card p {font-size:1.05rem;line-height:1.8}
    .hero-label {color:var(--red);font-weight:800}
    .hero-card blockquote {background:var(--paper);border-left:5px solid var(--glove);border-radius:0 12px 12px 0;padding:14px 18px;margin:18px 0;color:var(--ink);font-weight:700}
    .hero-last {color:var(--navy);font-weight:800}
    .coach-bubble {position:relative;background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:17px 3rem 17px 20px;margin:12px 0 20px;color:var(--navy);font-weight:700}
    .coach-bubble::after {content:"⚾";position:absolute;right:16px;top:10px;font-size:1.1rem;opacity:.72}
    .choice-card {box-sizing:border-box;height:220px;padding:24px;margin:8px 0 12px;border-bottom:5px solid var(--button)}
    .glove-choice {border-bottom-color:var(--glove)}
    .glove-choice h3 {color:var(--ink)}
    .choice-icon {font-size:2.4rem}
    .metric-tag {display:inline-block;background:var(--paper);color:var(--navy);padding:7px 12px;border-radius:99px;font-weight:700}
    .player-card {padding:20px;margin:6px 0 14px;border-bottom:5px solid var(--button)}
    .player-name {font-size:1.3rem;font-weight:800;color:var(--navy);margin-bottom:14px}
    .record-grid {display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
    .record-grid div {background:var(--paper);border-radius:12px;padding:12px;text-align:center}
    .record-grid span {display:block;color:#000;font-size:.88rem}
    .record-grid strong {display:block;font-size:1.45rem;color:var(--navy)}
    .formula-box,.learning-note,.reason-card {background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:17px 20px;margin:14px 0}
    .formula-box strong {font-size:1.15rem;color:var(--navy)}
    .mission-results {background:var(--paper);border:1px solid var(--line);border-left:5px solid var(--button);border-radius:14px;padding:8px 18px;margin:14px 0;color:var(--ink);line-height:1.7}
    .mission-results p {margin:10px 0}
    .mission-result-correct,.mission-result-complete {color:var(--ink)}
    .mission-result-retry {color:var(--red)}
    .mission-result-complete {font-weight:800;border-top:1px solid var(--line);padding-top:10px}
    .report-heading {border-bottom:5px solid var(--red);padding:12px 6px 4px;margin-bottom:18px}
    .report-heading span {color:var(--navy);font-weight:700}
    .reason-card {white-space:pre-wrap;font-size:1.04rem;line-height:1.8}
    .victory {background:var(--paper);border:2px solid var(--red);border-radius:18px;padding:22px;text-align:center;font-size:1.2rem;font-weight:900;color:var(--navy);margin:22px 0}
    div[data-testid="stProgress"] > div > div {background-color:var(--button)}
    .stApp input,.stApp textarea,.stApp [data-baseweb="select"] > div {background-color:var(--paper);border-color:var(--line);color:var(--ink)}
    div.stButton > button,div.stFormSubmitButton > button {min-height:3rem;border-radius:12px;font-weight:750;border:1px solid var(--button);background:var(--button);color:#fff;transition:background-color .15s ease,transform .15s ease}
    div.stButton > button:hover,div.stFormSubmitButton > button:hover {background:var(--button);border-color:var(--button);color:#fff;transform:translateY(-1px)}
    div.stButton > button:focus,div.stFormSubmitButton > button:focus {box-shadow:0 0 0 .2rem #46862c40}
    .stApp .st-key-back_stage div.stButton > button {background:#dcebd7;border-color:#a8c99a;color:var(--navy)}
    .stApp .st-key-back_stage div.stButton > button:hover {background:#c9e0c1;border-color:#a8c99a;color:var(--navy)}
    .stApp .st-key-back_stage div.stButton > button:focus {box-shadow:0 0 0 .2rem #a8c99a66}
    @media (max-width:640px) {
      .block-container {padding-left:1rem;padding-right:1rem}
      .step-strip {font-size:.76rem;line-height:1.8}
      .record-grid {gap:6px}
      .record-grid div {padding:9px 5px}
      .record-grid strong {font-size:1.2rem}
    }
    </style>
    """,
    unsafe_allow_html=True,
)

init_state()
render_header()

page_renderers = {
    "intro": render_intro,
    "goal": render_goal,
    "analysis": render_analysis,
    "compare": render_compare,
    "decimals": render_decimals,
    "signing": render_signing,
    "final_pick": render_final_pick,
    "report_writing": render_report_writing,
    "report": render_report,
    "download": render_download,
}
page_renderers[st.session_state.stage]()

stage_order = [
    "intro",
    "goal",
    "analysis",
    "compare",
    "decimals",
    "signing",
    "final_pick",
    "report_writing",
    "report",
    "download",
]
current_index = stage_order.index(st.session_state.stage)
if current_index > 0 and st.button(
    "← 이전 단계로 돌아가기",
    use_container_width=True,
    key="back_stage",
):
    st.session_state.stage = stage_order[current_index - 1]
    st.rerun()
