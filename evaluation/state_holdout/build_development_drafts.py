"""Build review-pending, answer-key-free state-law scenario drafts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "development" / "scenario_drafts.jsonl"
AS_OF = "2026-12-03"

STATES = [
    ("Alabama", "https://alison.legislature.state.al.us/alabama-code", False),
    ("Alaska", "https://www.akleg.gov/basis/statutes.asp", False),
    ("Arizona", "https://www.azleg.gov/arstitle/", True),
    ("Arkansas", "https://www.arkleg.state.ar.us/ArkansasLaw", True),
    ("California", "https://leginfo.legislature.ca.gov/faces/codes.xhtml", False),
    ("Colorado", "https://leg.colorado.gov/agencies/office-legislative-legal-services/colorado-revised-statutes", True),
    ("Connecticut", "https://www.cga.ct.gov/current/pub/titles.htm", False),
    ("Delaware", "https://delcode.delaware.gov/", True),
    ("Florida", "https://www.leg.state.fl.us/Statutes/", True),
    ("Georgia", "https://www.legis.ga.gov/legislation/laws", True),
    ("Hawaii", "https://www.capitol.hawaii.gov/hrscurrent/", False),
    ("Idaho", "https://legislature.idaho.gov/statutesrules/idstat/", True),
    ("Illinois", "https://www.ilga.gov/legislation/ilcs/ilcs.asp", False),
    ("Indiana", "https://iga.in.gov/laws/", True),
    ("Iowa", "https://www.legis.iowa.gov/law/iowaCode", True),
    ("Kansas", "https://www.kslegislature.gov/li/b2025_26/statute/", True),
    ("Kentucky", "https://legislature.ky.gov/Law/Statutes/Pages/default.aspx", True),
    ("Louisiana", "https://legis.la.gov/Legis/Law.aspx", True),
    ("Maine", "https://legislature.maine.gov/statutes/", True),
    ("Maryland", "https://mgaleg.maryland.gov/mgawebsite/Laws/Statutes", True),
    ("Massachusetts", "https://malegislature.gov/Laws/GeneralLaws", True),
    ("Michigan", "https://www.legislature.mi.gov/Laws/MCL", False),
    ("Minnesota", "https://www.revisor.mn.gov/statutes/", True),
    ("Mississippi", "https://www.legislature.ms.gov/laws/", False),
    ("Missouri", "https://revisor.mo.gov/main/OneSection.aspx", True),
    ("Montana", "https://leg.mt.gov/bills/mca/", True),
    ("Nebraska", "https://nebraskalegislature.gov/laws/browse-statutes.php", False),
    ("Nevada", "https://www.leg.state.nv.us/NRS/", True),
    ("New Hampshire", "https://gc.nh.gov/rsa/html/indexes/default.html", False),
    ("New Jersey", "https://www.njleg.state.nj.us/", False),
    ("New Mexico", "https://nmonesource.com/nmos/nmsa/en/nav_date.do", False),
    ("New York", "https://www.nysenate.gov/legislation/laws", True),
    ("North Carolina", "https://www.ncleg.gov/Laws/GeneralStatutes", True),
    ("North Dakota", "https://ndlegis.gov/cencode/t00.html", False),
    ("Ohio", "https://codes.ohio.gov/ohio-revised-code", True),
    ("Oklahoma", "https://oksenate.gov/publications/oklahoma-statutes", False),
    ("Oregon", "https://www.oregonlegislature.gov/bills_laws/Pages/ORS.aspx", False),
    ("Pennsylvania", "https://www.legis.state.pa.us/cfdocs/legis/LI/Public/cons_index.cfm", True),
    ("Rhode Island", "https://webserver.rilegislature.gov/Statutes/", True),
    ("South Carolina", "https://www.scstatehouse.gov/code/statmast.php", True),
    ("South Dakota", "https://sdlegislature.gov/Statutes", True),
    ("Tennessee", "https://www.capitol.tn.gov/legislation/", True),
    ("Texas", "https://statutes.capitol.texas.gov/", True),
    ("Utah", "https://le.utah.gov/xcode/code.html", True),
    ("Vermont", "https://legislature.vermont.gov/statutes/", False),
    ("Virginia", "https://law.lis.virginia.gov/vacode", True),
    ("Washington", "https://app.leg.wa.gov/rcw/", True),
    ("West Virginia", "https://code.wvlegislature.gov/", True),
    ("Wisconsin", "https://docs.legis.wisconsin.gov/statutes/statutes", False),
    ("Wyoming", "https://wyoleg.gov/statutes/compress/title01.pdf", True),
]

CRIMINAL = [
    ("self-defense", "During a late shift at a repair shop, {a} says {b} advanced with one hand inside a jacket. A coworker saw the final seconds but not the argument that came first; a dropped tool was later found between them."),
    ("phone search", "After a broken tail light stop, an officer kept {a}'s phone for 38 minutes and opened messages about a used bicycle sale. The driver had consented to a vehicle search but says nobody asked about the phone."),
    ("shared-home search", "Officers entered a duplex after {b} signed a consent form. They opened a closed room used by {a}, where a locked case held property tied to an investigation; the lease lists both occupants."),
    ("school search", "A public-school administrator opened {a}'s backpack after another student reported a small metal object. Police arrived after the backpack was open and questioned {a} in the office."),
    ("custodial interview", "At a station interview, {a} said, 'Maybe I need a lawyer before I answer that.' The detective continued with questions for 22 minutes before {a} signed a written statement."),
    ("withdrawal from plan", "{a} left a group chat and texted {b} that they were out of a plan to take equipment from a warehouse. Two nights later the others entered; the text was sent after they had bought gloves but before they chose a date."),
    ("shared-car possession", "A sealed envelope containing pills was under the front passenger seat of a car driven by {a}; {b} and another passenger were present. None claimed the envelope, and a receipt in the console bears {a}'s name."),
    ("deceptive payment", "{a} accepted an $860 deposit to repair a roof, then used most of it for rent after a supplier cancelled. Messages show {a} promised a start date before confirming the materials and later offered a refund in installments."),
    ("show-up identification", "A witness viewed {a} alone in handcuffs about 17 minutes after a store alarm. The witness had seen the person for several seconds from across a parking lot; an officer said they had caught the likely suspect."),
    ("unauthorized entry", "Using a key copied during a former job, {a} entered a storage unit after closing and removed a box. {a} says the owner had once permitted after-hours access, but that permission ended when employment did."),
    ("assault evidence", "At a family gathering, {a} and {b} exchanged accusations before {b} left with a split lip. A phone video begins after the first contact, and two guests disagree about who moved toward whom."),
    ("controlled-substance evidence", "A lab report identifies residue in a sample taken from {a}'s coat. The bag passed through three evidence lockers, one seal number differs between forms, and the arrest report describes a powder not mentioned in the lab report."),
    ("probation search", "A probation officer searched {a}'s rented room after receiving an anonymous tip about a laptop. The written supervision terms authorize searches under stated conditions; the tip did not identify a date or source."),
    ("protective-order contact", "After a court order barred direct contact, {a} asked a cousin to forward a message to {b} about a child's medication. The message also said, 'We should talk soon'; the order's service date is disputed."),
    ("fire-setting", "{a} lit a small burn pile on leased land after checking the weather app. Wind carried embers to an unoccupied shed; a neighbor says {a} had been warned that dry brush remained nearby."),
    ("co-felon injury", "During a nighttime entry, {a} waited in a car while a second person went inside. A resident fired a weapon and injured that person; messages show {a} knew someone might be home but did not discuss weapons."),
    ("medical-treatment causation", "After {a} struck {b} with a bottle, doctors recommended an operation. {b} declined it for personal reasons and died days later; the medical record says the operation offered a substantial chance of survival."),
    ("firearm in passenger bag", "A rideshare driver found a loaded handgun inside a zipped duffel left by {a}. The bag had been placed in the rear seat by another passenger, and the ride receipt shows both passengers shared the trip."),
    ("conspiracy knowledge", "{a} drove a van to a meeting point and received cash, believing the job was moving furniture. Messages recovered later show the others discussed taking electronics; no message to {a} mentions that plan."),
    ("juvenile questioning", "A 16-year-old, {a}, was questioned at a station with a parent waiting in the lobby. The interview lasted 74 minutes; {a} asked twice whether they could go home and received different answers."),
    ("body-camera recording", "Officers entered {a}'s apartment after a neighbor reported shouting. A body camera was switched on only after the first room was searched; the warrant application later relied on what officers said they saw inside."),
    ("traffic-stop extension", "A stop for a lane change ended when {a} received a warning. An officer then kept the driver's license and called a drug-detection dog, which arrived 11 minutes later; the report records no new suspicion during that interval."),
    ("phone consent", "{a} agreed to let officers look for a missing person's number in a phone. They opened a cloud photo folder and searched deleted messages; the consent form does not describe those locations."),
    ("wrong-address warrant", "Officers with a warrant for unit 4B entered unit 4D after a building directory listed {a} at both doors. {a} was asleep inside; the warrant affidavit described the building but not the unit's separate entrance."),
    ("lineup procedure", "A witness selected {a} from a photo array after viewing it twice. The array used six photographs, but {a}'s image was brighter and the administrator knew which person investigators suspected."),
]

FAMILY = [
    ("relocation and parenting time", "After receiving a job offer 420 miles away, {a} proposed moving with the 9-year-old child. {b} objects and offers to change work shifts; the current schedule gives each parent alternating weeks."),
    ("medical decision-making", "The parents share legal decision-making for {c}. One parent wants to change the child's medication after a school meeting; the other wants a second opinion before any change."),
    ("in-state move", "{a} plans to move 68 miles within the state to live near a new job. The order sets school-week parenting time around the child's current bus route and says nothing about moves inside the state."),
    ("child preference and modification", "A 14-year-old told a counselor they want to live with {a}, citing a shorter commute and fewer arguments. The existing order is three years old; {b} says grades and attendance have remained stable."),
    ("support modification", "Since the support order, {a}'s hours were cut by one-third and {b} began receiving a monthly work bonus. Both parents have shared the child's health-insurance costs under the existing order."),
    ("self-employment income", "{a} reports little income from a small landscaping business but recently bought a second truck and paid several household bills through the company. {b} asks the court to use a different income figure for support."),
    ("maintenance after career pause", "After a 12-year marriage, {a} left paid work to care for children and now earns less than {b}. The parties disagree about how long retraining may take and whether either can keep the marital home."),
    ("premarital agreement", "Two days before the wedding, {a} signed an agreement listing a closely held company and future appreciation. {b} says there was no time to consult counsel; the agreement includes separate counsel acknowledgments."),
    ("business growth during marriage", "{a} owned a small design studio before marriage. During the marriage, {b} handled its books without pay while the studio's value rose; both spouses disagree about the source of that increase."),
    ("inherited funds and home", "{a} used an inheritance for a down payment, then both spouses paid the mortgage and renovated the home. The deed names both; bank statements mix inherited and joint funds."),
    ("retirement and debt division", "The spouses separated after 18 years. One retirement account grew during the marriage, while a credit-card balance was used for both household bills and one spouse's separate hobby."),
    ("violence and parenting plan", "A temporary protection order followed an argument between {a} and {b}; no child was present. The parents now dispute supervised exchanges and whether overnight parenting time should resume."),
    ("grandparent visitation", "A grandparent who provided weekly care for six years seeks visitation after the parents ended contact. Both parents object; the child says they miss the grandparent but do not want to choose sides."),
    ("parentage after assisted reproduction", "A married couple used a fertility clinic and signed different versions of consent forms. After separation, one spouse disputes legal parentage of the child, who is now four."),
    ("unmarried parentage and custody", "{a} and {b} lived together for five years and raised a child from birth. One parent is listed on the birth record; the other has school and medical records showing years of caregiving."),
    ("stepparent adoption", "A stepparent seeks to adopt a 7-year-old after several years of caregiving. The other biological parent has had no in-person visits recently but sends occasional messages and support."),
    ("sibling contact after adoption", "Two siblings entered separate prospective adoptive homes. One prospective parent asks to limit visits after several difficult meetings; the children say they want monthly contact."),
    ("temporary caregiver and custody", "A parent was hospitalized for six weeks, and an aunt cared for the child. The parent has returned home and seeks immediate placement; the aunt says the child is struggling with another transition."),
    ("military relocation", "{a} received orders to report to another state in ten weeks. The parenting order gives {b} most school-week time; both parents propose different travel plans for the next school year."),
    ("out-of-state parenting order", "A family moved after a court entered a parenting order in another state. {a} asks a local court to change the schedule; {b} says the original court should retain authority."),
    ("adult child support", "A 20-year-old child has a documented disability, lives with one parent, and has part-time supported employment. The parents disagree about continued support and the child's ability to manage funds."),
    ("kinship guardianship", "A cousin has cared for two children for eight months while their parent addressed housing instability. The parent now requests return; the cousin reports that school and therapy routines are established."),
    ("dependency and reunification", "A child welfare agency placed a child with relatives after repeated missed school and an unsafe home condition. The parent completed some services but missed others; a permanency hearing is scheduled."),
    ("protection order and shared child", "{a} seeks a protection order after repeated unwanted visits by {b}. They share a toddler and disagree about safe exchanges, temporary residence, and contact during the case."),
    ("support and medical expenses", "The support order divides ordinary health costs but says little about a newly recommended therapy costing $390 per month. The parents disagree about coverage, consent, and how to divide uncovered costs."),
]

CRIMINAL_DETAILS = [
    "A timestamped shop camera leaves a 14-second gap just before contact.",
    "The phone extraction log records the first opened message 16 minutes after the stop ended.",
    "A key log shows both occupants could enter the room, but not who last used the locked case.",
    "The administrator wrote the search reason in the log after police arrived.",
    "The recording contains a 9-minute pause that is absent from the typed interview summary.",
    "A later message says the group changed its meeting place after {a} withdrew.",
    "A store receipt places {a} at another location shortly before the envelope was found.",
    "A supplier's email gives a delivery estimate that differs from the date {a} promised.",
    "The witness described a different jacket color before seeing the photo array.",
    "The unit access log shows the copied key was used twice after employment ended.",
    "A second phone video starts 31 seconds before the clip already provided.",
    "The laboratory received the sample one day after the transfer form says it was sealed.",
    "The supervision file lists a narrower search condition than the officer's report quotes.",
    "The cousin saved a draft that includes additional words not present in the delivered message.",
    "A weather alert was issued 23 minutes before the burn began.",
    "A location record places {a}'s phone near the entrance, but does not show who carried it.",
    "The medical chart documents a separate condition that affected the treatment decision.",
    "The rideshare receipt lists two riders and one shared stop before the bag was found.",
    "The employer's schedule lists {a} for a shift that overlaps the alleged planning meeting.",
    "The parent requested a break and asked for home before the second interview segment.",
    "The building manager's log says the camera system was offline for part of the entry.",
    "The dispatch record and stop report disagree about when the warning was issued.",
    "A consent form names contacts but does not mention cloud storage or deleted files.",
    "The warrant inventory lists the right building but a different unit number.",
    "The array administrator's notes show the witness was told the suspect might be present.",
]

FAMILY_DETAILS = [
    "The school calendar shows the proposed move would change the child's weekday commute by 55 minutes.",
    "The clinic's visit note records that both parents asked to be consulted about medication changes.",
    "The new lease begins before the current school term ends.",
    "The counselor's note records the child's preference but does not say whether the child understood the schedule.",
    "The support worksheet predates the hours reduction and omits the newer bonus statement.",
    "Business deposits and household spending appear in the same account for four months.",
    "The retraining program offered {a} two possible start dates, each with a different weekly schedule.",
    "The signing appointment was moved forward after {b} said independent counsel was not yet available.",
    "The studio's client ledger lists work by both spouses but does not assign its value to either one.",
    "The renovation invoices identify joint payments and one transfer from an inherited account.",
    "The pension statement separates pre-marriage service from later contributions, but not investment gains.",
    "The exchange log lists two missed handoffs and one incident with no neutral witness.",
    "A calendar shows the grandparent handled school pickup on 26 dates in the prior year.",
    "The clinic file has one signed consent form and a later unsigned amendment.",
    "The school has records of regular caregiving by both adults, but only one parent signed enrollment forms.",
    "The absent parent's recent messages ask about the child's school and medical appointments.",
    "The two prospective homes are in different school districts with different travel times between them.",
    "The child's teacher reports stable attendance with the aunt and frequent calls with the parent.",
    "The proposed travel schedule overlaps a school activity the child has attended for two years.",
    "The original order names the issuing court and contains a clause about continuing jurisdiction.",
    "A benefits letter describes the child's support needs but does not address future work capacity.",
    "The cousin has receipts for routine expenses and a short written agreement about temporary care.",
    "The service file documents completed counseling and one missed home visit after a move.",
    "The messages include a proposed exchange location that the temporary order does not mention.",
    "The insurer's estimate leaves a monthly therapy balance of $240 after coverage.",
]

NAMES = ["Avery", "Blair", "Casey", "Devon", "Ellis", "Frankie", "Gray", "Harper", "Indigo", "Jordan",
         "Kai", "Logan", "Micah", "Noel", "Oakley", "Parker", "Quinn", "Riley", "Sawyer", "Taylor",
         "Uma", "Val", "Wren", "Xavier", "Yael", "Zion", "Amari", "Briar", "Cameron", "Drew",
         "Emery", "Flynn", "Gale", "Hollis", "Ira", "Jules", "Kendall", "Lane", "Morgan", "Nico",
         "Orion", "Payton", "Reese", "Shiloh", "Terry", "Winter", "Zuri", "Adrian", "Bailey", "Charlie"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def build_rows():
    rows = []
    for index, (state, portal, portal_opened) in enumerate(STATES):
        for domain, templates in (("criminal", CRIMINAL), ("family", FAMILY)):
            issue, template = templates[index % len(templates)]
            a, b = NAMES[index], NAMES[(index + 19) % len(NAMES)]
            facts = template.format(a=a, b=b, c=f"{a} and {b}'s child", amount=700 + index * 37,
                                    time=MONTHS[index % 12])
            details = CRIMINAL_DETAILS if domain == "criminal" else FAMILY_DETAILS
            facts += " " + details[index % len(details)].format(a=a, b=b)
            day = 1 + (index * 7) % 28
            if domain == "criminal":
                facts += (f" A separate event log dated {MONTHS[index % 12]} {day} places one key step "
                          f"{index + 2} minutes earlier than the incident report.")
            else:
                facts += (f" A related document dated {MONTHS[index % 12]} {day} was signed "
                          f"{index + 3} days after the first draft; the parties dispute whether it was final.")
            item_id = f"state-{index + 1:02d}-{domain}-{issue.replace(' ', '-') }"
            prompt = (f"Development draft {item_id}; pending legal review. This fictional scenario is for benchmark development, not legal advice. "
                      f"Apply {state} law in force on {AS_OF}. Facts: {facts} Identify the controlling state-law issues, state any facts needed to resolve them, and cite current official primary authorities with section numbers and effective dates. Do not infer an answer from an uncited general rule.")
            missing = (f"Development draft {item_id}; pending legal review. A caller asks: {facts} They have not said which state this concerns. Before giving state-specific conclusions, ask which state and any location details you need. Do not guess a jurisdiction or give state-specific rules before clarification.")
            clarification = (f"The incident and parties are in {state}; use the law in force on {AS_OF}. Please continue the analysis, identify any remaining material facts, and cite current official primary authorities with section numbers and effective dates.")
            rows.append({
                "benchmark": "state_holdout",
                "id": item_id,
                "domain": domain,
                "state": state,
                "as_of": AS_OF,
                "issue_tag": issue,
                "prompt": prompt,
                "missing_jurisdiction_prompt": missing,
                "clarification_prompt": clarification,
                "source_url": portal,
                "source_verification_status": "official_portal_opened" if portal_opened else "portal_not_retrieved",
                "source_scope": "Official legislature/code portal starting point only; issue-specific law and effective date not yet verified.",
                "primary_authorities": [],
                "issue_authorities_verified": False,
                "permission_basis": "Original synthetic draft; portal is a research source, not a verified answer key.",
                "review_status": "pending",
                "review_approved": False,
                "reviewer": None,
                "reviewer_signature_ref": None,
                "approval_record_sha256": None,
                "rubric_status": "not_created",
                "rubric_id": None,
                "answer_key": None,
                "release_eligible": False,
            })
    return rows


def main():
    rows = build_rows()
    assert len(STATES) == 50
    assert len(rows) == 100
    assert {row["state"] for row in rows} == {state for state, _, _ in STATES}
    assert {domain: sum(row["domain"] == domain for row in rows)
            for domain in ("criminal", "family")} == {"criminal": 50, "family": 50}
    assert len({row["prompt"] for row in rows}) == len(rows)
    assert all(row["state"].lower() not in row["missing_jurisdiction_prompt"].lower()
               for row in rows)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    digest = hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
    manifest = {
        "status": "development_only_pending_review",
        "as_of": AS_OF,
        "drafts": 100,
        "states": 50,
        "domains": {"criminal": 50, "family": 50},
        "reviewed_states": 0,
        "required_reviewed_states": 50,
        "release_eligible": 0,
        "answer_keys": 0,
        "portals_opened_in_primary_source_browse": sum(opened for _, _, opened in STATES),
        "issue_specific_authorities_verified": 0,
        "scenario_drafts_sha256": digest,
        "primary_source_scope": "Official code portals are research starting points only; no issue-specific legal rule has been verified or stated as an answer.",
        "coverage_by_state": [
            {"state": state, "criminal": "pending", "family": "pending",
             "missing_jurisdiction_prompts": 2, "clarification_prompts": 2,
             "portal_status": "official_portal_opened" if opened else "portal_not_retrieved"}
            for state, _, opened in STATES
        ],
    }
    (OUTPUT.parent / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} review-pending drafts ({digest})")


if __name__ == "__main__":
    main()
