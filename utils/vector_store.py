import chromadb


client = chromadb.Client()


collection = client.get_or_create_collection(

    name="employees"

)


def add_resume(

    file_name,

    resume_text

):

    collection.add(

        ids=[file_name],

        documents=[resume_text]

    )


def search_resume(

    question

):

    return collection.query(

        query_texts=[question],

        n_results=3

    )