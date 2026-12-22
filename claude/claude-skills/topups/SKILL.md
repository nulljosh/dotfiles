---
name: topups
description: Find government money someone in BC is missing (benefits, tax credits, student grants, bursaries, housing help, RDSP bonds), work out what each one does to their existing cheque, and rank it with deadlines. Government sources only, no jobs or loans. Use for /topups, "income top-ups", "more government money", "what benefits am I missing", "raise my income", "subsidies", "am I getting everything", or a yearly benefits check.
---

# /topups

Goal: the real monthly number now, the most it could be, and the few things to do this month. Government money only: no jobs, loans, or paid "benefit finder" services.

## Privacy, before anything
This skill lives in a public repo. Amounts, diagnoses, rent, case details and names stay in the chat. Never write them to a file, memory, a commit, the journal, or a web search. Search for the program, not the person.

Claude Code saves every chat on the computer it runs on. On a shared Mac, say so before asking for details, and offer to work from ranges or on their own machine.

## 1. Get the facts (ask once, in one message)
- What comes in now, per month, by source. Compare a tax slip or 12 months of deposits, not one cheque.
- Rent, and who the landlord is. Spouse, children and their ages.
- Age, past work with CPP paid in, and whether taxes are filed up to date.
- Any disability. On PWD or not, and since when. Disability Tax Credit approved or not, and since what year. RDSP open or not.
- Student? Full or part time, what grants arrived, in which month, reported yet?
- Any diet, medical or transport need already on file.

## 2. Check the base before hunting for extras
A cheque paid below the full rate is usually worth more than any new program. Go month by month: what was paid against the rate in force that month, leaving out one-off supplements, other deposits, and months before the person was eligible. Never compare a past year's total with today's rate times 12. A real gap means shelter under the maximum, a held cheque, a repayment, or income that was deducted. Decisions have a short window to challenge (reconsideration), so find that date first.

## 3. Go through the list
Start from this table and from `src/programs/finder.js` in the Talli repo, which has more. Open the official page for every one, every time. Rates and rules change yearly.

| Group | Look at |
|---|---|
| Unlocks the rest | not on PWD but disabled: apply for PWD. No Disability Tax Credit: apply, the Canada Disability Benefit and RDSP need it. Taxes not filed: file, the credits need it |
| Provincial assistance | full support and shelter rate, diet and nutrition supplements, crisis, moving, transport, winter supplement |
| Federal | Canada Disability Benefit and its back pay, grocery benefit (was the GST credit), Canada Workers Benefit, dental plan |
| Children | Canada Child Benefit, BC Family Benefit, child disability benefit |
| Past work or 60+ | CPP Disability, CPP, OAS, GIS, Allowance (check what assistance takes back) |
| Tax time | BC renter's credit, climate or sales tax credits, medical expenses, Disability Tax Credit back years |
| Housing | BC Housing registry, Canada-BC Housing Benefit, RAP and SAFER (often not payable with assistance) |
| Long term | RDSP bond and grant, catch-up years drop off every Dec 31 |
| Student | StudentAid disability grants, equipment grant, the school's bursaries and awards |
| Bills | hydro crisis grant, transit pass, taxi coupons, ferry discount, low-cost internet |

## 4. The question that decides everything
For each item: does it reduce the cheque? Exempt, partly exempt, or deducted dollar for dollar. Quote the regulation or policy page. Student money is the usual trap, and the rule differs by program and by funder, so read the BC policy manual's Income Treatment and Exemptions page: on PWD, StudentAid is exempt only up to school costs, while other grants, scholarships and bursaries are exempt in full. Regular income assistance has its own rule. Money that is locked away (RDSP) is worth having but is not income.

## 5. Report
1. One line: now, realistic, best case, per month and per year.
2. Deadlines in date order. Anything inside 30 days goes first.
3. Ranked list: what, how much, effect on the cheque, how to apply. Mark each one "read the official page" or "search summary only".
4. What was ruled out and why, in one line, so it isn't looked up again.
5. The two or three answers that would change the numbers most.

Say plainly when the target can't be reached. This is research, not advice: anything that changes a cheque gets confirmed with the ministry or a free advocate before acting on it.

## 6. Feed Talli
If a rate, name or rule in Talli's finder is out of date, fix it there with the source link. Program facts only.

One subagent at most, briefed with program names and rules only.
