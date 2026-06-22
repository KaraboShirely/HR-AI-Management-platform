def recruiter_agent(

    llm,

    resume_text

):

    prompt = f"""

    You are a senior recruiter.

    Analyze:

    {resume_text}

    """

    return llm.invoke(

        prompt

    ).content