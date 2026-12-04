# Challenging a finding

1. State the finding as one claim: the input or state, the path it takes, and the wrong result.
2. Prove: write the smallest reproduction (a failing test, a script, or a command), run it against the current tree, and paste its output.
3. Disprove: give a `cold-reviewer` agent the claim and the diff range, never your reasoning or your reproduction, and ask it to show the claim false with a run of its own: an input that reaches the path and gets the right result, or the upstream guard that stops the input.
4. Start one challenger per finding, all in one message.
5. Read each challenger's artifact; a refutation that ran nothing refutes nothing.
6. If your reproduction fails and the challenger's run also holds, then one of the two is wrong: keep the finding a Flag until you can say which.
7. Keep each surviving reproduction as the regression test for its fix.
