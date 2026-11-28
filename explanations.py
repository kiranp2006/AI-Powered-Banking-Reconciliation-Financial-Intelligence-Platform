import os
from dotenv import load_dotenv
load_dotenv()
def explain_assessment(transaction, assessment):
    evidence=assessment.get("triggered_rules","") or "model anomaly score"
    prompt=("Explain only the supplied transaction risk evidence. Do not claim fraud "
            "is proven. State why it was flagged and what an analyst should verify. "
            "Keep under 120 words.\nTransaction: "+str(transaction)+
            "\nAssessment: "+str(assessment))
    if os.getenv("OPENAI_API_KEY"):
        try:
            from openai import OpenAI
            client=OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            res=client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL","gpt-4o-mini"),
                messages=[{"role":"user","content":prompt}],temperature=0.2,max_tokens=180)
            return res.choices[0].message.content.strip()
        except Exception:
            pass
    return (f"Review recommended: risk score {assessment.get('final_score','N/A')}/100 "
            f"({assessment.get('risk_level','UNKNOWN')}). Signals: {evidence}. "
            "Verify customer history, transaction purpose, device ownership and "
            "location context. This is an investigative lead, not proof of wrongdoing.")
