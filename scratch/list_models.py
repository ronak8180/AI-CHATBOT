import google.generativeai as genai
import os

os.environ["GOOGLE_API_KEY"] = "AIzaSyBeytWUK0l512oW2HN2rigidEbV6ey-pmo"
genai.configure(api_key=os.environ["GOOGLE_API_KEY"])

print("--- Available Models ---")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)
