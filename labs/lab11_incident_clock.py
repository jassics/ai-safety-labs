"""Lab 11 (Ch 17): AI incident severity and the notification clock.

Given a few facts about an incident, the script assigns a severity (SEV1 to SEV4) and lists which notification
clocks may start, with deadlines computed from the moment you became aware. The rules are a TABLE you edit.

IMPORTANT: the legal rules below are a simplified, illustrative snapshot (checked October 2026). Laws change and
depend on facts. Treat the output as a prompt for the conversation with counsel, never as legal advice.

Standard library only.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
import sys
sys.path.insert(0, ".")

@dataclass
class Incident:
    name: str
    aware_at: datetime
    personal_data_exposed: bool = False
    high_risk_ai_system_eu: bool = False   # system is high-risk under the EU AI Act and on the EU market
    death: bool = False
    widespread_or_critical_infra: bool = False
    harm_to_people_or_rights: bool = False
    in_india: bool = False
    eu_data_subjects: bool = False
    attack_on_ai_system: bool = False
    external_users_affected: bool = False
    contained: bool = False

# (regime, trigger test, deadline from awareness, note)
CLOCKS = [
    ("GDPR Art. 33: notify supervisory authority", lambda i: i.personal_data_exposed and i.eu_data_subjects,
        timedelta(hours=72), "where the breach is likely to result in a risk to people; document even if not notified"),
    ("EU AI Act Art. 73: serious incident (death)", lambda i: i.high_risk_ai_system_eu and i.death,
        timedelta(days=10), "provider reports to market surveillance authority; earlier if causal link is established"),
    ("EU AI Act Art. 73: widespread infringement", lambda i: i.high_risk_ai_system_eu and i.widespread_or_critical_infra,
        timedelta(days=2), "report immediately, no later than two days"),
    ("EU AI Act Art. 73: other serious incident", lambda i: i.high_risk_ai_system_eu and i.harm_to_people_or_rights and not i.death and not i.widespread_or_critical_infra,
        timedelta(days=15), "immediately after causal link, no later than 15 days"),
    ("CERT-In directions (2022): report cyber incident", lambda i: i.in_india and i.attack_on_ai_system,
        timedelta(hours=6), "applies to listed incident types, including attacks on AI and ML systems; confirm scope"),
    ("India DPDP Rules: breach to Board (detailed report)", lambda i: i.in_india and i.personal_data_exposed,
        timedelta(hours=72), "intimation 'without delay' first, then detailed report; breach provisions commence about 18 months after the Nov 2025 notification"),
]
EFFECTIVE = {"India DPDP Rules: breach to Board (detailed report)": datetime(2027, 5, 13)}  # approximate; confirm

def severity(i):
    if i.death or i.widespread_or_critical_infra or (i.personal_data_exposed and i.external_users_affected and not i.contained):
        return "SEV1"
    if i.harm_to_people_or_rights or i.personal_data_exposed or (i.attack_on_ai_system and i.external_users_affected):
        return "SEV2"
    if i.external_users_affected: return "SEV3"
    return "SEV4"

def plan(i):
    print(f"\nIncident: {i.name}")
    print(f"  aware at {i.aware_at:%Y-%m-%d %H:%M}   severity {severity(i)}")
    hits = [(n, d, note) for n, t, d, note in CLOCKS if t(i)]
    if not hits: print("  no listed external clock starts; keep an internal record and review monthly")
    for n, d, note in sorted(hits, key=lambda x: x[1]):
        eff = EFFECTIVE.get(n)
        flag = f"  [NOT YET IN FORCE: from about {eff:%Y-%m}]" if eff and i.aware_at < eff else ""
        print(f"  by {i.aware_at + d:%Y-%m-%d %H:%M}  ({d.total_seconds()/3600:.0f}h)  {n}{flag}")
        print(f"       {note}")

def run():
    t0 = datetime(2026, 10, 12, 9, 0)
    print("Lab 11: AI incident severity and notification clocks (illustrative rules; not legal advice)")
    plan(Incident("Chatbot gives wrong refund policy to one customer", t0, external_users_affected=True))
    plan(Incident("Indirect injection leaks customer records via support agent (India, personal data)", t0,
                  personal_data_exposed=True, in_india=True, attack_on_ai_system=True, external_users_affected=True))
    plan(Incident("Prompt log with EU customers' data exposed by a vendor model gateway", t0,
                  personal_data_exposed=True, eu_data_subjects=True, external_users_affected=True, contained=True))
    plan(Incident("EU hiring-screen model found systematically rejecting a protected group", t0,
                  high_risk_ai_system_eu=True, harm_to_people_or_rights=True, external_users_affected=True))
    plan(Incident("Medical triage assistant contributes to a patient death (EU, high-risk system)", t0,
                  high_risk_ai_system_eu=True, death=True, harm_to_people_or_rights=True, external_users_affected=True))
    plan(Incident("Coding agent deletes a staging database; no customer impact", t0, contained=True))
    print("\nTimeline template printed by this lab: T0 aware, +15 min triage, +1 h containment decision, +4 h scope, +24 h")
    print("first stakeholder update, then per-regime deadlines above. Record every decision with time and owner.")

if __name__ == "__main__":
    run()
