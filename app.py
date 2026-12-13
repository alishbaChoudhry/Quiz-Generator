import streamlit as st
from groq import Groq

# Page Configuration
st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="📝",
    layout="centered"
)

# Application Title
st.title("📝 AI Quiz Generator")
st.write("Generate quizzes instantly with Artificial Intelligence!")

# API Key
api_key = st.sidebar.text_input(
    "Enter your Groq API Key",
    type="password"
)

# Quiz Settings
st.subheader("Create Your Quiz")

topic = st.text_input(
    "Enter Quiz Topic",
    placeholder="e.g. Python, Database, Artificial Intelligence"
)

difficulty = st.selectbox(
    "Select Difficulty",
    ["Easy", "Medium", "Hard"]
)

num_questions = st.slider(
    "Number of Questions",
    min_value=1,
    max_value=20,
    value=5
)

question_type = st.selectbox(
    "Question Type",
    ["Multiple Choice Questions (MCQs)", "True / False"]
)

language = st.selectbox(
    "Select Language",
    ["English", "Urdu"]
)


# Generate Quiz Function
def generate_quiz(topic, difficulty, num_questions,
                  question_type, language, api_key):

    client = Groq(api_key=api_key)

    prompt = f"""
    You are an expert quiz generator.

    Generate a quiz with the following details:

    Topic: {topic}
    Difficulty: {difficulty}
    Number of Questions: {num_questions}
    Question Type: {question_type}
    Language: {language}

    Instructions:
    1. Generate exactly {num_questions} questions.
    2. Keep questions relevant to the given topic.
    3. For MCQs, provide exactly four options (A, B, C, D).
    4. For True/False, provide two options.
    5. Include the correct answer for each question.
    6. Provide a short explanation for each answer.
    7. Number all questions properly.
    8. Keep the formatting clean and readable.

    Display the answer key at the end under a separate
    heading named "Answer Key".
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You are a professional educational quiz generator."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7,
        max_completion_tokens=3000
    )

    return response.choices[0].message.content


# Generate Button
if st.button("🚀 Generate Quiz", use_container_width=True):

    if not api_key:
        st.error("Please enter your Groq API Key.")

    elif not topic.strip():
        st.warning("Please enter a quiz topic.")

    else:
        try:
            with st.spinner("Generating your quiz..."):

                quiz = generate_quiz(
                    topic,
                    difficulty,
                    num_questions,
                    question_type,
                    language,
                    api_key
                )

            st.success("Your quiz has been generated!")

            st.divider()

            st.subheader("📚 Your Generated Quiz")

            st.markdown(quiz)

            st.download_button(
                label="📥 Download Quiz",
                data=quiz,
                file_name="generated_quiz.txt",
                mime="text/plain",
                use_container_width=True
            )

        except Exception as e:
            st.error(f"Something went wrong: {e}")


# Footer
st.divider()

st.caption("AI Quiz Generator | Powered by Groq API")