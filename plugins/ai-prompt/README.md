# AI-Prompt plugin

Find the words for a problem with `/prompt-reframe`. Use `/prompt-sharpen` when you know the task and want a way to check the result.

Each command runs only when you choose it. It reads the relevant material, explains the rewrite and ends with a block of text you can copy. It leaves files unchanged and stops without doing the task or calling another skill.

## Choose a command

### `/prompt-reframe`

```text
/prompt-reframe I type "map" and then "maps". The results for "maps" appear first.
A moment later the results for "map" replace them. See lookup.js and trace.txt.
```

Did the search box lose a letter, or did the earlier search finish last? The trace can distinguish those explanations. If it shows both requests and the earlier one finishes last, the skill can explain why the order matters and what a *race condition* means here.

The skill ranks terms by how much they change what you ask for. It compares the problem with one in another field, explains where the comparison breaks down and points out missing information. It checks sources before linking them. If it can't check a term, it says so.

For that trace, the description might read like this.

```text
When I type "map" and then "maps", both searches run. The earlier search
finishes last and replaces the results for "maps". I want the results to
match the current search text regardless of which request finishes first.
```

### `/prompt-sharpen`

```text
/prompt-sharpen Shorten my wedding toast to two minutes. Keep the story about the train.
I'm undecided about the joke at the end. The draft is in toast.txt.
```

The skill identifies what a specialist would check, which original material to use and how to tell whether the result works. It puts the experiment in the prompt for the next agent. Here, timing can settle what fits. You decide whether to keep the joke.

For a task with no natural end, such as visual polish or a score to beat, the prompt also gets a time budget, a limit on review rounds and how much testing to do. It uses the limits you gave and leaves the others as blanks for you to fill in.

```text
Shorten the wedding toast in toast.txt to two minutes. Keep the train story
and check its details against the draft. Try two cuts of the introduction.
Time both in the full toast at the same speaking pace, including pauses.
Recommend the cut that fits and still sets up the train story. If you can
only estimate the duration, say so. Leave the final joke for me to decide.
```

## Give the skill input

Paste text after the command, give a path to a file, or include both. If you leave the input empty, the skill asks for it. For a prompt that starts with another slash command, put it in a file and pass the path so the host doesn't start both commands.

In Claude Code, the full names are `/ai-prompt:prompt-reframe` and `/ai-prompt:prompt-sharpen`. In Codex, type `$` or open `/skills` and select `ai-prompt:prompt-reframe` or `ai-prompt:prompt-sharpen`. In Cursor, use the short names in the examples.

## Use the result

Either command works on its own. You can paste a reframed description into `/prompt-sharpen`, or give either result directly to an agent. Two optional plugins can take the next step.

- For a code change, paste the result after [`/improve-plan`](../ai-improve/README.md#improve-plan) to write an implementation plan to disk.
- When you're ready to start work in Claude Code in T3 Code, paste the result after [`/route-task`](../ai-route/README.md#route-task) to choose a model and start the task.

## Installation

### Claude Code

```text
/plugin marketplace add charlesjones-dev/ai-agent-plugins
/plugin install ai-prompt@ai-agent-plugins
```

### Codex

```sh
codex plugin marketplace add charlesjones-dev/ai-agent-plugins
codex plugin add ai-prompt@ai-agent-plugins
```

### Cursor

Add the team marketplace or copy this folder to `~/.cursor/plugins/local/ai-prompt`. See the [Cursor install steps](../../README.md#cursor).

## Plugin details

- **Name:** AI-Prompt Plugin
- **Skills:** `/prompt-reframe`, `/prompt-sharpen`
- **Version:** 1.1.0
- **License:** MIT
- **Author:** Charles Jones

## Credits

Both commands adapt the `reframe` and `sharpen` skills from Lauren Tan's MIT-licensed [pstack](https://github.com/cursor/plugins/tree/main/pstack). [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) lists the source files and includes the full license.

## Contributing

Bug reports and fixes are welcome. See [CONTRIBUTING.md](../../CONTRIBUTING.md).

## License

MIT License. See [LICENSE](LICENSE).
