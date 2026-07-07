try:
    from langchain.chains import RetrievalQA
    print("Found in langchain.chains")
except ImportError:
    print("Not found in langchain.chains")

try:
    from langchain_classic.chains import RetrievalQA
    print("Found in langchain_classic.chains")
except ImportError:
    print("Not found in langchain_classic.chains")

try:
    from langchain.prompts import PromptTemplate
    print("Found in langchain.prompts")
except ImportError:
    print("Not found in langchain.prompts")

try:
    from langchain_core.prompts import PromptTemplate
    print("Found in langchain_core.prompts")
except ImportError:
    print("Not found in langchain_core.prompts")
