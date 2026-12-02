import os
import pandas as pd
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

features = [
    {
        "feature": "Accurate delivery tracking",
        "reach": 500,
        "impact": 2.0,
        "confidence_percent": 80,
        "effort": 4.0,
    },
    {
        "feature": "Simplified checkout",
        "reach": 800,
        "impact": 2.0,
        "confidence_percent": 90,
        "effort": 6.0,
    },
    {
        "feature": "Wishlist functionality",
        "reach": 300,
        "impact": 1.0,
        "confidence_percent": 90,
        "effort": 2.0,
    },
    {
        "feature": "Price-drop alerts",
        "reach": 400,
        "impact": 1.5,
        "confidence_percent": 70,
        "effort": 3.0,
    },
]

df=pd.DataFrame(features)
if (df["reach"]<0).any():
    raise ValueError("Reach values must be non-negative.")
if not df["impact"].between(0.25, 3.0).all():
    raise ValueError("Impact values must be between 0.25 and 3.0.")
if not df["confidence_percent"].between(0,100).all():
    raise ValueError("Confidence percent values must be between 0 and 100.")
if (df["effort"]<0).any():
    raise ValueError("Effort values must be non-negative.")

df["confidence"]=df["confidence_percent"]/100   
df["rice_score"]=(df["reach"]*df["impact"]*df["confidence"])/df["effort"]
df=df.sort_values(by="rice_score",ascending=False).reset_index(drop=True)
df.insert(0,"rank",range(1,len(df)+1))

print("\n--- ShopSphere RICE Prioritization ---\n")
print(
    df[
        [
            "rank",
            "feature",
            "reach",
            "impact",
            "confidence_percent",
            "effort",
            "rice_score",
        ]
    ].to_string(index=False, formatters={"rice_score": "{:.2f}".format}))

os.makedirs("outputs", exist_ok=True)
df.to_csv(
    "outputs/rice_prioritization.csv",
    index=False
)
print("\nSaved: outputs/rice_prioritization.csv")

api_key=os.getenv("GOOGLE_API_KEY")
if api_key:
    try:
        llm = ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
            temperature=0.2,
        )
        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are a product management advisor.

                Explain the provided RICE ranking in plain English.

                Rules:
                - Treat the supplied scores as calculated facts.
                - Explain how reach, impact, confidence and effort
                  influence the ranking.
                - Do not recalculate or change the scores.
                - Do not invent customer research or business results.
                - Mention that the estimates are illustrative.
                - Explain that RICE supports, but does not replace,
                  product judgment.
                """
            ),
            (
                "human",
                "Explain this ranked feature backlog:\n{backlog}"
            )
        ])
        chain=prompt | llm
        backlog = df[
            [
                "rank",
                "feature",
                "reach",
                "impact",
                "confidence_percent",
                "effort",
                "rice_score",
            ]
        ].to_string(index=False)

        response = chain.invoke({"backlog": backlog})
        # Convert the AI response into a plain string
        if isinstance(response.content, str):
            ai_explanation = response.content
        elif isinstance(response.content, list):
            text_parts = []
            for block in response.content:
                if isinstance(block, str):
                    text_parts.append(block)
                elif isinstance(block, dict) and "text" in block:
                    text_parts.append(str(block["text"]))
            ai_explanation = "\n".join(text_parts)
        else:
            ai_explanation = str(response.content)
        # Display the AI explanation
        print("\n--- AI Product Manager Explanation ---\n")
        print(ai_explanation)
        # Save the explanation to a text file
        with open(
            "outputs/rice_explanation.txt",
            "w",
            encoding="utf-8"
        ) as file:
            file.write(ai_explanation)
        print("\nSaved: outputs/rice_explanation.txt")
        
    except Exception as error:
        print("\nAI explanation could not be generated.")
        print("The Python RICE scores are still available.")
        print("Check model access, quota and connection.")
        print("Error details:", error)
else:
    print(
        "\nGemini API key not found. "
        "Scores are complete; AI explanation was skipped."
    )