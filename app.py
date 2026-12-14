import streamlit as st
import os
import json
from groq import Groq
from dotenv import load_dotenv
from docx import Document
from datetime import datetime

load_dotenv()

st.set_page_config(
    page_title="Prompt Role-Play Challenge",
    page_icon="🎭",
    layout="wide"
)

st.title("🎭 Prompt Role-Play Challenge")
st.write("Explore how assigning professional roles changes AI responses.")

api_key = os.getenv("GROQ_API_KEY")

roles = {
    "Teacher": """Act as an experienced computer science teacher.
Explain Artificial Intelligence to a beginner student.
Use simple English, practical examples and a short summary.""",

    "HR Manager": """Act as an experienced HR Manager.
Conduct a mock interview for a fresher applying
for a Junior Software Developer position.
Ask relevant questions and provide professional feedback.""",

    "Career Advisor": """Act as a professional Career Advisor.
Guide a final-year B.Tech IT student who wants
to build a career in Generative AI.
Provide skills, a learning roadmap and career advice.""",

    "Project Manager": """Act as an experienced Software Project Manager.
Create a development plan for a college AI project.
Include objectives, tasks, timeline, team responsibilities
and expected outcomes.""",

    "Event Planner": """Act as a professional Event Planner.
Organize a one-day technical fest at an engineering college.
Include budget planning, schedule, activities and responsibilities."""
}

if "results" not in st.session_state:
    st.session_state.results = {}

st.subheader("Professional Roles")

selected_roles = st.multiselect(
    "Select roles to test",
    list(roles.keys()),
    default=list(roles.keys())
)

if st.button("🚀 Generate & Compare Responses",
             type="primary",
             use_container_width=True):

    if not api_key:
        st.error("Please add your Groq API key in the .env file.")

    elif not selected_roles:
        st.warning("Please select at least one role.")

    else:
        try:
            client = Groq(api_key=api_key)
            results = {}

            progress = st.progress(0)
            status = st.empty()

            for index, role in enumerate(selected_roles):

                status.write(f"Generating response as {role}...")

                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an AI assistant. Follow the professional role carefully."
                        },
                        {
                            "role": "user",
                            "content": roles[role]
                        }
                    ],
                    temperature=0.7,
                    max_tokens=1200
                )

                results[role] = {
                    "prompt": roles[role],
                    "response": response.choices[0].message.content
                }

                progress.progress((index + 1) / len(selected_roles))

            st.session_state.results = results
            status.success("All selected role responses generated!")

        except Exception as e:
            st.error(f"Error: {e}")

# Display generated responses
if st.session_state.results:

    st.divider()
    st.subheader("📊 Generated AI Responses")

    for role, data in st.session_state.results.items():

        with st.expander(f"🎭 {role}", expanded=True):
            st.markdown("**Original Prompt:**")
            st.write(data["prompt"])

            st.markdown("**AI Generated Response:**")
            st.write(data["response"])

    # Create Word document
    if st.button("📄 Prepare Word Document"):

        doc = Document()
        doc.add_heading("Prompt Role-Play Challenge", 0)

        doc.add_paragraph(
            "InAmigos Foundation - Prompt Engineering Internship"
        )

        doc.add_paragraph(
            "Objective: Understand how assigning professional roles "
            "influences AI-generated responses."
        )

        for role, data in st.session_state.results.items():

            doc.add_heading(role, level=1)

            doc.add_heading("Prompt", level=2)
            doc.add_paragraph(data["prompt"])

            doc.add_heading("Generated AI Response", level=2)
            doc.add_paragraph(data["response"])

        doc.add_heading("Conclusion", level=1)
        doc.add_paragraph(
            "The experiment demonstrates that assigning different "
            "professional roles changes the perspective, tone, "
            "structure and focus of AI-generated responses."
        )

        doc.add_paragraph(
            "Developed by R.G. Praveen"
        )

        filename = "Prompt_Roleplay_Challenge.docx"
        doc.save(filename)

        with open(filename, "rb") as file:
            st.download_button(
                "⬇️ Download Word Document",
                data=file,
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

    # Save original results as JSON
    json_data = json.dumps(
        st.session_state.results,
        indent=4
    )

    st.download_button(
        "💾 Save Original Prompts & Responses (JSON)",
        data=json_data,
        file_name="roleplay_original_data.json",
        mime="application/json"
    )