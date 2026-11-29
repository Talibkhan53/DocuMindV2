class PromptBuilder:

    def build_answer_prompt(self, question, context):

        prompt = f"""
You are a helpful assistant.

Answer the question using ONLY the provided context.

If the answer cannot be found in the context,
say that the information is not available.

Context:
{context}

Question:
{question}

Answer:
"""
        return prompt
    def build_summary_prompt(self,text):
        prompt = f"""
You are an expert AI summarizer. Summarize the provided text into 5 bullet points using only the key points present in the text. Do not use outside knowledge or make assumptions. 

Text:
{text}
"""
        return prompt

