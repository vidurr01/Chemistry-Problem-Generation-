# Plan B: more traps for inorganic (written 2027-01-01, NOT approved yet)

**Aim:** every question is built on a mistake a good student would really make, and nothing in the question gives it away.

**Why:** only 10 traps are in use, and NO (not N2) keeps coming back. Three designs in a row used it. A trap in the middle of
a chain is also given away by the next step, so only a trap in the last step works.

## The numbers (counted from our files)

| | Reactions |
|---|---|
| Usable, with an approved fact about the product | 195 |
| Already have a trap | 15 |
| No trap, but we have an approved species that could be the wrong product (usually about 4 to choose from) | 104 |
| ... and the reaction can be the last step of a chain of 2 or more | 54 |
| ... and that chain has the 5 facts we ask for | 36 |

So plan B can add **at most about 36 new last-step traps** under today's rules, probably 15 to 25 after the checks (a guess).

## Steps

1. **Code lists the possible wrong products (free).** For each of the 104 reactions: species we already have approved facts for,
   made only of elements that are in the reaction, and with a different answer to something we ask. No model invents a species.
2. **One model picks the real mistakes (paid).** Muse Ember gets the reaction and the list, and says which one a good student
   would wrongly answer and why, or "none". It may not add a species of its own.
3. **Luna checks each pick (paid).** Does this reaction also give that product, or give it under the stated conditions? If yes,
   it is not a wrong answer, so it is dropped.
4. **The author reviews the list.** One table in `docs/`: reaction, right product, wrong product, why a student would think so,
   what it changes. Yes or no for each. **Nothing is used before a yes.**
5. **Approved ones are saved** in `naive_for_graph_edges` (`knowledge/inorg_condition_variants.json`), where the 12 hand-written
   ones already are, with who approved them. The pipeline then uses them without further code.
6. **Only a trap in the last step counts.** `draw` offers only chains that end on their trap. Done last: today this would leave
   32 chains, half of them NO.

## Cost

About 104 reactions through two cheap models, roughly 10 at a time: **under $0.20 (about Rs 18)**, no Gemini. An estimate.

## How we will know it worked

- Free: number of traps, number of chains that end on one, and the share of the most common trap (16 of 32 today).
- Then stages 1 to 3 again on a new pick, judged as before.
- Whether the questions are harder is known only when the solver ladder runs (needs the new OpenRouter key for Granite).

## What it does not fix

- 103 of the 195 reactions have no reaction leading into them, so they cannot be a last step: a chain needs 2. Allowing a
  single reaction as a question would open them up, but it hides less. The author decides, not part of this plan.
- 76 reactions have no approved species that could be the wrong product. They need more approved facts first.
- The basic options (shape of NH3) come from the designer's choice, not from missing traps.
