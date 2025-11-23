import google.generativeai as genai

genai.configure(api_key="AIzaSyCU2SPPzzTj2nQmrHqg5nFV4ur0QZIMtvk")

for m in genai.list_models():
    print(m.name, m.supported_generation_methods)
