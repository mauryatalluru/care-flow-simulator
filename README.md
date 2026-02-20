# Care Flow Simulator

A production-ready Streamlit app that simulates a patient journey funnel for an advanced mental health clinic, inspired by Radial's operating model.

## What This App Is

The Care Flow Simulator models a five-stage funnel:

1. **Website Visitors** → 2. **Consultations Scheduled** → 3. **Insurance Approved** → 4. **Treatment Started** → 5. **Treatment Completed**

You adjust sliders to explore how top-of-funnel metrics, insurance speed, scheduling, and clinic capacity affect:

- Funnel counts at each stage  
- Completion rate  
- Drop-off rates between stages  
- **Momentum Risk Score** (0–100): increases with longer approval times, delays to first session, and higher missed-session rates  
- **Clinic Utilization** (0–100%): compares required sessions to capacity; warns when utilization exceeds 85%

## How to Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Slider Descriptions

| Section | Slider | Description |
|--------|--------|-------------|
| **Top-of-funnel** | Monthly website visitors | Total visitors to the clinic website per month |
| | Consultation booking rate % | Share of visitors who book a consultation |
| **Insurance and speed** | Insurance approval time (days) | Typical time from submission to approval |
| | Insurance approval rate % | Share of consultations that get approved |
| **Scheduling and adherence** | Days from approval to first session | Delay between approval and first treatment session |
| | Missed session rate % | Share of scheduled sessions that are missed |
| | Typical course length (sessions) | Number of sessions in a standard treatment course |
| | Average sessions per week | Typical sessions per active patient per week |
| **Capacity** | Machines available | Number of treatment machines |
| | Operating hours per day | Clinic operating hours per day |
| | Days open per week | Number of days the clinic operates |
| | Avg session duration (minutes) | Average length of one session |
| | Buffer time (minutes) | Turnover time between sessions |

## Model Logic (Simplified)

- **Consultations** = visitors × booking rate  
- **Approvals** = consultations × approval rate  
- **Starts** = approvals × start rate (start rate decreases with longer approval time and delay to first session)  
- **Completions** = starts × completion rate (completion rate decreases with higher missed sessions and longer courses)  
- **Momentum Risk Score**: base 20, plus penalties for long approval times, delays to first session, and missed sessions  
- **Utilization** = (required sessions per week) / (capacity sessions per week) × 100  

## Disclaimers

- **Educational simulation only.** This app is for illustrative and training purposes.  
- **Not medical advice.** It does not provide clinical guidance, diagnoses, or treatment recommendations.  
- Do not use this model for real operational or clinical decision-making without validation by qualified professionals.
