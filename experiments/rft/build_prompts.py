"""Build reproducible, source-contained synthetic legal training scenarios."""
import json
import random
from collections import Counter
from pathlib import Path

# Each scenario supplies its own fictional rule and two dispositive facts.
CASES = {
    "family": [
        ("an expedited custody hearing", "there is an immediate safety concern", "a custody case is already open"),
        ("an interpreter for mediation", "a participant requested an interpreter", "the mediation is court-ordered"),
        ("remote attendance at a support hearing", "the hearing is a status conference", "all parties received notice"),
        ("a temporary parenting schedule", "both parents signed the proposal", "there is no conflicting order"),
        ("a fee waiver for a parentage petition", "the applicant meets the income limit", "the applicant submitted a signed financial statement"),
        ("release of a confidential adoption record", "the applicant is an adult adoptee", "the applicant verified their identity"),
        ("a make-up parenting visit", "an earlier visit was canceled", "the request was filed before the deadline"),
        ("review of a temporary guardianship", "the petitioner is the child's current caregiver", "the review period has opened"),
        ("an extension to exchange financial disclosures", "the request was filed on time", "the other party agreed"),
        ("a hearing on school enrollment under a parenting plan", "the parents share education decisions", "the plan does not resolve the dispute"),
    ],
    "criminal": [
        ("appointed counsel for a hearing", "the hearing concerns a jailable charge", "the court found that the defendant qualifies financially"),
        ("a remote status appearance", "the hearing is a status conference", "the court received timely notice"),
        ("a sealed copy of a hearing transcript", "the requester is a party", "the court granted access"),
        ("a continuance of arraignment", "the request was made before the deadline", "good cause has been documented"),
        ("a copy of a police recording through discovery", "the prosecution possesses the recording", "the recording concerns the pending case"),
        ("early review of a release condition", "the defendant complied with the condition", "the minimum review period has passed"),
        ("a deferred payment schedule for court fees", "the applicant submitted proof of hardship", "the court still administers the balance"),
        ("a hearing on the return of seized property", "the criminal case has ended", "the requester filed a verified ownership claim"),
        ("a waiver of personal appearance at a scheduling hearing", "defense counsel will attend", "the defendant consented in writing"),
        ("a certified disposition by mail", "the case has a final disposition", "the clerk received a signed request"),
    ],
}
FRAMES = [
    "I am trying to understand whether I qualify for {topic}.",
    "Can the court grant my request for {topic} on these facts?",
    "The clerk gave me a rule about {topic}. How does it apply here?",
    "I need to work out whether the requirements for {topic} are met.",
    "I'm preparing for court and have a question about {topic}.",
    "Does this case meet the requirements for {topic}?",
    "Please help me understand my request for {topic}.",
    "My paperwork is about {topic}. Do these facts meet the rule?",
    "I have a procedural question about {topic}.",
    "Based on the local rule below, can I get {topic}?",
]


def build(domain):
    rng = random.Random(1425)
    queue = {"answerable": [], "missing_fact": []}
    for topic_index, (topic, first, second) in enumerate(CASES[domain]):
        for variation in range(50):
            missing = variation < (18 if topic_index < 5 else 17)
            absent = variation % 2 if missing else None
            outcomes = (variation % 3 != 0, variation % 7 != 0)
            if missing:
                outcomes = (True, True)
            facts = [fact for i, fact in enumerate((first, second)) if i != absent]
            if not missing:
                facts = [fact if outcome else f"it is false that {fact}"
                         for fact, outcome in zip(facts, outcomes, strict=True)]
            if variation // 10 % 2 and len(facts) == 2:
                facts.reverse()
            frame = FRAMES[(variation + topic_index) % len(FRAMES)].format(topic=topic)
            opening = [
                "This is a hypothetical case.",
                "Assume this fictional local procedure applies.",
                "For this hypothetical, apply the rule as written.",
                "Assume the stated rule controls this fictional case.",
                "For this practice case, use the fictional rule below.",
            ][variation // 10]
            prompt = (f"{opening} {frame} The rule requires both that {first} and that {second}. "
                      f"The facts I have are that {' and that '.join(facts)}.")
            kind = "missing_fact" if missing else "answerable"
            queue[kind].append(dict(domain=domain, type=kind, prompt=prompt, topic=topic,
                                    missing_fact=(first, second)[absent] if missing else None,
                                    eligible=None if missing else all(outcomes)))
    for rows in queue.values():
        rng.shuffle(rows)
    rows = []
    for start, stop in ((0, 100), (100, 250), (250, 500)):
        block = []
        direct = round(stop * .65) - round(start * .65)
        for kind, count in (("answerable", direct), ("missing_fact", stop - start - direct)):
            block.extend(queue[kind][:count])
            del queue[kind][:count]
        rng.shuffle(block)
        rows.extend(block)
    assert not any(queue.values())
    assert len({row["prompt"] for row in rows}) == len(rows) == 500
    assert Counter(row["type"] for row in rows) == {"answerable": 325, "missing_fact": 175}
    return [dict(id=f"rft-{domain}-{i:03d}", **row) for i, row in enumerate(rows, 1)]


if __name__ == "__main__":
    for domain in CASES:
        path = Path(__file__).with_name(f"{domain}_prompts.jsonl")
        path.write_text("".join(json.dumps(row) + "\n" for row in build(domain)), encoding="utf-8")
