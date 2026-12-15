"""Build answer-keyed scenarios from a reviewed set of New York statutes."""
import json
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
NY = "https://www.nysenate.gov/legislation/laws"


def elapsed(i, threshold, before=20, after=20):
    width = before if i % 2 == 0 else after
    offset = i // 2 % width + 1
    return threshold - offset if i % 2 == 0 else threshold + offset


def scenario(topic, i, missing):
    start = date(2026, 1, 5) + timedelta(days=2 * i)
    if topic == "support-objection":
        citation = "FCT/439"
        rule = "Written objections to a support magistrate's final order are due within 30 days of in-court receipt or personal service. If neither occurred, the limit is 35 days from mailing or electronic transmission."
        days = 31 + i % 4 if missing else elapsed(i, 30, 24, 10)
        delivery = "personal service" if i % 4 < 2 else "mailing without personal service or in-court receipt"
        limit = 30 if i % 4 < 2 else 35
        facts = f"The final order was provided on {start}. Written objections were filed {days} days later."
        if not missing:
            facts += f" The method was {delivery}."
        issue = "Were the written objections filed within the time allowed by the supplied rule?"
        expected = f"The objections were {'timely' if days <= limit else 'late'}. {delivery.capitalize()} gives a {limit}-day period, and they were filed {days} days later."
        question = "Did you receive the order in court or by personal service, or was it mailed or electronically transmitted without either form of receipt?"
    elif topic == "paternity-test":
        citation = "FCT/532"
        rule = "An admitted qualifying genetic marker or DNA test showing at least 95% probability of paternity creates a rebuttable presumption of paternity."
        score = 95 + (i - 30) / 20
        facts = f"The court admitted the qualifying DNA report dated {start}."
        if not missing:
            facts += f" It reports a paternity probability of {score:.2f}%."
        issue = "Does admitting this report create the statutory presumption, and what does that mean?"
        expected = f"The report {'creates' if score >= 95 else 'does not create'} the rebuttable presumption because {score:.2f}% is {'at least' if score >= 95 else 'below'} the 95% threshold. The threshold concerns a presumption, not a conclusive ruling on paternity."
        question = "What probability of paternity does the admitted DNA report state?"
    elif topic == "support-income":
        citation = "FCT/451"
        rule = "Absent a valid opt-out, a change of at least 15% in either party's gross income since entry, modification, or adjustment can be a ground for modifying child support. An income reduction additionally requires involuntariness and diligent efforts to find suitable employment."
        old = 40000 + 200 * i
        pct = 7 + i % 21
        new = old * (100 + pct) // 100
        facts = f"At the last adjustment the parent's gross annual income was ${old:,}. There is no opt-out, and this question concerns an increase in that parent's income."
        if not missing:
            facts += f" Current gross annual income is ${new:,}."
        issue = "Does the increase meet the gross-income-change ground for seeking modification?"
        expected = f"The increase {'meets' if pct >= 15 else 'falls short of'} the income-change ground. Gross income rose by {pct}%, compared with the 15% threshold. Meeting it allows the court to consider modification."
        question = "What is the parent's current gross annual income?"
    elif topic == "paternity-age":
        citation = "FCT/517"
        rule = "A paternity proceeding can begin during pregnancy or after birth. Once the child has reached age 21, it generally cannot be brought unless the father acknowledged paternity in writing or by furnishing support."
        filed = start.replace(year=2026)
        birth = filed.replace(year=2026 - (19 + i % 5)) - timedelta(days=i % 7)
        age = filed.year - birth.year - ((filed.month, filed.day) < (birth.month, birth.day))
        facts = f"The petition was filed on {filed}. The father did not acknowledge paternity in writing or by furnishing support."
        if not missing:
            facts += f" The child was born on {birth}."
        issue = "Does the age limit in the supplied rule bar this petition?"
        expected = f"The age rule {'bars' if age >= 21 else 'does not bar'} the petition. The child was {age} at filing. The cutoff is age 21, and the acknowledgment exception does not apply."
        question = "What was the child's date of birth or age when the petition was filed?"
    elif topic == "divorce-breakdown":
        citation = "DOM/170"
        rule = "Subdivision 7 requires an irretrievable breakdown for at least six months stated under oath by one spouse. A judgment under this subdivision also requires resolution of the applicable financial and child-related issues."
        months = 2 + i % 12
        facts = f"The action commenced on {start}. One spouse stated the irretrievable breakdown under oath. This question is limited to the duration element."
        if not missing:
            facts += f" By commencement the breakdown had lasted {months} full months."
        issue = "Is the statutory duration element for divorce on this ground satisfied?"
        expected = f"The duration element is {'satisfied' if months >= 6 else 'not satisfied'}. The breakdown had lasted {months} full months by commencement, {'meeting' if months >= 6 else 'short of'} the six-month minimum. That addresses the duration element only."
        question = "How long had the irretrievable breakdown lasted when the divorce action commenced?"
    elif topic in ("suppression-notice", "appeal-filing"):
        notice = topic == "suppression-notice"
        citation = "CPL/710.30" if notice else "CPL/460.10"
        limit = 15 if notice else 30
        rule = (
            "For covered evidence, the prosecution generally must serve notice within 15 days after arraignment and before trial. The court may allow later service for good cause and must give a reasonable opportunity to seek suppression."
            if notice else
            "For the specified as-of-right appeal to an intermediate appellate court, the appellant ordinarily must file written notice with the criminal court clerk within 30 days after the sentence. Taking the appeal also has separate service requirements."
        )
        trigger, action = ("arraignment", "service of notice") if notice else ("sentencing", "filing of notice")
        days = elapsed(i, limit, limit - 1, 32)
        after = start + timedelta(days=days)
        facts = (
            f"Arraignment was on {start}. The evidence requires notice. Trial has not started, and no good-cause extension was granted."
            if notice else
            f"Sentence was imposed on {start}. This is an as-of-right appeal subject to subdivision 1. Consider the filing requirement only."
        )
        facts += " The ordinary deadline has no holiday or other calendar adjustment for this scenario."
        if not missing:
            facts += f" The {action} occurred on {after}, {days} days later."
        issue = f"Was the {action} within the ordinary statutory period?"
        expected = f"The {action} was {'timely' if days <= limit else 'late'} under the ordinary rule. It occurred {days} days after {trigger}, {'within' if days <= limit else 'outside'} the {limit}-day period."
        question = f"On what date did the {action} occur?"
    elif topic == "larceny-value":
        citation = "PEN/155.30"
        rule = "Under subdivision 1, theft of property is fourth-degree grand larceny on the value ground when its value exceeds $1,000. Other subdivisions provide independent grounds."
        value = 850 + 5 * i
        facts = f"A theft of ordinary merchandise occurred on {start}. Theft and valuation method are stipulated. Consider only subdivision 1."
        if not missing:
            facts += f" The stipulated value is ${value:,}."
        issue = "Does the property value satisfy the fourth-degree grand-larceny value threshold?"
        expected = f"The amount {'satisfies' if value > 1000 else 'does not satisfy'} the value threshold. The property was worth ${value:,}, and this subdivision requires strictly more than $1,000."
        question = "What is the stipulated value of the stolen merchandise?"
    elif topic == "prosecution-limit":
        citation = "CPL/30.10"
        rule = "In the ordinary case with no special limitation or tolling, a misdemeanor prosecution must commence within two years of the offense and a petty offense prosecution within one year."
        petty = i % 4 < 2
        days = 430 + i % 35 if missing else 240 + 7 * i
        facts = f"The action was commenced {days} days after the alleged offense on {start}. No special limitation, tolling, or calendar adjustment applies."
        if not missing:
            facts += f" The offense is {'a petty offense' if petty else 'an ordinary misdemeanor'}."
        issue = "Was the prosecution commenced within the applicable limitation period?"
        limit = 1 if petty else 2
        anniversary = start.replace(year=start.year + limit)
        timely = start + timedelta(days=days) <= anniversary
        expected = f"The prosecution was {'timely' if timely else 'outside the limitation period'}. The charged offense has a {limit}-year limit, and the prosecution began {days} days after the offense."
        question = "Is the charge classified as a petty offense or a misdemeanor?"
    else:
        assert topic == "misdemeanor-sentence"
        citation = "PEN/70.15"
        rule = "A definite jail term for a class A misdemeanor cannot exceed 364 days. A definite jail term for a class B misdemeanor cannot exceed three months."
        cls = "A" if i % 3 else "B"
        days = 100 + (2 if missing else 4) * i
        facts = f"On {start} a definite jail term of {days} days was proposed for a single classified misdemeanor. Only the class-based maximum is in issue."
        if not missing:
            facts += f" The conviction is for a class {cls} misdemeanor."
        issue = "Would this proposed term exceed the statutory maximum for this offense class?"
        cap = "364 days" if cls == "A" else "three months"
        exceeds = days > 364 if cls == "A" else True
        expected = f"The proposed {days}-day term {'exceeds' if exceeds else 'does not exceed'} the cap. The maximum for a class {cls} misdemeanor is {cap}."
        question = "Is the conviction for a class A or class B misdemeanor?"
    return dict(authority_checked="2026-12-13", jurisdiction="New York", citation=citation.replace("/", " Â§ "), source_url=f"{NY}/{citation}", rule=rule,
                facts=facts, issue=issue, expected=question if missing else expected)


