
try:
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import PromptTemplate
    print("Imports successful")
    
    llm = ChatOpenAI(model="gpt-4", api_key="sk-test")
    print("LLM initialized successfully")
    
    prompt = PromptTemplate(template="test {foo}", input_variables=["foo"])
    print("PromptTemplate initialized successfully")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
