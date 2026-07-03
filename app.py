from crewai import Agent, Task, Crew, LLM
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pytz
import os

load_dotenv()

llm=LLM(
    model="groq/llama-3.3-70b-versatile",
    temperature =0.3
)

# Smart Interview Scheduler Logic
def get_next_available_slot():
    india = pytz.timezone("Asia/Kolkata")
    now = datetime.now(india)
    days_ahead = 1
    while True:
        interview_day = now + timedelta(days=days_ahead)
        if interview_day.weekday() < 5:  # Weekday (0=Mon, 4=Fri)
            break
        days_ahead += 1

    # Define preferred slots
    slots = ["10:00 AM IST", "2:00 PM IST", "4:00 PM IST"]
    return interview_day.strftime("%A, %d %B %Y"), slots[0]  # Pick earliest slot

interview_date, interview_time = get_next_available_slot()
interview_date, interview_time
resume_text = """
Name: Hemalatha Ramagiri
Skills: Python, SQL, Power BI, Excel, Tableau
Experience: 5 years as Business Analyst at Infosys
Education: B.E Computer science
"""
# --- Agent Definitions ---

# Agent 1: Resume Screener
resume_screener = Agent(
    role="Resume Screener",
    goal="Evaluate if the candidate is suitable for the Senior Data Analyst role at Aaitech",
    backstory="An experienced HR professional working at Aaitech who understands exactly what the team needs in a top-tier data analyst.",
    llm=llm,
    verbose=True
)

# Agent 2: HR Assistant
hr_assistant = Agent(
    role="HR Email Assistant",
    goal="Craft tailored emails based on the screening result",
    backstory="A professional communicator at Aaitech who ensures every candidate is treated with respect, sending clear and empathetic messages whether selected or not selected",
    llm=llm,
    verbose=True
)

# Task 1: Screen Resume
screen_resume = Task(
    description=f"""
    This is a high-level role requiring:
    - 3+ years of experience in data analysis
    - Advanced Python and BI expertise
    - Any one of the BI tool expertise is must

    # Task 1: Resume Screening

    Resume:
    {resume_text}

    Reply ONLY with either:
    - 'Suitable: <short justification>'
    - 'Not Suitable: <short reason>'
    """,

    agent=resume_screener,

    expected_output="Suitable/Not Suitable and a one-line justification."
)
# Task 2: Send Email If Selected
interview_email = Task(
    description=f"""
Based on the resume screening result, write an email to the candidate on behalf of Aaitech:

If 'Suitable':
    generate a professional email to invite them for an interview.

Interview Details:
    - Role: Data Analyst
    - Date: {interview_date}
    - Time: {interview_time}
    - Mode: Google Meet (link can be shared one hour before the interview)

Be polite and professional and clearly branded as coming from Aaitech.

If 'Not Suitable':
    - Inform the candidate that they were not selected.
    - Keep the response very short and crisp less than 30 words.

Keep the tone warm, professional, and clearly branded as coming from Aaitech.
""",

    agent=hr_assistant,

    expected_output="Final email content for the candidate."
)
# Create Crew
crew = Crew(
    agents=[resume_screener, hr_assistant],
    tasks=[screen_resume, interview_email],
    verbose=True
)
#Run Crew
result = crew.kickoff()
print(result)