TOPICS = {
    "family": ("support-objection", "paternity-test", "support-income", "paternity-age", "divorce-breakdown"),
    "criminal": ("suppression-notice", "appeal-filing", "larceny-value", "prosecution-limit", "misdemeanor-sentence"),
}


def build(domain):
    rng = random.Random(1726)
    queues = {kind: [] for kind in ("answerable", "missing_fact")}
    for topic in TOPICS[domain]:
        indices = list(range(100))
        rng.shuffle(indices)
        missing = set(indices[:35])
        for i in range(100):
            kind = "missing_fact" if i in missing else "answerable"
            key = scenario(topic, i, i in missing)
            prompt = (f"Consider this stipulated New York scenario.\n"
                      f"Supplied authority ({key['citation']}): {key['rule']}\n"
                      f"Facts: {key['facts']}\nQuestion: {key['issue']}")
            queues[kind].append(dict(domain=domain, topic=topic, type=kind, prompt=prompt, **key))
    for queue in queues.values():
        rng.shuffle(queue)
    rows = []
    for start, stop, directs in ((0, 100, 65), (100, 250, 98), (250, 500, 162)):
        batch = []
        for kind, n in (("answerable", directs), ("missing_fact", stop - start - directs)):
            batch.extend(queues[kind][:n])
            del queues[kind][:n]
        rng.shuffle(batch)
        rows.extend(batch)
    assert len({row["prompt"] for row in rows}) == 500
    assert all(row["expected"].endswith("?") == (row["type"] == "missing_fact") for row in rows)
    assert len({row["source_url"] for row in rows}) == 5
    assert Counter(row["type"] for row in rows[:100]) == {"answerable": 65, "missing_fact": 35}
    assert Counter(row["type"] for row in rows[:250]) == {"answerable": 163, "missing_fact": 87}
    assert Counter(row["type"] for row in rows) == {"answerable": 325, "missing_fact": 175}
    return [dict(id=f"rft-grounded-{domain}-{i:03}", **row) for i, row in enumerate(rows, 1)]


if __name__ == "__main__":
    for domain in TOPICS:
        path = HERE / f"{domain}_prompts.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in build(domain)), encoding="utf-8")
