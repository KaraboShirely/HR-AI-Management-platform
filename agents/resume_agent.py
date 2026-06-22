from langchain_core.prompts import ChatPromptTemplate

from utils.prompts import resume_prompt


def resume_agent(

    llm,

    resume_text

):

    prompt = ChatPromptTemplate.from_template(

        resume_prompt

    )

    chain = prompt | llm

    response = chain.invoke(

        {

            "resume": resume_text

        }

    )

    return response.content