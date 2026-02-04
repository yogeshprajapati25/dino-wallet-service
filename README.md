# Internal Wallet Service (Dino-Ventures)

Hey there! [cite_start]This is my submission for the Dino-Ventures Internal Wallet Service assignment[cite: 1, 2]. [cite_start]I built this to handle a virtual currency system (like "Gold Coins") for a gaming environment where keeping data perfectly in sync is the top priority[cite: 4, 5]. [cite_start]It's a closed-loop system, so these credits stay strictly within the application[cite: 6].

##  My Approach & Tech Stack
* [cite_start]**Backend:** Python with Flask [cite: 19]
* [cite_start]**Database:** MySQL (Chosen for its robust ACID transaction support) [cite: 19]
* [cite_start]**Containerization:** Docker & Docker Compose [cite: 39]

##  Engineering Decisions

### 1. Handling High Traffic (Concurrency)
[cite_start]To prevent "race conditions" where a user might try to spend the same credits twice at the exact same time, I implemented **Row-Level Locking**[cite: 26]. [cite_start]By using `SELECT ... FOR UPDATE` inside the database transactions, I ensured that once a process starts touching a wallet, others have to wait their turn[cite: 37]. [cite_start]This effectively avoids deadlocks and keeps the balance accurate even under heavy load[cite: 37].

### 2. The "Paper Trail" (Ledger Architecture)
[cite_start]Instead of just overwriting a single balance number in a table, I built a **Double-Entry Ledger**[cite: 38]. [cite_start]Every single movement—whether it's a top-up, a referral bonus, or a purchase—is recorded as a permanent line item in the `ledger_entries` table[cite: 7, 8]. [cite_start]This is critical for auditability; if we ever need to "prove" why a user has a specific balance, we can point to the full history of transactions[cite: 8, 38].

### 3. Reliability (Idempotency)
[cite_start]I wanted to make sure that a laggy internet connection wouldn't result in a user being charged twice if they hit the "buy" button repeatedly[cite: 27]. [cite_start]I've enforced a **Unique Transaction ID** requirement for every write operation[cite: 33]. [cite_start]If the system sees an ID it has already processed, it simply rejects the duplicate to protect the user's balance[cite: 27].

## Getting Started

### The Docker Way (Recommended)
[cite_start]If you have Docker and Docker Compose installed, you can spin up the Flask app, the MySQL database, and the seed data all at once[cite: 39]:
```bash
docker-compose up --build