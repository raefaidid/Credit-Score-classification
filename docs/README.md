# Domain Primer: How Credit Scoring Actually Works

Background knowledge for the team so we interpret the columns correctly — not
just compute correlations. Read this before the data-understanding write-up.

---

## 1. What a credit score is

A credit score is a **number summarising how likely you are to repay debt on
time**. Lenders use it to decide whether to lend and at what interest rate.
In the US the two main models are **FICO** and **VantageScore**, both on a
**300–850** scale. Rough bands:

| Band | FICO range | Meaning |
|---|---|---|
| Exceptional | 800–850 | Lowest risk; best rates |
| Very good | 740–799 | Easily approved |
| Good | 670–739 | Most lenders approve |
| Fair | 580–669 | Approvals with higher rates |
| Poor | 300–579 | Subprime; high rates, many rejections |

Our target has only three labels. The loose mapping is
`Poor` ≈ Poor/Fair, `Standard` ≈ Good/Fair, `Good` ≈ Very good/Exceptional.
**Treat it as ordinal, not nominal** — the order carries information.

Why it exists: lenders are pricing **risk**. A borrower who might not repay
must be charged more (higher interest) to compensate, or refused. The score is
the shared language for that risk.

---

## 2. The five factors in a real scorecard

This is the single most useful framework for reading our columns.

| FICO factor | Weight | What it means | Columns in our data |
|---|---|---|---|
| **Payment history** | 35% | Have you paid on time? Late payments, defaults, bankruptcies hurt most. | `Delay_from_due_date`, `Num_of_Delayed_Payment`, `Payment_of_Min_Amount` |
| **Amounts owed** | 30% | How much you owe relative to your limits — especially **credit utilisation**. | `Outstanding_Debt`, `Credit_Utilization_Ratio`, `Num_Credit_Card`, `Num_Bank_Accounts`, `Num_of_Loan` |
| **Length of credit history** | 15% | Older accounts are safer; a long clean history helps. | `Credit_History_Age` |
| **New credit** | 10% | Recent applications / hard inquiries signal you need money. | `Num_Credit_Inquiries`, `Changed_Credit_Limit` |
| **Credit mix** | 10% | A healthy blend of card (revolving) + loan (installment) debt. | `Credit_Mix`, `Type_of_Loan` |

Everything else in the dataset (income, salary, occupation, age, investments)
is **not** part of a FICO score — see the traps section.

---

## 3. Concepts you need to read the columns

**Revolving vs installment credit.**
- *Revolving* = a limit you can reuse: credit cards, overdrafts. Balance
  fluctuates; you choose how much to repay each month.
- *Installment* = a fixed loan repaid in equal chunks: car loan, mortgage,
  student loan. The monthly payment is the **EMI**.
- `Credit_Mix` rewards having **both**, managed well.

**Credit utilisation** = balance ÷ credit limit.
- Using 90% of your limit looks desperate even if you pay on time.
- Rule of thumb: **keep it under 30%**, ideally under 10%.
- It is the second-biggest factor in a real score, so we must understand it —
  and note our data behaves oddly here (see §5).

**Delinquency.** A payment is *delinquent* once it's late. Lenders bucket it:
30 / 60 / 90+ days past due. 90+ is serious; repeated delinquency precedes
default.

**Default / charge-off.** The lender gives up and writes the debt off. This is
the outcome the whole score is trying to predict. `Payment_of_Min_Amount = Yes`
(paying only the minimum) is a classic early-warning behaviour: it keeps the
account "current" but the balance never falls.

**Interest rate / APR.** The **price** of borrowing, expressed as a % per year.
High rate = lender thinks you're risky. Crucially, in the real world the rate
is an **output** of your score, not an input — see the leakage trap.

**Hard vs soft inquiry.** A *hard* inquiry happens when you apply for credit
(visible, dings your score slightly). A *soft* inquiry is a background check
(not visible, no effect). `Num_Credit_Inquiries` is hard inquiries; many in a
short window = credit-hungry = riskier.

**Debt-to-income (DTI).** Monthly debt payments ÷ gross monthly income. High
DTI means little capacity to absorb a shock. Our dataset has the ingredients
(`Total_EMI_per_month`, `Monthly_Inhand_Salary`) to compute a proxy, though it
isn't a column.

**In-hand salary.** Net pay after tax — what actually reaches the bank account.
Distinct from `Annual_Income`, which is gross.

---

## 4. What "healthy" looks like (sanity thresholds)

