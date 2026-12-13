import streamlit as st
from groq import Groq
import json


st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="📝",
    layout="wide"
)


st.markdown("""
<style>
.stApp {
    background-color: #f5f8fc;
}

.block-container {
    padding-top: 2rem;
}

h1 {
    color: #1e3a5f;
}

h2, h3 {
    color: #24476b;
}

.stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #1d4ed8;
    color: white;
}

.card {
    background-color: white;
    padding: 25px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    margin-bottom: 15px;
}
</style>
""", unsafe_allow_html=True)


defaults = {
    "quiz": None,
    "submitted": False,
    "answers": {},
    "result": None,
    "review": None,
    "navigation": "Home",
    "question_type": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_quiz():

    st.session_state.quiz = None
    st.session_state.submitted = False
    st.session_state.answers = {}
    st.session_state.result = None
    st.session_state.review = None
    st.session_state.question_type = None


def open_generate_page():

    st.session_state.navigation = "Generate Quiz"


def generate_quiz(topic, difficulty, count, qtype,
                  language, instructions, api_key):

    client = Groq(api_key=api_key)

    if qtype == "MCQs":

        options_instruction = """
        Provide exactly four options for every question.
        """

    elif qtype == "True/False":

        options_instruction = """
        Provide exactly two options: True and False.
        """

    else:

        options_instruction = """
        Provide an empty options list for every question.
        Questions must require a short written answer.
        """

    prompt = f"""
Generate an educational quiz.

Topic: {topic}
Difficulty: {difficulty}
Number of questions: {count}
Question type: {qtype}
Language: {language}
Additional instructions: {instructions}

Return ONLY valid JSON in this format:

{{
    "title": "Quiz Title",
    "questions": [
        {{
            "question": "Question text",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct_answer": "Option A",
            "explanation": "Explanation of the correct answer"
        }}
    ]
}}

Rules:

1. Generate exactly {count} questions.
2. Questions must match the selected difficulty.
3. {options_instruction}
4. For short answer questions, correct_answer must contain the expected answer.
5. Every question must have an explanation.
6. Use the selected language.
7. Return JSON only.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You are an expert educational quiz generator. Return valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.7,
        max_completion_tokens=6000
    )

    quiz = json.loads(
        response.choices[0].message.content
    )

    questions = quiz.get("questions")

    if not isinstance(questions, list) or len(questions) != count:

        raise ValueError(
            "AI generated an incorrect number of questions. Please try again."
        )

    for question in questions:

        required = [
            "question",
            "options",
            "correct_answer",
            "explanation"
        ]

        if not all(key in question for key in required):

            raise ValueError("Incomplete question received from AI.")

        if not isinstance(question["options"], list):

            raise ValueError("Invalid question options.")

        if qtype == "MCQs" and len(question["options"]) != 4:

            raise ValueError("Each MCQ must have four options.")

        if qtype == "True/False":

            if len(question["options"]) != 2:

                raise ValueError("True/False questions need two options.")

            if set(question["options"]) != {"True", "False"}:

                raise ValueError("Invalid True/False options.")

        if qtype == "Short Answer" and question["options"]:

            raise ValueError("Short answer questions should not have options.")

        if not question["correct_answer"]:

            raise ValueError("Missing correct answer.")

    return quiz


def evaluate_short_answers(quiz, answers, api_key):

    client = Groq(api_key=api_key)

    submitted_answers = []

    for i, question in enumerate(quiz["questions"]):

        submitted_answers.append({
            "question": question["question"],
            "expected_answer": question["correct_answer"],
            "student_answer": answers[i]
        })

    prompt = f"""
Evaluate the student's short answers.

Compare the meaning of the student's answer with the expected answer.

Accept answers with equivalent meaning even if the wording is different.

Answers:
{json.dumps(submitted_answers, ensure_ascii=False)}

Return JSON only in this format:

{{
    "results": [
        {{
            "correct": true,
            "feedback": "Explanation of evaluation"
        }}
    ]
}}

Return exactly one result per question.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You are a fair educational answer evaluator. Return valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0,
        max_completion_tokens=3000
    )

    data = json.loads(
        response.choices[0].message.content
    )

    results = data.get("results")

    if not isinstance(results, list) or len(results) != len(quiz["questions"]):

        raise ValueError("AI returned incomplete evaluation results.")

    for item in results:

        if not isinstance(item.get("correct"), bool):

            raise ValueError("Invalid evaluation result.")

        if "feedback" not in item:

            raise ValueError("Missing evaluation feedback.")

    return results


