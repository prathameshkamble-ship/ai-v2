from flask import Flask, request, render_template
import google.generativeai as genai
import os

# Load API key
api_key = os.environ.get("GENAI_API_KEY")

if not api_key:
    print("❌ ERROR: GENAI_API_KEY not found!")
else:
    print("✅ API Key Loaded Successfully")

# Configure Gemini
genai.configure(api_key=api_key)

# Flask app
app = Flask(__name__, static_folder="assets", template_folder="templates")

# Create model once (better performance)
model = genai.GenerativeModel("gemini-1.5-flash")


def load_model(prompt):
    try:
        response = model.generate_content(prompt)

        # Safe return (avoid None error)
        if response and hasattr(response, "text"):
            return response.text.strip()
        else:
            return "⚠️ No response from Gemini."

    except Exception as e:
        print("❌ Model Error:", e)
        return f"Error: {str(e)}"   # IMPORTANT (ab real error dikhega)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            disease_name = request.form.get("disease_name", "")
            years = request.form.get("years", "")
            age = request.form.get("age", "")
            history = request.form.get("history", "")
            addiction = request.form.get("addiction", "")
            medication = request.form.get("medication", "")

            constraint = (
                "Give the response in bullet points. "
                "Do NOT use ** symbols. "
                "Each point should be on a new line."
            )

            concept = (
                f"You are an expert medical healthcare specialist.\n"
                f"Case: {disease_name} for {years} days.\n"
                f"Age: {age}\n"
                f"Family History: {history}\n"
                f"Addiction: {addiction}\n"
                f"Medication: {medication}\n"
            )

            suggestion1 = load_model(concept + "\nGive description.\n" + constraint)
            suggestion2 = load_model(concept + "\nGive diagnosis.\n" + constraint)
            suggestion3 = load_model(concept + "\nGive precautions.\n" + constraint)
            suggestion4 = load_model(concept + "\nGive follow-up recommendations.\n" + constraint)

            return render_template(
                "index.html",
                suggestion1=suggestion1,
                suggestion2=suggestion2,
                suggestion3=suggestion3,
                suggestion4=suggestion4,
            )

        except Exception as e:
            print("❌ Form Error:", e)
            return f"Error: {str(e)}"

    return render_template("form.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)