Useful when eyeballing distributions and when setting cleaning rules:

- Utilisation: **< 30%** (ideally < 10%)
- Late payments: **0** in the last 12–24 months
- Credit history: **7+ years** is solid
- Accounts: a *small* number of well-managed accounts; many cards/loans = risk
- Inquiries: **0–2** hard inquiries in 6 months
- Mix: at least one card + one installment loan

---

## 5. Where our data matches theory — and where it doesn't

Mean `Credit_Score` (0=Poor, 1=Standard, 2=Good) by quintile, computed on train:

| Feature | Low → high quintile | Verdict |
|---|---|---|
| `Credit_History_Age` | 0.53 → 1.20 | ✅ Strong, monotonic, exactly as theory predicts (r ≈ +0.39) |
| `Delay_from_due_date` | 1.27 → 0.40 | ✅ Strongest payment-history signal (r ≈ −0.43) |
| `Outstanding_Debt` | 1.17 → 0.47 | ✅ Strong, matches "amounts owed" |
| `Num_Credit_Inquiries` | 1.20 → 0.47 | ✅ Monotonic, matches "new credit" |
| `Num_Credit_Card` | 1.19 → 0.45 | ✅ Direction right (more cards = riskier) |
| `Interest_Rate` | 1.25 → 0.42 | ⚠️ Right direction but **circular** — see below |
| `Credit_Utilization_Ratio` | 0.85 → 0.94 | ❌ **Backwards** — should fall as utilisation rises |
| `Annual_Income` | 0.68 → 0.92 → 0.82 → 1.16 | ⚠️ Non-linear and noisy |
| `Monthly_Balance` | 0.72 → 1.12 | ✅ Positive, plausible |

**Interpretation:** the synthetic generator modelled payment history, history
length and amounts owed realistically, but did **not** model utilisation
correctly, and gave income a lumpy/non-linear effect. So:
- Don't assume every column behaves like the textbook.
- Don't trust a single Pearson correlation — `Interest_Rate` has Pearson
  r ≈ 0.00 yet is strongly **monotonic** (outliers flatten the linear
  coefficient). Always bin and look at ordinal-mean-by-quintile as well.

---

## 6. Traps that will make you interpret the data wrongly

1. **`Interest_Rate` is likely leakage / circular.** In reality the rate you're
   *offered* is derived from your credit score. Training a model to predict the
   score from the rate is asking it to rediscover its own input. Its strong
   monotonic signal here is a warning sign, not a gift. Same logic, weaker, for
   `Changed_Credit_Limit`.
2. **Income, occupation, age are not FICO inputs.** A real scorecard legally
   cannot use income, age, sex, race, etc. (fair-lending / ECOA rules). Yet
   income-based columns correlate with the target here. That means part of the
   dataset's "signal" comes from features a real lender wouldn't be allowed to
   use — worth stating explicitly in the report.
3. **Credit utilisation is the 2nd-biggest real-world factor, and it's broken
   here.** Do not over-claim it in the write-up; show the evidence that it
   behaves contrary to theory.
4. **The target is ordinal.** `Good`/`Standard`/`Poor` is ordered. Treat
   misclassifying Good→Standard as less costly than Good→Poor, and consider
   ordinal-aware evaluation.
5. **Synthetic data.** This is a generated dataset, not real borrowers. Patterns
   may be artefacts of the generator, not of human behaviour. Say so; it limits
   how strongly you can claim business insight.
6. **Same customer repeats 8×.** Financial fields are correlated within a
   person, so random row splits leak. Split/group by `Customer_ID`.

---

## 7. Presentation-ready summary

> A credit score is a lender's estimate of repayment risk, built mainly from
> payment history (35%), amounts owed and utilisation (30%), history length
> (15%), new credit (10%) and credit mix (10%). Our dataset reflects the first,
> third and fourth rigorously, reflects the second only partially (utilisation
> behaves contrary to theory), and adds income/occupation signals that a real
> scorecard could not legally use. We therefore treat the target as ordinal and
> avoid features that are consequences of the score (interest rate) rather than
> causes.

---

## 8. Questions the team should be able to answer in the viva

- Which FICO factor does each of your top predictors map to?
- Why is `Credit_Utilization_Ratio` behaving backwards, and what does that tell
  you about the data?
- Why is `Interest_Rate` dangerous as a predictor?
- Why is `Credit_Score` ordinal rather than nominal, and how does that change
  evaluation?
- Why must train/test splits be grouped by `Customer_ID`?
