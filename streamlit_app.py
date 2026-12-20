
"""Streamlit interface for the existing KBC quiz question banks."""

import html
import json
import random
import re
import uuid
from pathlib import Path

import streamlit as st


LEVELS = (
    {"name": "Easy", "file": "easy.json", "prizes": (100, 200, 300)},
    {"name": "Moderate", "file": "moderate.json", "prizes": (400, 500, 600)},
    {"name": "Hard", "file": "hard.json", "prizes": (700, 800, 900)},
    {"name": "Block Buster", "file": "blockbuster.json", "prizes": (10_000_000,)},
)
QUESTION_BANK_DIRECTORY = Path(__file__).resolve().parent
OPTION_PATTERN = re.compile(r"^\s*([a-dA-D])\s*\)\s*.+$")


class QuestionBankError(Exception):
    """Raised when a question bank cannot be used by the game."""


def initialize_session_state():
    """Create the game state once, preserving it across Streamlit reruns."""
    defaults = {
        "player_name": "",
        "player_name_input": "",
        "game_started": False,
        "level_index": 0,
        "question_index": 0,
        "current_questions": [],
        "all_questions": [],
        "current_score": 0,
        "game_status": "welcome",
        "selected_answer": None,
        "question_submitted": False,
        "correct_answer": None,
        "prize_earned": 0,
        "game_id": None,
        "load_error": None,
        "celebration_shown": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def validate_question_bank(data, file_path, required_questions):
    """Validate the existing JSON format without changing its contents."""
    if not isinstance(data, list):
        raise QuestionBankError(f"{file_path.name} must contain a JSON list.")
    if len(data) < required_questions:
        raise QuestionBankError(
            f"{file_path.name} has {len(data)} questions; "
            f"at least {required_questions} are required."
        )

    for question_number, question in enumerate(data, start=1):
        location = f"{file_path.name}, question {question_number}"
        if not isinstance(question, dict):
            raise QuestionBankError(f"{location} must be a JSON object.")

        prompt = question.get("que")
        options = question.get("options")
        answer = question.get("answer")
        if not isinstance(prompt, str) or not prompt.strip():
            raise QuestionBankError(f"{location} is missing a valid 'que' field.")
        if not isinstance(options, list) or len(options) != 4:
            raise QuestionBankError(f"{location} must have exactly four options.")
        if any(not isinstance(option, str) for option in options):
            raise QuestionBankError(f"{location} options must all be text.")

        option_labels = []
        for option in options:
            match = OPTION_PATTERN.fullmatch(option)
            if not match:
                raise QuestionBankError(
                    f"{location} options must use the existing 'a) Answer' format."
                )
            option_labels.append(match.group(1).lower())
        if len(set(option_labels)) != 4 or set(option_labels) != set("abcd"):
            raise QuestionBankError(
                f"{location} must contain one option each labelled a), b), c), and d)."
            )
        if not isinstance(answer, str) or answer.strip().lower() not in option_labels:
            raise QuestionBankError(
                f"{location} answer must match one of its option labels (a, b, c, or d)."
            )

    return data


def load_question_banks():
    """Load, validate, shuffle, and trim banks to the existing prize rounds."""
    banks = []
    for level in LEVELS:
        file_path = QUESTION_BANK_DIRECTORY / level["file"]
        try:
            with file_path.open("r", encoding="utf-8") as question_file:
                data = json.load(question_file)
        except FileNotFoundError as error:
            raise QuestionBankError(f"Question file not found: {file_path.name}.") from error
        except (OSError, UnicodeDecodeError) as error:
            raise QuestionBankError(
                f"Could not read {file_path.name}: {error}"
            ) from error
        except json.JSONDecodeError as error:
            raise QuestionBankError(
                f"{file_path.name} contains invalid JSON: {error.msg} "
                f"(line {error.lineno}, column {error.colno})."
            ) from error

        questions = validate_question_bank(
            data, file_path, len(level["prizes"])
        ).copy()
        random.shuffle(questions)
        banks.append(questions[: len(level["prizes"])])
    return banks


def start_new_game(player_name):
    """Start a fresh shuffled game, retaining the supplied player's name."""
    cleaned_name = player_name.strip()
    if not cleaned_name:
        st.session_state.load_error = "Please enter your name before starting."
        return False

    try:
        all_questions = load_question_banks()
    except QuestionBankError as error:
        st.session_state.load_error = str(error)
        return False

    st.session_state.player_name = cleaned_name
    st.session_state.game_started = True
    st.session_state.level_index = 0
    st.session_state.question_index = 0
    st.session_state.all_questions = all_questions
    st.session_state.current_questions = all_questions[0]
    st.session_state.current_score = 0
    st.session_state.game_status = "playing"
    st.session_state.selected_answer = None
    st.session_state.question_submitted = False
    st.session_state.correct_answer = None
    st.session_state.prize_earned = 0
    st.session_state.game_id = uuid.uuid4().hex
    st.session_state.load_error = None
    st.session_state.celebration_shown = False
    return True


def reset_game():
    """Clear every game value and return to the welcome screen."""
    for key in (
        "player_name",
        "player_name_input",
        "game_started",
        "level_index",
        "question_index",
        "current_questions",
        "all_questions",
        "current_score",
        "game_status",
        "selected_answer",
        "question_submitted",
        "correct_answer",
        "prize_earned",
        "game_id",
        "load_error",
        "celebration_shown",
    ):
        del st.session_state[key]
    initialize_session_state()


def format_prize(amount):
    """Format a prize for display using familiar Crorepati wording."""
    if amount == 10_000_000:
        return "₹1 Crore"
    return f"₹{amount:,}"


def answer_label(option):
    """Extract the answer letter from an existing option string."""
    return option.split(")", 1)[0].strip().lower()


def get_correct_option(question):
    """Return the full option text corresponding to a question's answer."""
    return next(
        option
        for option in question["options"]
        if answer_label(option) == question["answer"].strip().lower()
    )


def submit_answer():
    """Score one selected answer exactly once."""
    if st.session_state.game_status != "playing":
        return
    if st.session_state.question_submitted:
        return
    if st.session_state.selected_answer is None:
        st.session_state.load_error = "Select an answer before submitting."
        return

    question = st.session_state.current_questions[st.session_state.question_index]
    st.session_state.question_submitted = True
    st.session_state.load_error = None
    if answer_label(st.session_state.selected_answer) == question["answer"].strip().lower():
        prize = LEVELS[st.session_state.level_index]["prizes"][
            st.session_state.question_index
        ]
        st.session_state.prize_earned = prize
        st.session_state.current_score += prize
        st.session_state.game_status = "correct"
    else:
        st.session_state.correct_answer = get_correct_option(question)
        st.session_state.game_status = "game_over"


def advance_after_correct_answer():
    """Advance only after the player acknowledges a correct answer."""
    last_question_in_level = (
        st.session_state.question_index
        == len(st.session_state.current_questions) - 1
    )
    if last_question_in_level:
        if st.session_state.level_index == len(LEVELS) - 1:
            st.session_state.game_status = "won"
            return
        st.session_state.level_index += 1
        st.session_state.current_questions = st.session_state.all_questions[
            st.session_state.level_index
        ]
        st.session_state.question_index = 0
    else:
        st.session_state.question_index += 1

    st.session_state.selected_answer = None
    st.session_state.question_submitted = False
    st.session_state.correct_answer = None
    st.session_state.prize_earned = 0
    st.session_state.game_status = "playing"


def inject_styles():
    """Apply the responsive, cinematic navy-and-gold game-show theme."""
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            --ink: #f8f5ed;
            --muted: #b7b7cb;
            --gold: #f4cb69;
            --gold-bright: #ffe6a1;
        }
        .stApp {
            background:
                radial-gradient(ellipse at 50% -18%, rgba(116, 71, 173, 0.48), transparent 45%),
                radial-gradient(ellipse at 5% 48%, rgba(34, 60, 128, 0.24), transparent 42%),
                linear-gradient(145deg, #090d20 0%, #10112d 52%, #071426 100%);
            color: var(--ink);
        }
        .stApp::before {
            content: "";
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 0;
            opacity: 0.26;
            background-image: radial-gradient(rgba(255, 222, 150, 0.62) 0.7px, transparent 0.7px);
            background-size: 46px 46px;
            mask-image: linear-gradient(to bottom, black, transparent 72%);
        }
        [data-testid="stHeader"] { background: rgba(7, 12, 29, 0.58); }
        #MainMenu, footer { visibility: hidden; }
        [data-testid="stMainBlockContainer"] {
            max-width: 1440px;
            padding: 2.2rem clamp(1rem, 3vw, 3rem) 4rem;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(17, 18, 48, 0.98), rgba(7, 19, 37, 0.98));
            border-right: 1px solid rgba(244, 203, 105, 0.25);
        }
        h1, h2, h3, p, label { color: var(--ink); }
        [data-testid="stCaptionContainer"] p { color: var(--muted); }
        .eyebrow, .section-kicker {
            color: var(--gold);
            font-size: 0.76rem;
            font-weight: 800;
            letter-spacing: 0.2em;
            text-transform: uppercase;
        }
        .eyebrow { text-align: center; }
        .hero-title {
            background: linear-gradient(110deg, #fff4c8 5%, #e8b94f 48%, #fff0b0 78%, #c98d2f);
            background-clip: text;
            -webkit-background-clip: text;
            color: transparent;
            font-family: Georgia, "Times New Roman", serif;
            font-size: clamp(2.3rem, 6vw, 4.7rem);
            font-weight: 700;
            letter-spacing: 0.055em;
            line-height: 1.08;
            text-align: center;
            filter: drop-shadow(0 5px 24px rgba(237, 180, 68, 0.2));
            margin: 0.45rem 0 0.8rem;
        }
        .hero-subtitle {
            color: #d5d3e4;
            text-align: center;
            font-size: clamp(1rem, 2vw, 1.15rem);
            line-height: 1.7;
            margin: 0 auto 1.7rem;
            max-width: 760px;
        }
        .brand-seal {
            align-items: center;
            border: 1px solid rgba(246, 211, 131, 0.7);
            border-radius: 50%;
            box-shadow: 0 0 0 7px rgba(246, 211, 131, 0.06), 0 0 35px rgba(246, 211, 131, 0.18);
            display: flex;
            height: 94px;
            justify-content: center;
            margin: 0 auto 1.2rem;
            width: 94px;
            font-size: 2.4rem;
        }
        .hero-emblem, .result-icon {
            animation: emblem-float 4s ease-in-out infinite;
            filter: drop-shadow(0 0 26px rgba(245, 198, 83, 0.48));
            font-size: clamp(3.2rem, 8vw, 5.4rem);
            text-align: center;
        }
        .glass-card, .question-card, .stat-card, .prize-ladder, .result-card, .grand-prize {
            backdrop-filter: blur(16px);
            background: linear-gradient(145deg, rgba(27, 29, 62, 0.82), rgba(10, 21, 43, 0.84));
            border: 1px solid rgba(244, 203, 105, 0.25);
            box-shadow: 0 18px 55px rgba(0, 0, 0, 0.27), inset 0 1px rgba(255, 255, 255, 0.035);
        }
        .glass-card {
            border-radius: 22px;
            margin: 1.3rem 0;
            padding: clamp(1.3rem, 3vw, 2.2rem);
        }
        .grand-prize {
            border-color: rgba(255, 219, 133, 0.62);
            border-radius: 22px;
            box-shadow: 0 0 40px rgba(240, 189, 74, 0.13), inset 0 0 32px rgba(240, 189, 74, 0.06);
            margin: 1rem 0;
            padding: 1.5rem 1.2rem;
            text-align: center;
        }
        .prize-amount {
            color: var(--gold-bright);
            font-family: Georgia, "Times New Roman", serif;
            font-size: clamp(1.7rem, 4vw, 2.65rem);
            font-weight: 700;
            text-shadow: 0 0 24px rgba(255, 213, 105, 0.27);
        }
        .prize-caption {
            color: var(--muted);
            font-size: 0.8rem;
            letter-spacing: 0.15em;
            text-transform: uppercase;
        }
        .level-intro {
            background: rgba(255, 255, 255, 0.035);
            border: 1px solid rgba(255, 255, 255, 0.075);
            border-radius: 14px;
            height: 100%;
            padding: 1rem;
        }
        .level-intro strong { color: var(--gold-bright); display: block; margin-bottom: 0.35rem; }
        .level-intro span { color: var(--muted); font-size: 0.83rem; }
        .game-header {
            align-items: center;
            background: linear-gradient(110deg, rgba(115, 75, 156, 0.2), rgba(19, 27, 57, 0.25));
            border: 1px solid rgba(233, 201, 125, 0.18);
            border-radius: 18px;
            display: flex;
            flex-wrap: wrap;
            gap: 0.8rem 1.2rem;
            justify-content: space-between;
            margin-bottom: 1.2rem;
            padding: 1rem 1.3rem;
        }
        .game-greeting {
            color: #fff5d5;
            font-family: Georgia, "Times New Roman", serif;
            font-size: clamp(1.25rem, 3vw, 1.8rem);
        }
        .question-card {
            border-color: rgba(244, 203, 105, 0.68);
            border-radius: 22px;
            box-shadow: 0 0 0 1px rgba(244, 203, 105, 0.08), 0 18px 48px rgba(0, 0, 0, 0.32), 0 0 35px rgba(221, 175, 78, 0.09);
            color: #fffaf0;
            font-family: Georgia, "Times New Roman", serif;
            font-size: clamp(1.2rem, 2.5vw, 1.68rem);
            font-weight: 700;
            line-height: 1.55;
            margin: 1rem 0 1.3rem;
            padding: clamp(1.3rem, 3vw, 2rem);
        }
        .question-index {
            color: var(--gold);
            font-size: 0.74rem;
            font-weight: 800;
            letter-spacing: 0.18em;
            margin-bottom: 0.65rem;
            text-transform: uppercase;
        }
        .level-pill {
            background: rgba(148, 112, 220, 0.17);
            border: 1px solid rgba(207, 183, 255, 0.43);
            border-radius: 999px;
            color: #eee3ff;
            display: inline-block;
            font-weight: 700;
            padding: 0.42rem 0.92rem;
        }
        .stat-card {
            border-radius: 16px;
            height: 100%;
            min-height: 110px;
            padding: 1rem 1.05rem;
            transition: transform 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
        }
        .stat-card:hover {
            border-color: rgba(244, 203, 105, 0.65);
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.22), 0 0 22px rgba(240, 189, 74, 0.1);
            transform: translateY(-3px);
        }
        .stat-label { color: var(--muted); font-size: 0.79rem; }
        .stat-value { color: #ffe5a0; font-size: clamp(1rem, 2vw, 1.45rem); font-weight: 750; margin-top: 0.46rem; }
        .stat-icon { font-size: 1.15rem; margin-right: 0.4rem; }
        .prize-ladder {
            border-radius: 19px;
            padding: 1.1rem;
            position: sticky;
            top: 1rem;
        }
        .ladder-title { color: #ffe7a7; font-family: Georgia, "Times New Roman", serif; font-size: 1.25rem; }
        .ladder-subtitle, .ladder-footnote { color: var(--muted); font-size: 0.74rem; }
        .ladder-subtitle { margin: 0.25rem 0 1rem; }
        .ladder-step {
            align-items: center;
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 12px;
            display: flex;
            gap: 0.65rem;
            justify-content: space-between;
            margin: 0.48rem 0;
            padding: 0.72rem 0.7rem;
            transition: all 180ms ease;
        }
        .ladder-step.active {
            background: linear-gradient(100deg, rgba(242, 193, 81, 0.2), rgba(136, 91, 182, 0.16));
            border-color: rgba(255, 215, 120, 0.72);
            box-shadow: 0 0 20px rgba(245, 195, 77, 0.15);
        }
        .ladder-step.completed { background: rgba(52, 140, 107, 0.12); border-color: rgba(92, 207, 157, 0.28); }
        .ladder-step.upcoming { opacity: 0.48; }
        .ladder-name { color: #f5f0e5; display: block; font-size: 0.83rem; font-weight: 700; }
        .ladder-prize { color: #f1d38b; display: block; font-size: 0.72rem; margin-top: 0.22rem; }
        .ladder-check {
            align-items: center;
            background: rgba(255, 255, 255, 0.07);
            border-radius: 50%;
            color: var(--gold-bright);
            display: flex;
            flex: 0 0 26px;
            font-size: 0.75rem;
            height: 26px;
            justify-content: center;
            width: 26px;
        }
        .completed .ladder-check { background: rgba(74, 194, 139, 0.2); color: #83e9b9; }
        .ladder-footnote { line-height: 1.5; margin-top: 0.9rem; }
        .result-card {
            animation: reveal 520ms cubic-bezier(.2,.8,.2,1) both;
            border-radius: 24px;
            margin: 1.4rem auto;
            max-width: 850px;
            padding: clamp(1.6rem, 5vw, 3rem);
            position: relative;
            text-align: center;
        }
        .result-icon { font-size: clamp(3.3rem, 9vw, 5.6rem); margin: 0.2rem 0 0.75rem; }
        .result-title {
            color: var(--gold-bright);
            font-family: Georgia, "Times New Roman", serif;
            font-size: clamp(2rem, 5vw, 3.25rem);
            line-height: 1.15;
            margin: 0.5rem 0 0.85rem;
            text-shadow: 0 0 28px rgba(246, 199, 82, 0.23);
        }
        .result-copy { color: #d2d0df; font-size: 1rem; line-height: 1.7; }
        .result-prize { color: #fff1bd; font-size: clamp(1.25rem, 3vw, 1.8rem); font-weight: 800; margin: 1rem 0 0.35rem; }
        .result-total { color: var(--muted); margin: 0.55rem 0 1rem; }
        .result-card.success { border-color: rgba(105, 220, 157, 0.43); box-shadow: 0 0 45px rgba(65, 179, 122, 0.1), 0 18px 55px rgba(0,0,0,.27); }
        .result-card.over { border-color: rgba(226, 109, 112, 0.45); box-shadow: 0 0 45px rgba(191, 61, 75, 0.09), 0 18px 55px rgba(0,0,0,.27); }
        .result-card.winner {
            border-color: rgba(255, 218, 125, 0.78);
            box-shadow: 0 0 65px rgba(245, 190, 73, 0.2), inset 0 0 45px rgba(245, 190, 73, 0.055);
            overflow: hidden;
        }
        .result-card.winner::before {
            animation: confetti-drift 8s linear infinite;
            background-image:
                radial-gradient(circle, rgba(255, 223, 134, 0.75) 1px, transparent 2px),
                linear-gradient(35deg, transparent 47%, rgba(245, 197, 90, 0.5) 49%, rgba(245, 197, 90, 0.5) 52%, transparent 54%);
            background-size: 67px 83px, 91px 113px;
            content: "";
            inset: 0;
            opacity: 0.32;
            pointer-events: none;
            position: absolute;
        }
        .final-answer {
            background: rgba(243, 203, 105, 0.08);
            border: 1px solid rgba(243, 203, 105, 0.24);
            border-radius: 12px;
            color: #fff0bc;
            display: inline-block;
            margin: 0.7rem 0;
            padding: 0.8rem 1rem;
        }
        div.stButton > button, [data-testid="stFormSubmitButton"] button {
            background: linear-gradient(110deg, #ffe79b 0%, #efc04e 48%, #d89a2e 100%);
            border: 1px solid rgba(255, 239, 185, 0.75);
            border-radius: 12px;
            box-shadow: 0 8px 26px rgba(211, 157, 47, 0.18);
            color: #211a23;
            font-size: 0.91rem;
            font-weight: 850;
            letter-spacing: 0.055em;
            min-height: 3.1rem;
            transition: filter 160ms ease, transform 160ms ease, box-shadow 160ms ease;
        }
        div.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
            box-shadow: 0 10px 32px rgba(236, 183, 65, 0.3);
            color: #211a23;
            filter: brightness(1.06);
            transform: translateY(-2px);
        }
        div.stButton > button:disabled { background: #5b5860; border-color: transparent; box-shadow: none; color: #c9c4ba; }
        [data-testid="stTextInput"] input {
            background: rgba(7, 13, 30, 0.74);
            border: 1px solid rgba(244, 203, 105, 0.34);
            border-radius: 12px;
            color: var(--ink);
            min-height: 3rem;
        }
        [data-testid="stTextInput"] input:focus {
            border-color: var(--gold);
            box-shadow: 0 0 0 2px rgba(244, 203, 105, 0.16), 0 0 22px rgba(244, 203, 105, 0.1);
        }
        [data-testid="stRadio"] > label { color: var(--muted); font-weight: 700; margin-bottom: 0.65rem; }
        [data-testid="stRadio"] > div { gap: 0.65rem; }
        [data-testid="stRadio"] label[data-baseweb="radio"] {
            background: linear-gradient(105deg, rgba(25, 30, 61, 0.84), rgba(13, 24, 45, 0.83));
            border: 1px solid rgba(214, 209, 239, 0.17);
            border-radius: 14px;
            min-height: 58px;
            padding: 0.82rem 1rem;
            transition: transform 160ms ease, border-color 160ms ease, background 160ms ease, box-shadow 160ms ease;
        }
        [data-testid="stRadio"] label[data-baseweb="radio"]:hover {
            border-color: rgba(244, 203, 105, 0.58);
            box-shadow: 0 5px 20px rgba(0, 0, 0, 0.18);
            transform: translateY(-2px);
        }
        [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
            background: linear-gradient(105deg, rgba(188, 140, 47, 0.24), rgba(101, 71, 130, 0.22));
            border-color: rgba(255, 218, 128, 0.9);
            box-shadow: 0 0 0 1px rgba(255, 218, 128, 0.1), 0 0 23px rgba(245, 193, 75, 0.14);
        }
        [data-testid="stRadio"] label[data-baseweb="radio"] p { color: #f3f1ec; font-size: 0.96rem; }
        [data-testid="stProgressBar"] > div { background: rgba(255, 255, 255, 0.1); border-radius: 99px; height: 0.55rem; }
        [data-testid="stProgressBar"] > div > div { background: linear-gradient(90deg, #c58f34, #ffe89b); border-radius: 99px; }
        .sidebar-brand { color: #ffe4a0; font-family: Georgia, "Times New Roman", serif; font-size: 1.65rem; font-weight: 700; letter-spacing: 0.08em; }
        .sidebar-brand-sub { color: var(--muted); font-size: 0.67rem; letter-spacing: 0.13em; }
        @keyframes reveal {
            from { opacity: 0; transform: translateY(15px) scale(.99); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }
        @keyframes emblem-float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-7px); }
        }
        @keyframes confetti-drift {
            from { background-position: 0 0, 0 0; }
            to { background-position: 42px 220px, -38px 170px; }
        }
        @media (max-width: 850px) {
            [data-testid="stMainBlockContainer"] { padding-top: 1.3rem; }
            .prize-ladder { position: static; margin-top: 1rem; }
        }
        @media (max-width: 560px) {
            [data-testid="stMainBlockContainer"] { padding-left: 0.8rem; padding-right: 0.8rem; }
            .hero-title { letter-spacing: 0.025em; }
            .glass-card, .question-card { border-radius: 17px; }
            .ladder-step { padding: 0.65rem 0.55rem; }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after { animation-duration: 0.01ms !important; scroll-behavior: auto !important; transition-duration: 0.01ms !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_prize_ladder():
    """Render the four levels with completed, current, and upcoming states."""
    current_level = st.session_state.level_index
    status = st.session_state.game_status
    current_level_complete = (
        status == "correct"
        and st.session_state.question_index == len(st.session_state.current_questions) - 1
    )
    rows = []
    for index, level in enumerate(LEVELS):
        completed = index < current_level or status == "won"
        if index == current_level and current_level_complete:
            completed = True
        state = "completed" if completed else "active" if index == current_level else "upcoming"
        marker = "✓" if completed else f"{index + 1:02d}"
        if index == len(LEVELS) - 1:
            prize_range = "₹1 Crore"
        else:
            prize_range = (
                f"{format_prize(level['prizes'][0])} – "
                f"{format_prize(level['prizes'][-1])}"
            )
        rows.append(
            f'<div class="ladder-step {state}">'
            f'<span class="ladder-check">{marker}</span>'
            f'<span style="flex:1"><span class="ladder-name">{html.escape(level["name"])}</span>'
            f'<span class="ladder-prize">{prize_range}</span></span></div>'
        )
    st.markdown(
        '<div class="prize-ladder"><div class="ladder-title">🏆 Prize Ladder</div>'
        '<div class="ladder-subtitle">Every answer brings you closer to glory.</div>'
        f'{"".join(rows)}'
        '<div class="ladder-footnote">Answer every question correctly to claim the grand prize.</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def render_sidebar():
    """Show KBC branding, player progress, rules, prize ladder, and restart."""
    with st.sidebar:
        st.markdown(
            '<div class="sidebar-brand">♛ KBC</div>'
            '<div class="sidebar-brand-sub">KAUN BANEGA CROREPATI?</div>',
            unsafe_allow_html=True,
        )
        st.divider()
        if st.session_state.game_started:
            st.markdown(f"**🎙️ Player:** {html.escape(st.session_state.player_name)}")
            level = LEVELS[st.session_state.level_index]
            st.markdown(f"**✦ Current level:** {html.escape(level['name'])}")
            st.markdown(f"**💰 Total winnings:** {format_prize(st.session_state.current_score)}")
        else:
            st.markdown("**Welcome, future Crorepati!**")
        st.divider()
        st.markdown("### ✦ Game rules")
        st.markdown(
            "- Answer each question in order.\n"
            "- Lock one answer per question.\n"
            "- A wrong answer ends your run.\n"
            "- Clear a level to unlock the next."
        )
        render_prize_ladder()
        st.markdown("")
        if st.button("↻ Restart Game", use_container_width=True):
            if st.session_state.player_name:
                start_new_game(st.session_state.player_name)
            else:
                reset_game()
            st.rerun()


def render_welcome():
    """Render the cinematic welcome screen and player name form."""
    st.markdown(
        '<div class="brand-seal">♛</div>'
        '<div class="eyebrow">India’s ultimate quiz show experience</div>'
        '<div class="hero-title">KAUN BANEGA<br>CROREPATI?</div>'
        '<div class="hero-subtitle">Knowledge is your greatest power. '
        'Are you ready to become a Crorepati?</div>',
        unsafe_allow_html=True,
    )
    intro_column, prize_column = st.columns([1.45, 0.8], gap="large")
    with intro_column:
        st.markdown(
            '<div class="glass-card"><div class="section-kicker">Your moment is now</div>'
            '<h2 style="margin-top:0">Take the hot seat</h2>'
            '<p style="color:#d2d0df;line-height:1.75">Face four increasingly challenging '
            'levels, trust what you know, and lock in your answers on the way to a life-changing '
            'final prize.</p></div>',
            unsafe_allow_html=True,
        )
        with st.form("welcome_form"):
            st.text_input(
                "PLAYER NAME",
                key="player_name_input",
                placeholder="Enter your name to begin",
            )
            start_clicked = st.form_submit_button(
                "✦  START YOUR JOURNEY  ✦",
                use_container_width=True,
            )
        if start_clicked:
            if start_new_game(st.session_state.player_name_input):
                st.rerun()
        if st.session_state.load_error:
            st.error(st.session_state.load_error)
    with prize_column:
        st.markdown(
            '<div class="grand-prize"><div class="hero-emblem">🏆</div>'
            '<div class="section-kicker">The ultimate reward</div>'
            '<div class="prize-amount">₹1 Crore</div>'
            '<div class="prize-caption">The Block Buster prize</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div class="section-kicker" style="text-align:center;margin:2.1rem 0 1rem">'
        'Four levels. One unforgettable journey.</div>',
        unsafe_allow_html=True,
    )
    level_columns = st.columns(4, gap="small")
    summaries = (
        ("01", "Easy", "₹100 – ₹300"),
        ("02", "Moderate", "₹400 – ₹600"),
        ("03", "Hard", "₹700 – ₹900"),
        ("04", "Block Buster", "₹1 Crore"),
    )
    for column, (number, name, prize) in zip(level_columns, summaries):
        with column:
            st.markdown(
                f'<div class="level-intro"><strong>{number} · {name}</strong>'
                f'<span>{prize}</span></div>',
                unsafe_allow_html=True,
            )
    st.markdown(
        '<p style="color:#aeadc1;text-align:center;font-size:.82rem;margin-top:1.2rem">'
        'Four choices. One answer to lock. A new level awaits after every clear.</p>',
        unsafe_allow_html=True,
    )


def render_dashboard():
    """Display the active question, premium progress cards, and prize ladder."""
    level = LEVELS[st.session_state.level_index]
    question_number = st.session_state.question_index + 1
    total_questions = len(st.session_state.current_questions)
    completed_questions = (
        sum(len(item["prizes"]) for item in LEVELS[: st.session_state.level_index])
        + st.session_state.question_index
        + int(st.session_state.game_status == "correct")
    )
    total_game_questions = sum(len(item["prizes"]) for item in LEVELS)

    st.markdown(
        f'<div class="game-header"><div><div class="section-kicker">The hot seat</div>'
        f'<div class="game-greeting">Welcome, {html.escape(st.session_state.player_name)}</div></div>'
        f'<span class="level-pill">✦ {html.escape(level["name"])} · '
        f'Level {st.session_state.level_index + 1} of {len(LEVELS)}</span></div>',
        unsafe_allow_html=True,
    )
    game_column, ladder_column = st.columns([2.35, 1], gap="large")
    with game_column:
        metric_columns = st.columns(3, gap="small")
        statistics = (
            ("◉", "Current Question", f"{question_number} / {total_questions}"),
            ("◆", "Total Winnings", format_prize(st.session_state.current_score)),
            ("♛", "Current Level", html.escape(level["name"])),
        )
        for column, (icon, label, value) in zip(metric_columns, statistics):
            with column:
                st.markdown(
                    f'<div class="stat-card"><div class="stat-label">'
                    f'<span class="stat-icon">{icon}</span>{label}</div>'
                    f'<div class="stat-value">{value}</div></div>',
                    unsafe_allow_html=True,
                )
        st.progress(
            min(completed_questions / total_game_questions, 1.0),
            text=f"GAME PROGRESS  ·  {completed_questions} OF {total_game_questions} QUESTIONS",
        )
        question = st.session_state.current_questions[st.session_state.question_index]
        st.markdown(
            f'<div class="question-card"><div class="question-index">Question '
            f'{question_number} · For {format_prize(level["prizes"][st.session_state.question_index])}'
            f'</div>{html.escape(question["que"])}</div>',
            unsafe_allow_html=True,
        )
        widget_key = (
            f"answer_{st.session_state.game_id}_"
            f"{st.session_state.level_index}_{st.session_state.question_index}"
        )
        selected_answer = st.radio(
            "SELECT YOUR ANSWER",
            options=question["options"],
            index=None,
            key=widget_key,
            format_func=lambda option: (
                f"{answer_label(option).upper()}  ·  {option.split(')', 1)[1].strip()}"
            ),
        )
        st.session_state.selected_answer = selected_answer
        if st.session_state.load_error:
            st.warning(st.session_state.load_error)

        if st.button(
            "🔒  LOCK YOUR ANSWER",
            key=f"submit_{st.session_state.game_id}_{st.session_state.level_index}_{st.session_state.question_index}",
            use_container_width=True,
            disabled=selected_answer is None,
        ):
            submit_answer()
            st.rerun()
    with ladder_column:
        render_prize_ladder()



def render_correct_answer():
    """Celebrate the locked answer and wait for an explicit continue action."""
    is_level_complete = (
        st.session_state.question_index
        == len(st.session_state.current_questions) - 1
    )

    selected = html.escape(st.session_state.selected_answer or "")

    celebration = (
        '<div class="section-kicker">Level cleared · spectacular play</div>'
        if is_level_complete
        else '<div class="section-kicker">The answer is locked</div>'
    )

    st.markdown(
        f'<div class="result-card success"><div class="result-icon">✦</div>{celebration}'
        f'<div class="result-title">CORRECT ANSWER!</div>'
        f'<p class="result-copy">Brilliant, {html.escape(st.session_state.player_name)}. '
        f'Your answer <span class="final-answer">{selected}</span> is correct.</p>'
        f'<div class="result-prize">You earned {format_prize(st.session_state.prize_earned)}</div>'
        f'<div class="result-total">Updated total winnings · '
        f'<strong>{format_prize(st.session_state.current_score)}</strong></div></div>',
        unsafe_allow_html=True,
    )

    if is_level_complete:
        if st.session_state.level_index == len(LEVELS) - 1:
            button_label = "✦  REVEAL MY FINAL WINNINGS  ✦"
        else:
            next_level = LEVELS[st.session_state.level_index + 1]["name"]
            button_label = f"✦  CONTINUE TO {next_level.upper()}  ✦"
    else:
        button_label = "✦  NEXT QUESTION  ✦"

    if st.button(button_label, key="next_after_correct", use_container_width=True):
        advance_after_correct_answer()
        st.rerun()



def render_game_over():
    """Show the missed answer and final winnings in a cinematic game-over screen."""
    selected = html.escape(st.session_state.selected_answer or "")
    correct = html.escape(st.session_state.correct_answer or "")
    st.markdown(
        f'<div class="result-card over"><div class="result-icon">◈</div>'
        f'<div class="section-kicker">Every great journey begins with courage</div>'
        f'<div class="result-title" style="color:#f18a8d">GAME OVER</div>'
        f'<p class="result-copy">That was a tough question, {html.escape(st.session_state.player_name)}. '
        f'Your answer was <span class="final-answer">{selected}</span>.</p>'
        f'<div class="final-answer"><strong>Correct answer:</strong> {correct}</div>'
        f'<div class="result-prize">Final winnings · {format_prize(st.session_state.current_score)}</div>'
        f'<p class="result-copy">You played with heart. Take what you learned and come back stronger.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if st.button("↻  PLAY AGAIN", key="play_again_over", use_container_width=True):
        start_new_game(st.session_state.player_name)
        st.rerun()


def render_winner():
    """Deliver the grand-prize finale after completing every question."""
    if not st.session_state.celebration_shown:
        st.balloons()
        st.session_state.celebration_shown = True
    st.markdown(
        '<div class="result-card winner"><div class="result-icon">🏆</div>'
        '<div class="eyebrow">A moment for the history books</div>'
        '<div class="result-title">CONGRATULATIONS,<br>CROREPATI!</div>'
        '<div class="result-prize">YOU HAVE WON ₹1 CRORE!</div>'
        f'<p class="result-copy">{html.escape(st.session_state.player_name)}, '
        'you conquered every level and answered every question correctly.</p>'
        f'<div class="final-answer">Final winnings · {format_prize(st.session_state.current_score)}</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    if st.button("✦  PLAY AGAIN  ✦", key="play_again_winner", use_container_width=True):
        start_new_game(st.session_state.player_name)
        st.rerun()


def main():
    """Run the Streamlit application."""
    st.set_page_config(
        page_title="KBC Quiz",
        page_icon="🏆",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    initialize_session_state()
    inject_styles()
    render_sidebar()

    if st.session_state.game_status == "welcome":
        render_welcome()
    elif st.session_state.game_status == "playing":
        render_dashboard()
    elif st.session_state.game_status == "correct":
        render_correct_answer()
    elif st.session_state.game_status == "game_over":
        render_game_over()
    elif st.session_state.game_status == "won":
        render_winner()


if __name__ == "__main__":
    main()
