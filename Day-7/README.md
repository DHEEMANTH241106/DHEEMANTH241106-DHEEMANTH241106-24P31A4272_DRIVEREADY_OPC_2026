# Day 7: Human hand-offs for LIC questions

## Task
Create a small, anonymous ticket when a question needs a licensed human—such as
eligibility, premiums, claims, tax, or a complex benefits question. The queue stores
only a random ticket ID, topic, timestamp, and status. It deliberately does not save
the customer's name, question text, phone, health, income, or policy number.

## Run and test

```powershell
python Day-7/task.py
python -m pytest Day-7/test_handoff.py -q
```

An accepted ticket only means a human has taken the request; it is not policy approval
or a coverage decision. The customer should contact LIC through current official channels
or show the ticket to an authorized representative.
