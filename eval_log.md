| Version | Correct answers | False refusals | False answers |
|---|---|---|---|
| v1, strict rule | 3 of 5 | 2 | 0 |
| v2, current | 5 of 5 | 0 | 0 |
| v3, 20 tests | 11 of 14 | 3 | 0 |
| v4, 20 tests | 13 of 14 | 1 | 0 |
| v5, k=15 | 13 of 14 | 1 | 0 |
| v6, k=15 + pizza example | 14 of 14 | 0 | 0 |
| v7, rule 6 (handoff) | 14 of 14 | 0 | 0 |
| v8, 23 tests, rule 6 narrowed | 15 of 15 | 0 | 0 |
| v9, 19 chunks, k=20 | 15 of 15 | 0 | 0 |
| v10, 25 tests, greetings rule | 17 of 17 | 0 | 0 |
| v11, 25 tests, agent with tools | 18 of 18 | 0 | 0 |
| v12, 30 tests, tool tests | 23 of 23 | 0 | 0 |

Note: results can vary 1 test between runs even at temperature 0 (flaky). Shop location was fixed at v5 (retrieval). "Only make cakes" was flaky until v6.

Changed v1 to v2 to v3 to v4 eval baseline: 
- v2: rule 3 allows logical conclusions, plus one worked example.
- v3: first 20-test baseline. 3 false refusals, all retrieval problems.
- v4: top_k raised from 3 to 5. Fixed "extra to change design." Still failing: "only make cakes" (prompt problem now) and "shop located" (retrieval problem).
- v5: top_k raised to 15, so all chunks are sent.Fixed "shop located."
- v6: added Example 2 (a list can answer "only" questions). Fixed "only make cakes."
- v7: added rule 6 so exception requests get the standard policy plus a WhatsApp handoff. Checked by hand on the Anambra question.
- v7 (on 23 tests): rule 6 was too broad and caused 1 false answer on the chocolate cake / meat pie question.
- v8: test set grown from 20 to 23 with 3 questions of your own. Rule 6 narrowed to exceptions the documents address, which fixed that false answer.
- v9: added "How to Order" and "Services" documents (15 to 19 chunks). top_k raised to 20 so all chunks stay visible.
- v10: added rule 7 (greetings and thanks) and two greeting tests, 23 to 25 tests.
- v11: added tool calling in agent.py (loyalty_points and delivery_fee). The office-visit test changed from a refusal to an answer, because the "How to Order" document now says customers can visit the shop. The old test line was deleted for that reason, not edited to make a score pass.
- v12: added 5 tests for the loyalty and delivery tools, including the boundary case of exactly N50,000 (delivery is free only above it). 25 to 30 tests.

| Part of your project	| How it works |
| search.py - finds chunks |	Meaning. Embeddings compare what the texts mean, not their words |
| rag.py - writes the answer | Prediction. The AI predicts its reply word by word, guided by your rules and the chunks |
| eval.py - grades the answer |	Keyword. A literal text match with in, which is crude and exact |