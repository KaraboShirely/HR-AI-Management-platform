def employee_agent(llm):

    question = input(
        "Employee Question:"
    )

    answer = llm.invoke(

        f"""

        You are NIT Employee AI.

        Answer:

        {question}

        """

    )

    return answer.content