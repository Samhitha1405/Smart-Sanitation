from langchain import OpenAI, LLMChain

class SwachhAgent:
    def __init__(self):
        self.llm = OpenAI(temperature=0.5)

    def run(self, prompt):
        chain = LLMChain(llm=self.llm, prompt=prompt)
        response = chain.run()
        return response

agent = SwachhAgent()