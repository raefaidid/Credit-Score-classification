# Data Dictionary

Plain-English meanings for every column in `data/train.csv` / `data/test.csv`.
Written for readers without a finance background.

A row = one **monthly snapshot** of one customer (`12,500` customers × `8` months
in train). The same customer repeats every month, so most demographic fields are
constant while financial fields move.

---

## Identifiers (drop before modelling)

| Column | Plain-English meaning | Type |
|---|---|---|
| `ID` | Unique row ID. One per customer-month. | text |
| `Customer_ID` | Unique **person** ID. Repeats 8× (once per month). | text |
| `Name` | Customer's name. Some contain garbage characters. | text |
| `SSN` | US Social Security Number — a national ID. Fake here; identifies a person. | text |

## Demographics

| Column | Plain-English meaning | Type |
|---|---|---|
| `Age` | Customer's age in years. Contains impossible values (-500 to 8,698). | numeric |
| `Occupation` | Job title (Scientist, Lawyer, …). `_______` = missing. | nominal |
| `Month` | Calendar month of this snapshot (January–August in train). | nominal |

## Income, cash flow & savings

| Column | Plain-English meaning | Type |
|---|---|---|
| `Annual_Income` | Gross yearly income **before** tax and deductions. | numeric |
| `Monthly_Inhand_Salary` | Take-home pay **after** tax/deductions ("in hand" = net pay). | numeric |
| `Monthly_Balance` | Money left over at the end of the month after spending, loan repayments and investing. | numeric |
| `Amount_invested_monthly` | How much the customer puts into savings/investments each month. | numeric |

## Credit accounts & borrowing

| Column | Plain-English meaning | Type |
|---|---|---|
| `Num_Bank_Accounts` | Number of bank accounts held (savings/current). | numeric |
| `Num_Credit_Card` | Number of credit cards held. | numeric |
| `Num_of_Loan` | Number of loans held (any type). | numeric |
| `Type_of_Loan` | Which loan products they hold, as a multi-value string (Auto, Personal, Home Equity, Mortgage, Student, Credit-Builder, Debt Consolidation, Payday). | nominal (multi) |
| `Interest_Rate` | Interest rate (%) charged on their borrowing — the **price of their debt**. Higher = lenders see them as riskier. | numeric |
| `Changed_Credit_Limit` | How much their total credit limit moved (≈ % change). Positive = limit raised. | numeric |
| `Credit_Mix` | The **variety** of credit they hold: `Good` / `Standard` / `Bad`. Lenders like a healthy blend of card + installment debt. `_` = missing. | ordinal |
| `Credit_History_Age` | How long they have been using credit, e.g. `"22 Years and 1 Months"`. Text, must be parsed to months. | text→numeric |
| `Credit_Utilization_Ratio` | % of available credit currently in use (`used limit ÷ total limit`). Lower is safer; ~30% is the classic healthy ceiling. This dataset keeps it in 20–50. | numeric |
| `Outstanding_Debt` | Total money currently owed on cards + loans. | numeric |
| `Total_EMI_per_month` | Total fixed monthly loan repayment across all loans. **EMI = Equated Monthly Instalment** (the flat installment you pay a lender each month). | numeric |

## Repayment behaviour (the strongest predictors)

| Column | Plain-English meaning | Type |
|---|---|---|
| `Delay_from_due_date` | Average days late the customer is vs the due date. Negative = paid early. | numeric |
| `Num_of_Delayed_Payment` | How many payments were made late. | numeric |
| `Num_Credit_Inquiries` | How many times lenders checked their credit report ("hard inquiries"). Many checks in a short time = applying for lots of credit = riskier. | numeric |
| `Payment_of_Min_Amount` | Whether they pay only the **minimum** due on cards. `Yes` = pays just the floor (risky), `No` = clears more, `NM` = not measured. | nominal |
| `Payment_Behaviour` | Spending pattern coded as `{High,Low}_spent_{Small,Medium,Large}_value_payments` = spending level × typical payment size. `!@9#%8` = missing. | nominal |

## Target

| Column | Plain-English meaning | Type |
|---|---|---|
| `Credit_Score` | The credit band a lender would assign: `Good` (prime — low risk), `Standard` (near-prime — average), `Poor` (subprime — high risk). Ordinal: `Poor < Standard < Good`. | ordinal |

---

## Jargon decoded

- **Credit score** — a number/band summarising how reliably someone repays debt.
  Lenders use it to decide whether to lend and at what interest rate.
- **Prime / near-prime / subprime** — lender shorthand for low / medium / high
  credit risk. Maps here to `Good` / `Standard` / `Poor`.
- **EMI** — *Equated Monthly Instalment*: the fixed amount paid each month on a loan.
- **Credit utilisation** — the share of your available credit you are using.
  Maxing out cards (high utilisation) looks risky even if you pay on time.
- **Credit mix** — having different *kinds* of credit (cards + car loan + mortgage)
  and managing them well; all-cards or all-loans looks worse.
- **Credit inquiry** — a lender pulling your credit report because you applied for
  credit. Frequent inquiries signal you are hungry for new debt.
- **Minimum payment** — the smallest amount a card issuer will accept that month.
  Paying only this keeps you in debt and accrues interest.
- **In-hand salary** — net pay after tax, i.e. what actually lands in the account.
- **Outstanding debt** — the unpaid balance still owed, not the original loan size.

## Data-quality flags (see CSV, verified in train)

- Sentinel values masquerade as data: `_`, `_______`, `NM`, `!@9#%8`, `8_`,
  `__-333...__`. Always map these to null before profiling.
- Impossible numerics: `Age` ∈ [-500, 8698], `Interest_Rate` up to 5797,
  `Num_Bank_Accounts` up to 1798, `Num_of_Loan` min -100.
- Several numerics are stored as text with stray characters and need coercion.
- `Credit_Mix` is ~20% missing, `Monthly_Inhand_Salary` ~15% missing.
- `Credit_Score` is mostly but not always constant per customer (5,208 of 12,500
  customers keep one score across all 8 months; 7,262 change once; 30 change twice).
