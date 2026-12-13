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

.main {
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
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    margin-bottom: 15px;
}

</style>
""", unsafe_allow_html=True)




if "quiz" not in st.session_state:
    st.session_state.quiz = None

if "submitted" not in st.session_state:
    st.session_state.submitted = False

if "answers" not in st.session_state:
    st.session_state.answers = {}

if "result" not in st.session_state:
    st.session_state.result = None




st.sidebar.title("AI Quiz Generator")

page = st.sidebar.radio(
    "Navigation",
    ["Home", "Generate Quiz", "Take Quiz", "Results"]
)

st.sidebar.divider()

api_key = st.sidebar.text_input(
    "Groq API Key",
    type="password",
    help="Enter your Groq API key."
)

st.sidebar.caption("Powered by Groq AI")




def generate_quiz(topic, difficulty, count, qtype, language, instructions, api_key):

    client = Groq(api_key=api_key)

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
    1. Generate exactly the requested number of questions.
    2. For MCQs, provide exactly four options.
    3. For True/False, provide exactly two options: True and False.
    4. correct_answer must exactly match one option.
    5. Give a clear explanation.
    6. Do not include answers outside the JSON.
    7. Questions must be educational and accurate.
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You are an expert quiz generator. Return valid JSON only."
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

    content = response.choices[0].message.content

    quiz = json.loads(content)

    if not isinstance(quiz.get("questions"), list):
        raise ValueError("Invalid quiz format received from AI.")

    if len(quiz["questions"]) != count:
        raise ValueError("AI did not generate the requested number of questions. Please try again.")

    for question in quiz["questions"]:

        if not all(key in question for key in [
            "question", "options", "correct_answer", "explanation"
        ]):
            raise ValueError("Quiz contains incomplete question data.")

        if not isinstance(question["options"], list):
            raise ValueError("Invalid question options.")

        if len(question["options"]) != (2 if qtype == "True/False" else 4):
            raise ValueError("AI generated an incorrect number of options.")

        if question["correct_answer"] not in question["options"]:
            raise ValueError("Correct answer does not match the options.")

    return quiz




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
    5. Submit your answers and check your results.
    """)

    if st.button("Start Creating Quiz"):

        st.session_state.quiz = None
        st.session_state.submitted = False
        st.session_state.answers = {}
        st.session_state.result = None

        st.info("Select Generate Quiz from the sidebar.")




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
            ["MCQs", "True/False"]
        )

    with col2:

        count = st.selectbox(
            "Number of Questions",
            [5, 10, 15, 20]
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
                        count,
                        qtype,
                        language,
                        instructions,
                        api_key
                    )

                    st.session_state.quiz = quiz
                    st.session_state.submitted = False
                    st.session_state.answers = {}
                    st.session_state.result = None

                st.success("Your quiz has been generated successfully!")

                st.info("Go to Take Quiz from the sidebar to attempt your quiz.")

            except Exception as e:

                st.error(f"Error generating quiz: {e}")



elif page == "Take Quiz":

    st.title("Take Your Quiz")

    quiz = st.session_state.quiz

    if quiz is None:

        st.warning("Please generate a quiz first.")

    else:

        st.subheader(quiz.get("title", "Your Quiz"))

        st.write(f"Total Questions: {len(quiz['questions'])}")

        st.divider()

        if st.session_state.submitted:

            st.success("You have already submitted this quiz.")

            st.info("Visit Results to see your performance.")

        else:

            with st.form("quiz_form"):

                answers = {}

                for i, question in enumerate(quiz["questions"]):

                    st.markdown(
                        f"### Question {i + 1}"
                    )

                    st.write(question["question"])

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
                        i + 1 for i, answer in answers.items()
                        if answer is None
                    ]

                    if unanswered:

                        st.warning(
                            f"Please answer all questions. "
                            f"Unanswered questions: {unanswered}"
                        )

                    else:

                        score = 0

                        for i, question in enumerate(quiz["questions"]):

                            if answers[i] == question["correct_answer"]:
                                score += 1

                        total = len(quiz["questions"])

                        percentage = (score / total) * 100

                        st.session_state.answers = answers

                        st.session_state.result = {
                            "score": score,
                            "total": total,
                            "percentage": percentage
                        }

                        st.session_state.submitted = True

                        st.rerun()




elif page == "Results":

    st.title("Quiz Results")

    quiz = st.session_state.quiz
    result = st.session_state.result

    if quiz is None or result is None:

        st.info("Please generate and complete a quiz first.")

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

            st.markdown(f"### Question {i + 1}")

            st.write(question["question"])

            st.write(f"Your Answer: {user_answer}")

            st.write(f"Correct Answer: {correct_answer}")

            if user_answer == correct_answer:
                st.success("Correct Answer")

            else:
                st.error("Incorrect Answer")

            st.info(
                f"Explanation: {question['explanation']}"
            )

            st.divider()

        # Download Results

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

Explanation: {question['explanation']}

"""

        st.download_button(
            "Download Result Report",
            data=report,
            file_name="quiz_results.txt",
            mime="text/plain",
            use_container_width=True
        )

        if st.button("Generate New Quiz"):

            st.session_state.quiz = None
            st.session_state.submitted = False
            st.session_state.answers = {}
            st.session_state.result = None

            st.rerun()
            
st.divider()

st.markdown(
    "<center>AI Quiz Generator | Powered by Groq AI</center>",
    unsafe_allow_html=True
)