st.sidebar.title("AI Quiz Generator")

pages = ["Home", "Generate Quiz", "Take Quiz", "Results"]

current_index = pages.index(st.session_state.navigation)

page = st.sidebar.radio(
    "Navigation",
    pages,
    index=current_index
)

st.session_state.navigation = page

st.sidebar.divider()

api_key = st.sidebar.text_input(
    "Groq API Key",
    type="password"
)

st.sidebar.caption("Powered by Groq AI")


if page == "Home":

    st.title("AI Quiz Generator")

    st.write(
        "Create smart quizzes on any topic using Artificial Intelligence."
    )

    st.divider()

    st.subheader("Welcome to AI Quiz Generator!")

    st.write(
        "An AI-powered application that helps students "
        "practice their knowledge and test their understanding."
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("""
        <div class="card">
        <h3>AI Generation</h3>
        <p>Generate questions instantly using Groq AI.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="card">
        <h3>Interactive Quiz</h3>
        <p>Attempt questions and select your answers.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown("""
        <div class="card">
        <h3>Instant Results</h3>
        <p>Calculate your score and check explanations.</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("How It Works")

    st.write("""
    1. Enter your quiz topic.
    2. Select difficulty and question type.
    3. Generate your quiz using AI.
    4. Attempt the quiz.
    5. Submit your answers and check results.
    """)

    st.divider()

    if st.button("Create Quiz", use_container_width=True):

        open_generate_page()
        st.rerun()


elif page == "Generate Quiz":

    st.title("Generate Your Quiz")

    st.write("Customize your quiz according to your needs.")

    st.divider()

    topic = st.text_input(
        "Quiz Topic",
        placeholder="Example: Python, Database, Artificial Intelligence"
    )

    col1, col2 = st.columns(2)

    with col1:

        difficulty = st.selectbox(
            "Difficulty Level",
            ["Easy", "Medium", "Hard"]
        )

        qtype = st.selectbox(
            "Question Type",
            ["MCQs", "True/False", "Short Answer"]
        )

    with col2:

        count = st.number_input(
            "Number of Questions",
            min_value=1,
            max_value=50,
            value=5,
            step=1
        )

        language = st.selectbox(
            "Language",
            ["English", "Urdu"]
        )

    instructions = st.text_area(
        "Additional Instructions (Optional)",
        placeholder="Example: Focus on basic concepts."
    )

    st.divider()

    if st.button("Generate Quiz", use_container_width=True):

        if not api_key:

            st.error("Please enter your Groq API Key in the sidebar.")

        elif not topic.strip():

            st.warning("Please enter a quiz topic.")

        else:

            try:

                with st.spinner("AI is generating your quiz..."):

                    quiz = generate_quiz(
                        topic,
                        difficulty,
                        int(count),
                        qtype,
                        language,
                        instructions,
                        api_key
                    )

                reset_quiz()

                st.session_state.quiz = quiz
                st.session_state.question_type = qtype

                st.success("Your quiz has been generated successfully!")

                st.info("Go to Take Quiz to attempt your quiz.")

            except Exception as e:

                st.error(f"Error generating quiz: {e}")


elif page == "Take Quiz":

    st.title("Take Your Quiz")

    quiz = st.session_state.quiz

    if quiz is None:

        st.warning("Please generate a quiz first.")

        if st.button("Create Quiz"):

            open_generate_page()
            st.rerun()

    elif st.session_state.submitted:

        st.success("Quiz submitted successfully!")

        st.write("Your answers have been submitted.")

        if st.button("View Results", use_container_width=True):

            st.session_state.navigation = "Results"
            st.rerun()

    else:

        st.subheader(quiz.get("title", "Your Quiz"))

        st.write(f"Total Questions: {len(quiz['questions'])}")

        st.divider()

        qtype = st.session_state.question_type

        with st.form("quiz_form"):

            answers = {}

            for i, question in enumerate(quiz["questions"]):

                st.markdown(f"### Question {i + 1}")

                st.write(question["question"])

                if qtype == "Short Answer":

                    selected = st.text_input(
                        "Write your answer:",
                        key=f"question_{i}"
                    )

                    answers[i] = selected

                else:

                    selected = st.radio(
                        "Select your answer:",
                        question["options"],
                        key=f"question_{i}",
                        index=None
                    )

                    answers[i] = selected

                st.divider()

            submitted = st.form_submit_button(
                "Submit Quiz",
                use_container_width=True
            )

            if submitted:

                unanswered = [
                    i + 1
                    for i, answer in answers.items()
                    if answer is None or not str(answer).strip()
                ]

                if unanswered:

                    st.warning(
                        f"Please answer all questions. Unanswered: {unanswered}"
                    )

                elif not api_key:

                    st.error("Please enter your Groq API Key in the sidebar.")

                else:

                    try:

                        with st.spinner("Checking your answers..."):

                            if qtype == "Short Answer":

                                review = evaluate_short_answers(
                                    quiz,
                                    answers,
                                    api_key
                                )

                            else:

                                review = []

                                for i, question in enumerate(quiz["questions"]):

                                    is_correct = (
                                        answers[i] == question["correct_answer"]
                                    )

                                    review.append({
                                        "correct": is_correct,
                                        "feedback": question["explanation"]
                                    })

                            score = sum(
                                1 for item in review if item["correct"]
                            )

                            total = len(quiz["questions"])

                            percentage = (score / total) * 100

                            st.session_state.answers = answers

                            st.session_state.review = review

                            st.session_state.result = {
                                "score": score,
                                "total": total,
                                "percentage": percentage
                            }

                            st.session_state.submitted = True

                        st.success("Quiz submitted successfully!")

                        st.rerun()

                    except Exception as e:

                        st.error(f"Error checking answers: {e}")

elif page == "Results":

    st.title("Quiz Results")

    quiz = st.session_state.quiz

    result = st.session_state.result

    if quiz is None or result is None:

        st.info("Please generate and complete a quiz first.")

        if st.button("Create New Quiz", use_container_width=True):

            reset_quiz()

            open_generate_page()

            st.rerun()

    else:

        score = result["score"]

        total = result["total"]

        percentage = result["percentage"]

        st.subheader("Your Performance")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric("Total Questions", total)

        with col2:

            st.metric("Correct Answers", score)

        with col3:

            st.metric("Percentage", f"{percentage:.1f}%")

        st.progress(percentage / 100)

        if percentage >= 80:

            st.success("Excellent Work! Keep it up!")

        elif percentage >= 50:

            st.info("Good Effort! Keep Practicing!")

        else:

            st.warning("Keep Learning! You can improve!")

        st.divider()

        st.subheader("Answer Review")

        for i, question in enumerate(quiz["questions"]):

            user_answer = st.session_state.answers[i]

            correct_answer = question["correct_answer"]

            review = st.session_state.review[i]

            st.markdown(f"### Question {i + 1}")

            st.write(question["question"])

            st.write(f"Your Answer: {user_answer}")

            st.write(f"Correct Answer: {correct_answer}")

            if review["correct"]:

                st.success("Correct Answer")

            else:

                st.error("Incorrect Answer")

            st.info(
                f"Explanation: {review['feedback']}"
            )

            st.divider()

        report = f"""
AI QUIZ GENERATOR - RESULT REPORT

Quiz: {quiz.get('title', 'Quiz')}

Total Questions: {total}
Correct Answers: {score}
Incorrect Answers: {total - score}
Percentage: {percentage:.1f}%

"""

        for i, question in enumerate(quiz["questions"]):

            report += f"""
Question {i + 1}: {question['question']}

Your Answer: {st.session_state.answers[i]}
Correct Answer: {question['correct_answer']}

Explanation: {st.session_state.review[i]['feedback']}

"""

        st.download_button(
            "Download Result Report",
            data=report,
            file_name="quiz_results.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.divider()

        if st.button("Generate New Quiz", use_container_width=True):

            reset_quiz()

            open_generate_page()

            st.rerun()

st.divider()

st.markdown(
    "<center>AI Quiz Generator | Powered by Groq AI</center>",
    unsafe_allow_html=True
)
