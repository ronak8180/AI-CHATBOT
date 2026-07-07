try:
    from langchain.retrievers import EnsembleRetriever
    print("Found in langchain.retrievers")
except ImportError:
    print("Not found in langchain.retrievers")

try:
    from langchain_core.retrievers import EnsembleRetriever
    print("Found in langchain_core.retrievers")
except ImportError:
    print("Not found in langchain_core.retrievers")

try:
    from langchain.retrievers.ensemble import EnsembleRetriever
    print("Found in langchain.retrievers.ensemble")
except ImportError:
    print("Not found in langchain.retrievers.ensemble")

try:
    from langchain_classic.retrievers import EnsembleRetriever
    print("Found in langchain_classic.retrievers")
except ImportError:
    print("Not found in langchain_classic.retrievers")
