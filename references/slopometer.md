# Slopometer

The slopometer checks a saved draft for the tells that both skills name and quotes each sentence that has one. Each skill says when to run it.

## Command

The paths are relative to this file, like the links. The shell starts in the user's project, so resolve them first.

In Bash:

`../tools/slopometer --findings --file <path>`

In PowerShell on Windows, `slopometer` doesn't run, because the file has no extension, and Windows asks which app should open it. There, run:

`uv run --quiet --script ../tools/analyze.py --findings --file <path>`

For German text, stop-slop-de says which variant to check.

## Output

- It prints at most 10 findings, each with the sentence it quotes. Fix the sentences where an issue is real and ignore the rest. Run it once more after editing.
- Exit code 3 means missing dependencies. Tell the user and continue without it.
- A "Warning:" line means the text is neither English nor German, so the analyzer checked nothing. Apply the rules by hand.
- The analyzer skips inline code, URLs and text in double quotes, so a quoted word is a mention.
